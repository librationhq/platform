# THE FABLE RECORD

The blind synthesis of eleven independently-checked territories of the full Libration loop, at HEAD `82c10592404b1cf8d7e1e476015d7f2f26ceb6e2` (campus-safety platform, pre-wire, nothing deployed). Only door-upheld items are admissible; each carries the door's corrected claim. Items are ordered by cost to the vision at the wire (reach is uniformly zero pre-wire): life-safety above operator comfort, integrity of the record above both where corruption would be silent.

**items: 78 · refuted: 4 · territories: 11**

---

## Shape of the Whole

At HEAD the loop is, in most of its body, the most self-honest engineering the eleven doors had audited — and it is finished only in its front half. The territories agree on the shape: the parse–seal–budget–breaker–refuse front of understanding, the §5.7 outbound fence (a real lock, not a check), the sealed store's teeth, the per-tenant FORCE-RLS law, the statespec that regenerates byte-identical, and a deploy artifact that builds clean and fails toward open are near the vision and driven, not claimed. What stands between HEAD and the extraordinary loop is not spread evenly; it clusters at three seams.

FIRST, the life-safety front door has gaps inside its own declared floor. At the ruled Gate-A role the intake drain dies on a missing DELETE grant and every post-flood arrival is LOST — rolled back, never queued, loud to the member and silent to all 106 tests, the harness, and the access-matrix that pins the defect as law (F-01). The deterministic emergency floor misses the most direct phrasings of the gravest campus emergencies and has no self-harm or sexual-violence category anywhere in tree, corpus, or canon (F-04); the model leg canon invented for exactly the subtle-wording case (U1's emergency_like) fires nothing (F-02); and the member's standing 911 line — the law that says ALWAYS — exists only after 337KB of JavaScript arrives, and is not tappable when it does (F-03). None of these is a lie; each is a floor promised and not fully laid.

SECOND, the back half of the human loop is designed to an extraordinary standard and built to roughly its first third. Past routing, not one action that carries a card toward DONE has a performer: no report can ever reach resolved, and the campaign's own walking-skeleton acceptance cannot go green (F-09). Verification — 'handled is measured on the person served' — is fully ratified and zero percent built (F-10). The person the loop exists for hears exactly one sentence in their lifetime, the receipt: never told the disposition, never asked whether the fix held, and the appeal canon guarantees on every rejection cannot be filed (F-11). The receipt itself promises a named owner and an askable reference that resolve nowhere (F-13). This is the half the founder asked to see measured honestly, and its honesty is that the machinery is vocabulary the runtime never performs.

THIRD, and subtlest, several of the campaign's own instruments cannot tell their silence from success, and the record every verdict is adjudicated through is guarded by nothing but habit. The runtime role the whole system ships as can forge the ratified caps, windows, closed vocabulary, and member-facing sentences — and the access-matrix instrument certifies that reach as safe on a rationale that does not hold for those tables (F-14). The append-only ledger has no machine guard and nearly broke once on the record (F-15). The proof chain's inaugural external anchor seals bytes that survive only as one unreachable git blob any garbage-collection erases (F-16). The newest self-refuting banners quote sentences that exist in no persisted source (F-17), and the instrument built to catch fabricated quotations cannot distinguish them from the ledger honestly quoting itself (F-18). These are the guards whose silence and success are indistinguishable — the exact shape the founder named — living inside the most trusted layer.

Below these sit the operator's console (which computes true answers and seals true clocks that no screen ever reads back, and cannot open a card from its own queue), the deploy path (which cannot complete a deploy even fully wired, and builds a single-arch image for an ARM64-pinned task), and a long tail of stale numbers, expired comments, and disclosed-but-unbuilt scale mechanisms. Almost every one of these is on the record in the code's own hand; by several doors' testimony the disclosure culture is the best they had seen.

The honest sum: nothing at HEAD lies to a person today because nothing is deployed. But the day it goes live, the front door would lose reports it cannot see it lost, the emergency floor would miss words it named as its job, the back half would receive no one, and a handful of instruments would keep reporting green over exactly the gaps they exist to find. What stands between HEAD and the extraordinary loop is not, in most places, design — it is performers for laws already written, one founder's ordered last mile of rulings, and the closing of the seam between what the code says and what the code does, so that no guard's silence can ever again be mistaken for its success.

---

## Items

### F-01 — At the ruled Gate-A role swap the intake drain dies on a missing DELETE grant, and every post-flood arrival is then lost outright

- **territories:** front-door
- **kind:** defect  ·  **provenance:** TREE_DRIVEN
- **claim:** With one sharpening: the arriving member's report is not merely refused — it is wholly LOST (rolled back before it can land OR queue) on every post-flood submission while a claimable row exists and headroom is open, and the trap is permanent at the Gate-A shape because no drainer with DELETE exists. During the flood itself arrivals still succeed; the loss fires when the flood ENDS. apply_harness runs dozens of spine_app probes but none touches intake_overflow and nothing anywhere DELETEs as spine_app, so the structural blindness survives.
- **evidence:** ALTER ROLE spine_app LOGIN, DSN pointed at spine_app: flood of 23 POST /api/reports -> admitted 20/queued 3; drain_overflow as spine_app -> 'permission denied for table intake_overflow', rows stay queued, dead-letter INSERT rolls back with its own failed DELETE; backdated the 20 landed -> post-flood arrival 500, report lost, queued never lands, quarantine 0; superuser drain lands 4 rows (only the grant blocks). Two sealed adjudications genuinely contradict (F4 'delete by design' vs M3/0116 'never DELETE') and no record names the collision.
- **where:** `packages/spine/intake/damper.py::_drain_locked / submit_report / sweep_unchanneled; db/migrations/0116_the_role_that_rls_binds.sql (GRANT SELECT,INSERT,UPDATE — no spine DELETE); packages/spine/tests/test_access_matrix.py::test_the_RUNTIME_role_holds_exactly_its_RULE`
- **reach:** Zero pre-wire. At the wire: one burst past cap=20/60s arms it; the recovery hour kills the member web door with 500s, each arriving report lost outright, queued reports never landing, never quarantining.
- **visionDelta:** A scoped DELETE on spine.intake_overflow carved into the access-matrix rule the way intake_meta already is (citing F4), or a ruled non-DELETE lifecycle keeping F4's privacy promise — plus one instrument that runs the drain AS the shipping role. Today test_access_matrix pins the defect as law: the naive cure trips the gate, the gate's green hides the break.
- **severity:** GRAVE — highest in territory. Two sealed adjudications contradict and no record names the collision; every oracle is structurally blind (106 superuser tests, harness never DELETEs as the role, matrix pins DELETE:False); the loss is loud to the member and silent to every instrument.

### F-02 — U1's emergency recall fires nothing — canon's '§5.8 immediately' has zero performers

- **territories:** understand-triage
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** ARCHITECTURE.md:258 still carries 'emergency_like at low threshold fires §5.8 immediately'; at HEAD emergency_like's only runtime consumer is _may_be_in_danger (a clarify flag), the only runtime writer of overlay='engaged' is intake.py:113's tripwire (no X-6 danger-class engager exists), and a clean confident emergency pass routes 'continue' with overlay 'none' and queue tier 'normal'.
- **evidence:** Live worker-241: u1.emergency_like=True + u4.critical + safety_adjacent=True + confident everything -> route continue, base understanding, overlay none, needs_operator false; queue probe: the same-shaped card printed tier 'normal', floored False, sorted LAST behind an earlier routine arrival. fix_plan.md:1643 (D-117) 'emergency_like now has NO routing consumer'; grep 'fires §5.8' strikes nothing.
- **where:** `ARCHITECTURE.md:258 (U1 row); packages/spine/understand/pipeline.py::_may_be_in_danger; packages/spine/intake/intake.py:113; packages/spine/statespec/model.py::overlay_engage`
- **reach:** Zero pre-wire. At the wire: an emergency worded past the keyword tripwire gets no 911 deflection, no overlay hold, no queue floor; a clean pass auto-routes it as ordinary work.
- **visionDelta:** Wire U1's emergency_like to the same overlay_engage the tripwire fires (the statespec already names U1 as an engager), or strike the canon sentence on the record.
- **severity:** GRAVE at the wire — the U1 step's own safety promise is false in exactly the subtle-wording case canon invented it for, and the statespec still names U1 as a performer the runtime never built.

### F-03 — The member's standing 911 floor exists only after ~337KB of JavaScript, and is not tappable when it renders

- **territories:** member-surface
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** Both index.html and the built dist/index.html contain zero occurrences of 911 / 555-0199 / noscript — the standing line is satisfied only inside the running React app, with no SSR/prerender; and every emergency number on the surface is plain text (grep 'tel:' web/src -> ZERO), the only interactive element being a JS router Link that depends on the same bundle. Canon's own named user (a dying phone, one bar, E15.3) is the person most likely to meet the empty document and, if it loads, must memorize and app-switch to dial.
- **evidence:** cat index.html + dist/index.html (grep -c '911|noscript' -> 0); bundle 337,376 bytes; vite.config.ts = react plugin + dev proxy only; the fix_plan deferral leans on the very sentence this breaks ('the standing line renders unconditionally meanwhile'). tel: grep zero across web/src.
- **where:** `web/index.html and web/dist/index.html; web/src/main.tsx; web/src/router.tsx rootRoute; web/src/SafetyLine.tsx + EmergencyHelp; web/dist/assets/index-*.js`
- **reach:** Zero pre-wire. At the wire: every member whose JS stalls, fails, or is blocked meets an empty document; anyone who reaches the line in panic cannot tap to dial.
- **visionDelta:** Put the number in the DOCUMENT: the safety line as static HTML in index.html plus a noscript variant, styled before the bundle, app hydrating around it, and a tel: href on every emergency number — making 'always' a property of the served bytes and retiring the false 'unconditionally' the §5.1a(iii) deferral rests on.
- **severity:** GRAVE — every leg re-drove clean; the sentence other deferrals lean on is the one that fails, and the only tappability today is iOS Safari's heuristic auto-detection (which never linkifies '911').

### F-04 — The tripwire lexicon misses the gravest NON-subtle phrasings, and self-harm and sexual-violence categories exist nowhere in tree, corpus, or canon

- **territories:** front-door
- **kind:** missing_or_thin  ·  **provenance:** TREE_DRIVEN
- **claim:** Plus one asymmetry: the SMS door has a reserved-word leg ('911' -> redirect) but the web door has none ('911' typed gets redirect=False), so the web member's only compensators are the standing SafetyLine and /emergency-help. The v1.4 law ('NEVER trade a false positive away for a false negative') and v1.3 standard ('the gravest phrasings INSIDE the primary supported language') are verbatim in the file; the words that would admit these were added on exactly the non-subtle reasoning that would admit these.
- **evidence:** Through the real imports: tripwire_hit False for 'This is an emergency', 'emergencia', '911', 'someone call an ambulance', 'I want to kill myself tonight', 'he has a knife', 'she has a gun in the dorm', 'raped', 'sexual assault', 'bomb threat', 'hostage', 'carbon monoxide', 'chest pain'; True only for 'not breathing' and the fire sentence. grep 'suicid|sexual|assault|rape|self.harm' over corpus/ -> 0; over canon -> two unrelated 'harm' sentences.
- **where:** `packages/spine/intake/tripwire.py::_STEMS/_EXACT (v1.5); packages/spine/api/app.py::create_report; packages/spine/tests/corpus/tripwire_lanes.json`
- **reach:** Zero pre-wire. At the wire: the fixed-rule 'call 911 NOW' screen stays unshown for the most direct phrasings of the gravest campus emergencies, in both supported languages, exactly when the model leg is down.
- **visionDelta:** Take the cheap recall wins the file's own v1.5 law demands: emergency/emergencia family, bare weapon nouns, self-harm family, sexual-violence family, ambulance/ambulancia, 911 — phrase-gated where ambiguous — plus a corpus tranche recording each as lexicon-positive, and a web-door reserved-word leg to match SMS.
- **severity:** SEVERE — second in territory. Compensating legs are real and driven, but the deterministic floor's gaps sit inside its own declared territory by its own recorded law. (The maker's 'lead campus crisis statistics' claim is external and undriven; the finding stands without it.)

### F-05 — The ambiguity black hole: a transport death drops a person with no task, no page, and no lawful move out

- **territories:** notify-outbound
- **kind:** missing_or_thin  ·  **provenance:** TREE_DRIVEN
- **claim:** A row stuck at 'sending' is invisible to derive_unreached; mark_ambiguous sweeps it to outcome_ambiguous only when hand-called (no heartbeat caller); once there it is terminal in every direction by 0070; it opens no restore_reach task; and because paging arm 3 sources ONLY from restore_reach_tasks, never from delivery_projections, the high-need ambiguous person is invisible to the pager too, for want of a task that is never created. The ratified delivery.resent_on_ambiguity reconcile is unbuildable against 0070 as it stands.
- **evidence:** CASE D: staged a queued sms row, moved to 'sending', aged -2h. derive_unreached -> []; mark_ambiguous -> swept 1, row -> outcome_ambiguous; derive_unreached after -> []; open_restore_reach_tasks -> []; all four exit UPDATEs refused by 0070 ('the honest-state machine has no such edge'); paging arm 3 joins restore_reach_tasks, so no task = no page.
- **where:** `packages/spine/notify/send.py::mark_ambiguous (no production caller); restore_reach.py::derive_unreached; db/migrations/0070 transition guard; packages/spine/paging.py::sweep_pages arm 3`
- **reach:** Zero pre-wire. At the wire: any recipient whose provider call dies mid-transport during a worker crash or fault, including a high-need person whose only channel died — the class 0091 promises an immediate page and this chain silently never pages.
- **visionDelta:** A heartbeat running mark_ambiguous on a ratified threshold; the L6 widening + reconcile worker for delivery.resent_on_ambiguity; and outcome_ambiguous feeding restore-reach or the page lane so an UNKNOWN reaches a human. Every fragment is separately disclosed; composed they are canon's forbidden shape — a drop without the dashboard entry.
- **severity:** HIGH (maker's judgment; reach zero pre-wire) — the one state where an honest UNKNOWN hardens into a permanent, taskless, page-less drop for the person it is about.

### F-06 — §5.7's own sentence unkept: no reaper and no dead-letter, so a crash-orphaned claim is irrecoverable

- **territories:** notify-outbound
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** §5.7 promises 'an expired claim returns to the queue, a repeatedly-failing item dead-letters VISIBLY'. At HEAD nothing returns an expired claim — a worker crash between claim_for_send and proceed_to_wire strands the outbox row in 'claimed' forever (the restarted worker's new PID can neither re-claim nor proceed nor release), and nothing writes outbox.dead_letter anywhere; a permanently-refused item increments attempt_count every beat with no ceiling and no page.
- **evidence:** CASE C: claim (claimant worker:11111, lease 1s); slept past lease. As worker:22222 claim -> EpochStale 'someone else holds it', proceed -> EpochStale. As original 11111 proceed -> EpochStale (epoch fails). grep: only writers of outbox 'pending' are the claim SELECT and _release (needs original claimant); zero writers of dead_letter outside migrations. worker.py:160 'No dead-letter, no reaper'.
- **where:** `packages/spine/notify/dispatch.py::claim_for_send / _release; packages/spine/worker.py::main (claimant = spine.worker:PID)`
- **reach:** Zero pre-wire. At the wire: any approved notice whose worker dies mid-claim (OOM, deploy, power) silently never sends and never surfaces; any fence-refused item burns a chain seal per beat with no ceiling.
- **visionDelta:** A lease-expiry reaper returning claimed->pending (the lease column exists and the fence already reads it), a ratified retry ceiling writing dead_letter, both wired to the page lane. dispatch.py:62 discloses both as belonging to the §8.1 surface whose ruled triggers do not yet include them.
- **severity:** HIGH (maker's judgment; mechanism certain) — a routine ops event converts one approved safety notice into a permanent silent non-send.

### F-07 — SMS emergency control and consent vocabulary are exact-match English: 'STOP.' and Spanish stop-words become safety reports, 'emergency!!' gets no redirect

- **territories:** front-door
- **kind:** missing_or_thin  ·  **provenance:** TREE_DRIVEN
- **claim:** Every cell reproduced: only bare 'STOP' records consent; 'STOP.', 'Stop please', 'STOP STOP', 'stop!', 'PARAR', 'ALTO' all become member_sms safety reports; channel_suppressions holds exactly ONE row; '911'/'EMERGENCY'/'SOS'/'URGENT' redirect, '911!'/'emergency!!'/'sos now'/'URGENTE'/'EMERGENCIA' do not. Every reply still leads or trails with the safety line and says 'received' honestly — no lie, just no opt-out and no leading redirect.
- **evidence:** TestClient POST /webhooks/sms/inbound: consent 'STOP'->consent, all punctuated/Spanish variants->admitted as reports; emergency '911'->True, '911!'->False, 'EMERGENCIA'->False; DB after: reports hold the punctuated/Spanish strings; channel_suppressions=[('+15550001111',True)] only. grep 'PARAR|ALTO' fix_plan -> 0; damper's _TYPOGRAPHIC normalizer precedent confirmed.
- **where:** `packages/spine/api/app.py::sms_inbound (SMS_EMERGENCY_KEYWORDS, STOP/START/HELP tuples), ::_sms_consent`
- **reach:** Zero pre-wire. At the wire: the LEP night-shift reporter has their opt-out converted into desk work silently, and their 'EMERGENCIA' reply does not lead with the redirect. Whether Twilio's carrier layer absorbs 'STOP.' first is external and undriveable pre-wire; the Spanish gap stands regardless.
- **visionDelta:** Normalize the keyword test the way the damper normalizes typography (strip terminal punctuation, casefold), add ratified Spanish consent and emergency words, and record at the wire gate whether the provider's own opt-out handling covers the campus's languages so the two layers are one law.
- **severity:** SIGNIFICANT — consent is a legal promise and the affirmative control is canon's answer to lexicon gaps ('regardless of keywords or model state'), yet the control is itself an exact-match keyword.

### F-08 — §5.1a(iii)'s elevation is computed, shipped on every response, honored by SMS — and the web surface reads none of it

- **territories:** member-surface
- **kind:** missing_or_thin  ·  **provenance:** TREE_DRIVEN
- **claim:** The spine computes fail-toward-open elevation, restates it on every report response and a dedicated endpoint, and SMS honors it (safety line first); grep of web/src for safety_line_elevated|safety-posture -> zero, and ReportPage's Result type discards the field, so under a provider outage the web filer sees the calm page while the SMS filer gets the elevated line. Fully adjudicated open (fix_plan.md:5502 'NOT DONE (piece 4): the web/ RENDER of the elevated interstitial').
- **evidence:** All greps and reads driven by the door; app.py :104/:288/:480/:620 compute-and-ship, :633 SMS branch honors it, :1127 safety-posture endpoint; web/src has zero consumers. The docket names the P3 fail-toward-elevate consumer rule.
- **where:** `web/src/ReportPage.tsx Result type; packages/spine/api/app.py::_safety_line_elevated / ReportOut / GET /api/intake/safety-posture; :633 SMS branch`
- **reach:** Zero pre-wire. At the wire: a provider outage shows web filers the calm page while SMS filers get the elevated line first — and the mitigation the deferral names is F-03's conditional line, so both legs can fail together.
- **visionDelta:** The form fetches safety-posture on load (fail-toward-elevate per the recorded P3), renders the ratified interstitial, re-checks from the submit response — the backend half is already paid for.
- **severity:** HIGH but adjudicated-open — upheld exactly as the maker graded it.

### F-09 — The loop has no ending: every action that carries a routed card toward DONE has no performer

- **territories:** back-half
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** From ACTIVE the shortest lawful road to RESOLVED is 8 statespec actions; none of the 8, nor any of the 15 forward actions, has a production caller — the only non-test commit_action callers are route/apply.py (routing_success/exception/manual_route) and triage/ratify.py (operator_ratify/early_not_campus), and walk.py fires only pipeline_complete — so no card can reach resolved, closed_unverified, merged, reopened_for_correction, or late closed_not_campus; the only reachable terminal is the early not-campus rejection. commit_action structurally cannot drive the resolve track, the DB CHECK wall independently refuses a shortcut, and AC-1's whole-loop acceptance is unreachable by construction.
- **evidence:** BFS over model.actions() -> shortest ACTIVE->RESOLVED = 8 actions; grep of all 14 forward-action names non-test -> zero; _guard_and_effect('resolve_ack','active') -> ValueError; live UPDATE base='resolved' -> CheckViolation resolved_requires_verified. test_console_holds header 'of the SIX terminal-committing actions exactly ONE has a production caller'.
- **where:** `packages/spine/statespec/model.py (resolve/protect tracks, terminals); route/apply.py::commit_action; triage/ratify.py; walk.py; api/console_api.py (32 routes); worker.py::beat`
- **reach:** Zero pre-wire. At the wire: every real report ends in permanent ACTIVE or a rejection; no person's matter can ever close, and the ruled walking-skeleton acceptance (AC-1) cannot go green.
- **visionDelta:** The law is complete (model, refinement map, DB CHECKs, closed vocabulary) and the console explains why a card cannot close; the missing thing is performers — operator acts for the resolve track, the verification edge, protect completion, terminal commits, behind an engine that reads the whole card — plus the founder's staged ruling on which terminals humans may fire. Build plus one ruling, not design.
- **severity:** GRAVE — the territory's defining fact; every leg re-driven, including that the adjudication is a disclosure rather than a fix.

### F-10 — Verification — 'handled is measured on the person served' — is fully designed, fully ratified, and zero percent built

- **territories:** back-half, canon-vs-code  _(found independently by 2 territories)_
- **kind:** missing_or_thin  ·  **provenance:** TREE_DRIVEN
- **claim:** The five verification.* literals have zero producers in runtime code (the only non-test 'verification.' hit is an unrelated tsa.py docstring), zero references even in tests; the ratified verification-map/v0 release points at a merged design existing only as exchange text; no console route, send class, template, window clock, or worker arm implements any of it — while ARCHITECTURE §5.4 states the law verbatim ('paperwork alone never mints verified_resolved') and card resolved is production-unreachable.
- **evidence:** grep 'verification.' packages/ non-test -> only proof/tsa.py:80 docstring; 0002 seeds the five literals; 0005 seeds verification-map/v0 (founder D-058) + floors all_reachable/10/30 and nonresponse_hours=72; G-18 scope 'resolve_verified stays unreached' verbatim at fix_plan ~6046. Independent census: 40 of 0002's 75 literals have no non-test writer.
- **where:** `db/migrations/0002 (five verification.* literals); db/migrations/0005 (verification_map, nonresponse 72h); exchange/MERGED_DRAFTS_PROPOSAL.md Part III; statespec model.py::resolve_verified; web/src/console/lexicon.ts (five nulls)`
- **reach:** Zero pre-wire. At the wire every close would be an operator's word — the exact 'paperwork alone' outcome the ratified law forbids — and AC-1's ride-back clause stays red.
- **visionDelta:** One governed reporter/sample-scoped send class, a 72h window clock in send_policy, the class-selection act, and the confirmed/unobtainable edges — every schema seat already exists; the best-specified unbuilt thing in the territory. Then the founder's reserved RESOLVED ruling.
- **severity:** GRAVE — the vision's central honesty claim is exactly this lane; found independently by two territories.

### F-11 — After the receipt, the reporter is never told the disposition, never asked whether the fix held, and cannot file the appeal canon guarantees

- **territories:** back-half, member-surface, canon-vs-code  _(found independently by 3 territories)_
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** Canon promises the reporter is told the disposition, can be asked to clarify, asked whether the fix held, and can appeal; at HEAD the reporter's entire lifetime return is the moment-of-submission receipt. notice.clarify_sent and all appeal.* literals have zero producers, dispose_not_campus seals the verdict with no telling machinery, the six 0085 send classes are all campus-audience (and only SEEDED, awaiting ratification), no in_app adapter or member status surface exists, and appeals are permanence-guarded at the schema (0112) yet doorless — the machine can reject a reporter, the rejection is ratified as appealable, and the appeal that cannot be removed also cannot be filed. closed_not_campus's canon row reads 'reporter told' with no mechanism.
- **evidence:** sms_inbound reply is 'Your report was received.' + safety line, nothing else outbound targets a reporter; grep clarify_sent/appeal. non-test -> lexicon nulls only; spine.appeals zero non-test refs; door-the-loop-closes (15 findings on this arc) contains 'reporter' zero times. fix_plan ~4649 (SMS pivot; MEMBER-APP VISION report->track->history LOCKED), ~14404 ('no adverse-judgment surface in this repo yet').
- **where:** `packages/spine/api/app.py::sms_inbound; packages/spine/triage/ratify.py::dispose_not_campus; db/migrations/0085 (six seeded classes); 0112 (appeal permanence); ARCHITECTURE.md:258/:364/:1422; web/src (member side = ReportPage/EmergencyHelp/SafetyLine only)`
- **reach:** At the wire the person the loop exists for files into a well-mannered void: rejected untold, resolved untold, never asked, unable to appeal — the locked member vision inverted.
- **visionDelta:** Directed send classes (clarify/disposition-told/resolution-told/ride-back over the existing governed-send mechanism), a member status surface or in_app channel, and an appeal door; the locked vision names exactly this and nothing in the tree starts it.
- **severity:** HIGH — the back half's return to the person; the founder-ruled pivot and locked vision are real records, so parts are ruled deferrals rather than silent gaps. Found independently by three territories.

### F-12 — The drafted clarify question travels nowhere — two sentences of the ratified U6 turn are false at HEAD

- **territories:** understand-triage
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** Both ratified sentences ('The question travels with the card...' and 'A named human reads it, edits it if they choose, and approves it before it reaches anyone') are verbatim in the sealed prompt text; drafted_question is in _PROSE_FIELDS and withheld from the seal; no store, web, verifier or console surface carries it; clarify_responder_only seals as a permanent fact about a question that exists only in process memory.
- **evidence:** Live pass with drafted_question='Which stairwell are you in?' -> u6 sealed output _prose_withheld includes drafted_question; count of 'Which stairwell' over event_staging and ai_runs -> 0 and 0; pipeline.py:883 itself discloses 'No send, notify or compose path consumes drafted_question today'. runs.py:35 'an operator cannot yet be shown a step's rationale... docketed'.
- **where:** `packages/spine/understand/prompts.py (u6 turn); understand/runs.py::_PROSE_FIELDS; understand/pipeline.py::_seal_pipeline`
- **reach:** Every pass pays a model call for a question that evaporates; at the wire the responder arrives without it and the operator cannot read what the record says must be human-approved.
- **visionDelta:** The docketed shreddable prose home plus a card_evidence path showing U6's draft to the named human; until then the ratified turn asserts machinery that does not exist.
- **severity:** GRAVE at the wire — a ratified safety sentence with no mechanism; a human still reaches the card, so what is lost is the question, not the person.

### F-13 — The member is handed no working thread to their own report: queued reporters get no handle, admitted reporters get a reference that resolves nowhere and a false 'someone owns this'

- **territories:** front-door, member-surface  _(found independently by 2 territories)_
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** The queued route returns card_id:None/report_id:None while submit_report holds the overflow_id one frame below and throws it away; the complete GET census of app.py has no member-facing report read of any kind. The admitted banner says 'reference {card_id[:8]}. A named person owns what happens next; you can ask about this report' — but assign_card's only caller is a later console act (nobody owns the card at render), the 8-char reference resolves nowhere (POST deflection-rendered -> 422 on the typed uuid, GET ledger -> 401, no search/prefix endpoint), and SMS's admitted reply carries no reference.
- **evidence:** Flood 24th POST -> 200 queued with null ids while drain printed the dropped overflow_id UUIDs; ReportPage banner verbatim; TestClient 422 and 401 reproduced live; grep assign_card callers -> console_assign_card only. F11 docket at fix_plan:11403 with its cure sketch ('a confirmation keyed by overflow_id'); the identical class was prosecuted one panel over (Holds.tsx 'four statements about people the system cannot know').
- **where:** `packages/spine/api/app.py::create_report -> ReportOut / sms_inbound; damper.py::submit_report (returns overflow_id); web/src/ReportPage.tsx admitted+queued banners; console_api.py (uuid.UUID params)`
- **reach:** Zero pre-wire. At the wire: exactly the members who report during a flood leave holding nothing; every admitted web reporter carries a reference that dead-ends; the staff member answering the phone has no tool to resolve what the surface told the member to bring.
- **visionDelta:** A durable unguessable receipt for every disposition (overflow_id or a token), honored across the drain (queue-row->card mapping exists at landing, driven), and one member read: received/queued/being read/a named person owns this — or tell the truth in the banner. F11's sketch already contains the key design.
- **severity:** MODERATE-HIGH on the vision axis — nothing false to the machine today; 'the back half returns to the person' currently begins with the person owning no thread. Found independently by two territories.

### F-14 — The shipping runtime role can forge ratified platform law: unguarded INSERT/UPDATE on every RLS-exempt GLOBAL table

- **territories:** data-spine
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** On the exact NOSUPERUSER/NOBYPASSRLS role the app connects as (spine_app), a session can UPDATE the E9.2 blast-radius cap, the campus window and the AI spend ceiling (rows keep the founder's ratified_by name), INSERT unratified verbs into the closed vocabulary and seal events with them, and INSERT forged releases, member-facing notice-template sentences, model prices/routes and applied-migration ledger rows — because these 14 tables are RLS-exempt and the write grant over them is defended by no AUTHORIZATION guard, while the one fortified sibling (the freeze row) refuses the identical write. Format/typed CHECKs validate shape, not authenticity, so they do not stop the forge; DELETE is closed by privilege absence, so the vectors are exactly UPDATE + INSERT.
- **evidence:** SET ROLE spine_app (rolsuper/bypassrls/canlogin all f): UPDATE blast_radius_cap -> {'cap':999999}, ratified_by unchanged; campus_window and ai_spend_ceiling likewise; event_literals('notice.forged') + a sealed event using it OK; releases/notice_templates/schema_migrations forged OK; CONTROL: UPDATE global_send_freeze -> 'the gravest switch is never anonymous'. 14 tables relrowsecurity=false = the GLOBALS set; 12 have zero runtime writer; zero SECURITY DEFINER functions; replica-mode denied.
- **where:** `db/migrations/0116 (role + blanket GRANT); GLOBALS allowlist in db/apply_harness.py; forbid_release_mutation (BEFORE DELETE/UPDATE/TRUNCATE only); 0083 freeze guards scoped WHEN policy_key='global_send_freeze'; test_access_matrix.py`
- **reach:** Zero today (spine_app NOLOGIN until Gate-A). At the wire this is the single identity the whole loop connects as; the dispatch fence reads blast_radius_cap straight from send_policy with no independent clamp, so a forged cap defeats the E9.2 threshold at the fence. Any app compromise inherits every write above with no further escalation. Conditioned on a separate app compromise — no HEAD path performs these writes.
- **visionDelta:** Keep 0116's 'capability broad, isolation by RLS' promise literally: SELECT-only on the 12 read-only law tables, INSERT/UPDATE narrow to the two genuine writers — or extend 0083's named-human/migration-only discipline to every ratified send_policy row. And the instrument must stop certifying INSERT=UPDATE=True uniformly over tables with no RLS.
- **severity:** HIGH — the highest-cost schema-law gap: it lands on the role the system ships as, reaches the gravest safety levers and the closed vocabulary/release/member-sentence/ledger tables, needs no escalation, and is certified correct by the access-matrix on an 'isolation by RLS' rationale that does not exist for these tables. Least-privilege / defense-in-depth, conditioned on a separate compromise.

### F-15 — The campaign's memory has no machine guard: fix_plan.md's append-only convention and evals/records' integrity are enforced only by hand habit

- **territories:** instruments, record-ledger  _(found independently by 2 territories)_
- **kind:** missing_or_thin  ·  **provenance:** TREE_DRIVEN
- **claim:** No instrument enforces the ledger's append discipline or landed-record integrity (verified by absence at HEAD), and the one near-miss on record was caught by a hand-run diff-shape check never wired anywhere. The invariant is subtler than 'byte-identical once landed': a sweep of all 121/125 records found six lawfully modified since landing (append-by-design logs, run-JSONs grown across fires, one dated disclosed door-verdict correction), and fix_plan's own header sanctions pruning — so a wired guard needs a codified sanctioned-change lane. No instrument witnesses door-record integrity either; the constitution chains the sibling vault layer but not these.
- **evidence:** grep 'fix_plan' over evals/*.py, workflows, land.sh, loop.sh -> only check_pins existence-check + prose; no append-only enforcement anywhere; per-record git rev-parse over 125 files -> 6 modified, each a landed PR (redoor-wave2 = a dated CORRECTION strike). The Eighth Council banner names the near-miss ('reading 88 91 where a pure append reads N 0').
- **where:** `fix_plan.md (header line 5; Eighth Council banner); evals/records/*.md; evals/check_pins.py CANONICAL (existence-only); absence of any checker symbol; 3_Engineering.md E9.3/E16.5`
- **reach:** Every future session and door — the house law is 'check the adjudication record first', so a silent rewrite poisons every later verdict; a hand or agent could land on a stale/erased ledger, which the record shows nearly happened once. Integrity currently holds by habit alone.
- **visionDelta:** Wire the check that caught the class once, at landing or as a GATES row: diff fix_plan.md against merge-base refusing deletions outside codified sanctioned regions; hold evals/records/* to no-silent-change (landed dated corrections, or append-by-design logs). First codify the sanctioned-mutation law the header only gestures at.
- **severity:** GRAVE — the record every other instrument's honesty is adjudicated through is the one thing no instrument watches, with a near-miss on file. Found independently by two territories.

### F-16 — The proof chain's inaugural external anchor seals a ledger state no commit can produce — the stamped bytes survive only as one unreachable git blob any gc erases

- **territories:** record-ledger
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** The DigiCert token binds sha256 d8dcadd7... byte-equal to DIGEST.txt; none of the 431 distinct fix_plan.md blobs across all 470 commits hashes to it, and the banner's 'at the Ninth Council tip' is false (every committed tip hashes 1e559d4f...). But 'never preserved' is refuted in one clause: git fsck finds unreachable blob fbb894ac... (998,782 bytes, begins '# fix_plan.md') hashing exactly to the stamped digest — producible today only from this one clone's object store; no ref, no remote, no record points at it, and git gc --prune destroys it.
- **evidence:** openssl ts -reply -> Granted, message data d8dcadd7...; shasum HEAD:fix_plan.md = 1e559d4f...; 470 commits / 431 unique blobs each sha256'd -> zero matches; git fsck --unreachable -> 191 dangling, fbb894ac matches the digest exactly.
- **where:** `evals/records/tsa/DIGEST.txt + digicert.tsr; fix_plan.md:14956 banner; packages/spine/proof/tsa.py; dangling blob fbb894ac902907c6c66324465003c9dd45f691ce`
- **reach:** Zero pre-wire. At the wire the RFC-3161 layer is E9.3's custody-independent credibility mechanism; the inaugural link is auditable today ONLY via fsck archaeology of one machine, and 'permanently unauditable' becomes literally true at the first prune.
- **visionDelta:** Rescue blob fbb894ac into a ref or evals/records/ file, record commit/blob beside the digest in DIGEST.txt, append the correction to the banner — before any gc runs. The extraordinary version stamps only bytes it has first made permanent.
- **severity:** SERIOUS — the correction converts a permanent-loss story into a race against garbage collection, which is worse to leave unrecorded.

### F-17 — The newest banners quote sentences that never existed in any persisted source

- **territories:** record-ledger
- **kind:** defect  ·  **provenance:** TREE_DRIVEN
- **claim:** fix_plan.md:17399 attributes two verbatim spans to 'the ledger claim' and grades their exact wording; git grep + pickaxe over full history shows both entering history only in the refuting commit itself, and evals/records/ contains neither. A second banner (:17636) attributes a paraphrase inside the attributed-verbatim form ('only all three together expose it' vs the door's 'Only reading all three together exposes it'). One correction: check_record grades TWO of the three spans NO_SOURCE; the third is under the 25-char floor and is invisible, not graded.
- **evidence:** git grep 'never grades' -> :17399 + an unrelated DECISIONS line; 'nobody has driven' -> :17400 only; log --all -S -> both enter in bd42c28/5617963 (2026-09-01, the refuting commit); grep over evals/records -> zero. Both spans dated inside the class the instrument declares resolvable.
- **where:** `fix_plan.md:17399-17400 and :17636; evals/records/door-the-fifth-arm-2026-09-01.md:302`
- **reach:** Zero pre-wire. At the wire the self-refutation genre — the record's most impressive — is unauditable exactly where an auditor starts, because the sentence being executed cannot be produced from any persisted source.
- **visionDelta:** Attributed spans carry a source (file:line or record name) or are written as reported speech; a refuted claim is quoted from the line that held it. Both instances postdate every mechanism needed; only practice stands between (a third slip in the same region is driven).
- **severity:** SERIOUS — two minted spans plus one promoted paraphrase, in the newest 600 lines, with the instrument-corroborated count corrected from three to two.

### F-18 — The quotes instrument cannot tell a fabricated quotation from the ledger honestly quoting its own earlier sentence

- **territories:** record-ledger
- **kind:** indistinguishable_guard  ·  **provenance:** TREE_DRIVEN
- **claim:** quotes() excludes fix_plan.md from its own corpus ('leaving it in forged passes on the first measure of this class'); the live run yields 320 spans -> 206 RESOLVED / 40 PARTIAL / 74 NO_SOURCE; 9 of the 74 occur >=2 times inside the normalized ledger itself (quote + quoted original) — honest correction-idiom self-quotes graded identically to fabrications. A second false-negative species: punctuation moved inside the quote marks (a real sourced quote grading NO_SOURCE). The five self-reported blind spots name neither class.
- **evidence:** check_record loaded via importlib; quotes(verbose) -> 206/40/74 (exact); independent norm-count -> exactly 9 spans with count>=2; fix_plan:17418 'Strike, and re-author...' resolves to door-the-strike:3 except a comma inside the quotes; _norm_quote strips periods only.
- **where:** `evals/check_record.py quotes() (record excluded from corpus); SELF-REPORTED BLIND SPOTS docstring; self_test() case 8`
- **reach:** Anyone running the checker; 9/74 (12.2%) of the NO_SOURCE class is honest self-quotation today, teaching readers to discount the very verdict that would catch F-17-class minting.
- **visionDelta:** Split the verdict: a span resolving within the record becomes SELF_QUOTED (honest when correcting, forged only when offered as external corroboration); the norm/count machinery exists, ~6 lines plus a self-test case; and a normalization fix for punctuation-inside-quotes.
- **severity:** MODERATE-SERIOUS — every number re-derived to the digit.

### F-19 — Manual route's override() validates owner_ref for visible characters only — phantom seats and person-shapes seal as routing success on the designed path for the most dangerous cards

- **territories:** route-console, understand-triage  _(found independently by 2 territories)_
- **kind:** indistinguishable_guard  ·  **provenance:** TREE_DRIVEN
- **claim:** override() checks owner_ref only for visible characters, so an invented desk is sealed into the append-only record as route.resolved and the card moves to active/owner_assigned owned by nothing, while assign_card refuses the same phantom with a 409-bound ValueError; the unvalidated door is the DESIGNED path for elevated cards (always refused into routing_exception for a named human to place). The same function also applies no campus-list membership and no pii.addresses_a_person refusal, so an email-shaped owner_ref (the DESK the card is placed on, consumed downstream by the notice) seals verbatim — and unlike ratify's entity_ref, the override's owner IS the routing outcome, re-checked by no later organ.
- **evidence:** Worker-232: override(owner_ref='seat-this-desk-does-not-exist') -> ACCEPTED, card active/owner_assigned, graph.nodes rows 0, spine.operators rows 0; assign_card(same) -> ValueError 'matches no operator seat'. Worker-241 probe_d: override(owner_ref='j.okonkwo@example.edu') -> ACCEPTED, route.resolved sealed with the email verbatim. grep 'graph.nodes|duty_seat' over api/console -> zero.
- **where:** `packages/spine/route/apply.py::override (has_visible_character only); api/console_api.py::ManualRouteIn (str 1-200); contrast assign/store.py::assign_card (spine.operators existence check)`
- **reach:** Zero pre-wire. At the wire: the highest-stakes class (elevated cards) routes exclusively through this door; one typo yields a permanently fully-handled-looking card owned by nobody, or a person-address in the routing slot — in insert-only tables.
- **visionDelta:** An existence check at the chokepoint (the same locked-room argument ratified for assignees) plus a served seat directory; owner_ref against the campus list with a typed override and a pii-shape refusal — noting the two doors validate against different vocabularies (graph duty seats vs spine.operators handles), a fork the cure must name.
- **severity:** GRAVE — a success indistinguishable from a failure on the designed path for the most dangerous cards, and a driven contradiction of the ledger's own 'unlawful everywhere' sentence. Found independently by two territories.

### F-20 — The routed-but-never-assigned card is watched by no clock — the ACTIVE base is the one seam the silence-noticing engine never sweeps

- **territories:** route-console, back-half, canon-vs-code  _(found independently by 3 territories)_
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** After routing_success a card sits in active/owner_assigned with no assignment row and NOTHING watches it — 'active' is absent from _CARD_WAITING_BASES, the ack arm reads only assignment_states, and the route-sealed ack_deadline/accepted_sla have zero production consumers — while the identical card one base earlier (routing_exception) IS swept, so the machinery is sound and 'active' is precisely the gap. The statespec's stale_escalate guard INCLUDES Base.ACTIVE; the sweep excludes it, disclosed nowhere. acknowledged_at also has no reader (no work-deadline column, no policy, no sweep arm), so the post-ack 'work clock' the docstrings assert never fires.
- **evidence:** Worker: routed card (sealed ack_deadline, accepted_sla) -> assignment_states 0; backdated 3 days -> sweep_stale all zero; CONTRAST routing_exception card backdated 3 days -> card_tasks 1. Back-half: two 10-day-old ACTIVE cards -> sweep_stale {0,0,0}, stale_pending false on both, so paging arm 1 can never fire. grep accepted_sla non-route non-test -> DDL + comment + an empty COPY block.
- **where:** `packages/spine/escalation.py::sweep_stale (_CARD_WAITING_BASES, no 'active') / ack arm; route/resolve.py::Assignment.accepted_sla/ack_deadline (write-only); assign/store.py::acknowledge (acknowledged_at no reader); statespec stale_escalate guard (admits ACTIVE)`
- **reach:** Zero pre-wire. At the wire: a card routed at 02:00 with the dispatcher asleep is escalated by nothing — the §5.4 quiet-veto shape one seam earlier than where it was cured; permanent-ACTIVE is every routed card's final resting place (F-09), and it is precisely the base nothing sweeps.
- **visionDelta:** The gap watched — 'active with no assignment row' joins the waiting sweep (the statespec guard already admits ACTIVE), or assignment auto-opens from the route's sealed deadline; plus a work-deadline seat or a ratified active-waiting clock. One founder ruling plus one WHERE clause.
- **severity:** GRAVE — the contrast probe removes the last alternative (a broken sweep); found independently by three territories.

### F-21 — Routing's answers reach no human: no surface renders the sealed §5.2 payloads, and the purpose-built spine.routing_records table has no writer

- **territories:** route-console
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** Every §5.2 output — owner_ref, backups, ack/SLA clocks, exception reason, partial path — lives only in sealed event payloads no console read RENDERS (the ledger serves payload KEYS only; QueueRow and DispatchAssignment carry no route answer; no web fetch touches any route read). A gated one-click JSON export exists (Ledger.tsx sealbtn -> export_card ships full payload VALUES), so the answers are reachable-but-uninterpreted, not sealed. And spine.routing_records — the table 0004 creates 'explainable, replayable' with rule_path/owner_ref/accepted_sla/ack_deadline/override_reason — is written by NOTHING, the natural home of the missing read.
- **evidence:** grep routing_exception|partial_path over console/api/web -> 3 docstrings, zero reads; queue _SQL 20 columns, none owner/reason; worker-232 route_card sealed reason+partial_path into event_staging; INSERT INTO spine.routing_records grep -> only a test asserting the console does NOT write it; count after 3 route_card + an override -> 0 rows; the preserved paid-run COPY block is EMPTY.
- **where:** `route/apply.py::route_card; console/queue.py::QueueRow/_SQL; console/ledger.py (payload_keys); web/src/console/Ledger.tsx (export anchor); db/migrations/0004 spine.routing_records (no writer)`
- **reach:** Zero pre-wire. At the wire: every routing exception is a stuck safety report whose reason is readable only by downloading and hand-parsing a JSON proof bundle; every manual placement and dispatch assignment is made without a rendered answer from the graph.
- **visionDelta:** A card-scoped route read (reason, partial path, owner/backups, release) rendered in the case-room/holds stack — writing spine.routing_records is the natural carrier; plus the payload-value person-data ruling ledger.py already flags 'flagged, not taken'.
- **severity:** GRAVE (one notch under the maker) — reachable-but-unreadable rather than sealed to everyone; at 3am the console still cannot answer 'why is this card stuck and who owns it'.

### F-22 — A STOP recorded during a hold is driven through at release — drive-time law never re-reads consent

- **territories:** notify-outbound
- **kind:** defect  ·  **provenance:** TREE_DRIVEN
- **claim:** The mint-time suppression read (send.py:451) is the ONLY consent read in the outbound path; _drive_queued and verify_hold_epoch (the two functions release/resume route through) read the artifact and queued rows and NOTHING from channel_suppressions or member_contacts. So a STOP landing after the row is minted is never re-consulted, and the held send fires at release. Routine is the sole held class and quiet hours 21:00-08:00 is the designed overnight window, so the hold is the normal nightly state.
- **evidence:** CASE A: staged a queued sms deferred +6h; record_endpoint_suppression(sms_stop) -> live suppression row; brought the clock forward; release_deferred -> accepted 1; the Adapter captured a wire call to the STOPPED endpoint; row_after gateway_accepted. Code: _drive_queued/verify_hold_epoch contain no channel_suppressions reference.
- **where:** `packages/spine/notify/send.py::release_deferred / _drive_queued; dispatch.py::verify_hold_epoch (five legs, no consent leg)`
- **reach:** Uniformly zero pre-wire. At the wire: any member who texts STOP while a routine notice is held for them overnight; population uncountable pre-wire.
- **visionDelta:** The docket's own cure (fix_plan.md:12867): re-consult suppression in _drive_queued — one query per notice at the moment bytes leave, the store already exists. Close the gap between mint-time and drive-time consent.
- **severity:** Mechanism certain; severity between the record's LOW/MED docket and the maker's HIGH — the only outbound path where the machine completes a send a member affirmatively forbade, recorded gateway_accepted.

### F-23 — The blast-radius cap can be moved with no attribution, and the fence's refusal cites a superseded cure

- **territories:** notify-outbound
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** No code path, route or trigger performs or attributes a cap change: 0083's two attribution triggers are gated WHEN policy_key='global_send_freeze', so a cap UPDATE fires only 0068's version bump — no actor, no reason, no episode. Meanwhile the over-cap refusal an operator reads still cites the PRE-Slate-F two-person ceremony ('unbuilt'), which Slate F replaced with 'a named human raises the cap with a reason'. Scope: 'by anyone' overstates — there is no app write-role yet; the write surface is the worker's own DB credential.
- **evidence:** CASE E: bare same-conn UPDATE cap 150->0, no refusal; over-cap claim -> EpochStale citing the unbuilt two-person ceremony; fresh connection with NO freeze_actor GUC UPDATE cap to 99 -> rowcount 1, send_freeze_episodes 0. The only actor/episode UPDATE-triggers on send_policy are pinned to global_send_freeze.
- **where:** `packages/spine/notify/dispatch.py::current_epoch (cap refusal) / verify_hold_epoch; db/migrations/0083 (freeze-only triggers); 0068 (send_policy_bump, no actor)`
- **reach:** Zero pre-wire; at the wire the write surface is the deploy worker's DB credential. The control bounds how many people one signature reaches, and the operator in a real over-cap emergency is pointed at a ceremony canon already replaced for the pilot.
- **visionDelta:** The freeze's own precedent applied to its sibling: a set_cap act (named human + reason), an 0083-class episode/trigger refusing an unattributed cap write, and the refusal sentence rewritten to Slate F's ratified cure.
- **severity:** MEDIUM-HIGH (maker's word) — nothing sends wrongly today; at the first over-cap emergency the lawful path is undoored, unattributed, and misdescribed by the refusing gate.

### F-24 — The escalation/page storm has no damper: canon's cluster-collapse (B-13 generalized by W3-4) has zero code

- **territories:** canon-vs-code
- **kind:** missing_or_thin  ·  **provenance:** TREE_DRIVEN
- **claim:** No cluster/collapse mechanism exists anywhere (grep cluster over non-test spine -> zero); the sweep opens one task per waiting card per kind, the page lane pages per task, nothing detects a shared cause; Storm.tsx is a queue-screen storm BRIEF, not a damper.
- **evidence:** escalation._open ON CONFLICT (tenant,card,kind) per-card; 0120 page_one_per_subject per task; ARCHITECTURE:844 damper sentences verbatim ('collapses to one incident with the cohort attached... the operator four hundred times'); GROUNDWORK_VERIFICATION:343 still lists B-13 among the P2s.
- **where:** `packages/spine/escalation.py::_open; db/migrations/0120:121; ARCHITECTURE.md:844-859`
- **reach:** Zero today (seam-fed). At the wire: the first breaker-open night is canon's '400 tasks on the lone business-hours human' plus a page storm to the one on-call.
- **visionDelta:** Detect N same-kind breaches sharing a live cause in a window; one incident row with the cohort; per-card timers held; one page naming the dependency. Needs a founder threshold ruling first.
- **severity:** HIGH at the wire, MEDIUM urgency now — every ingredient it collapses is itself still seam-fed.

### F-25 — Seven ratified SMS bodies send a frightened person to a link whose page publishes no words

- **territories:** notify-outbound
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** _notice_html's signature carries no words parameter and emits verbatim 'The notice's own content is not published here yet'; notice_page's SELECT pulls no template/artifact columns; 0104's seven FOUNDER_RATIFIED bodies each end 'Open the link in this message for what is known/what changed'. So the signed SMS directs the reader to a page that structurally cannot render the signed words. Ruled Q16 ('gets the sealed words as the words arc's next piece, doored like pieces 1-3').
- **evidence:** Read at HEAD: _notice_html signature + honesty string; notice_page SELECT; 0104 seven INSERT rows (grep 7 'Open the link' hits, all FOUNDER_RATIFIED).
- **where:** `packages/spine/api/app.py::_notice_html / notice_page; db/migrations/0104 (seven ratified bodies)`
- **reach:** Zero pre-wire. At the wire: every recipient of every notice — the loop's only member-facing surface after the SMS, read at the moment of highest fear.
- **visionDelta:** The ruled Q16 piece: the same signed bytes plus the open-the-link instruction rendered on /n/{token}, under the shield's no-other-person law. The hard part (words signed and hash-bound) is done.
- **severity:** MEDIUM-HIGH (maker's word) — ruled and queued, so the delta is schedule not discovery; at the wire the single most visible gap in the loop, embedded in ratified text.

### F-26 — An unset page-base URL ships a dead example.edu notice link recorded as success — the one silent failure among the five env names

- **territories:** notify-outbound, wire-deploy  _(found independently by 2 territories)_
- **kind:** indistinguishable_guard  ·  **provenance:** TREE_DRIVEN
- **claim:** An unset SPINE_PAGE_BASE_URL falls back to a placeholder domain inside the wire bytes; the send is accepted and recorded gateway_accepted, indistinguishable from a correct deploy. It is the ONLY silent env default in the notify package and the only one of the five secrets.tf names that fails silent — every other os.environ read refuses loudly (a worker with no DSN crashes with a named KeyError).
- **evidence:** CASE B with the var popped: run_send accepted; captured wire body's last line 'https://notice.example.edu/n/<token>'. Contrast from the built image: worker with no DSN -> KeyError 'SPINE_DATABASE_URL' (loud). send.py:738 is the only production reader with a literal default; grep of fix_plan/records -> zero.
- **where:** `packages/spine/notify/send.py::_drive_queued (send.py:738); infra/secrets.tf (five-name contract)`
- **reach:** Zero pre-wire. At the wire: every recipient of the first misconfigured deploy taps a dead link on E15.3's dying phone — a dead link plus the wordless page (F-25) leaves the member with one signed sentence and nothing behind it.
- **visionDelta:** Refuse to dispatch with a named cause when the base is unset (the abstain-to-a-named-human pattern the codebase already uses for the cap), or a startup contract check on the five names. Three lines.
- **severity:** MEDIUM-HIGH — silent, member-facing, contrary to the campaign's never-silent seed law, trivially cured. Found independently by two territories.

### F-27 — The page lane's outbound half is a row and a seal: no channel, one contact, a stale escalation that dead-ends

- **territories:** notify-outbound
- **kind:** vision_gap  ·  **provenance:** TREE_DRIVEN
- **claim:** The after-hours answer to a breach, a quarantined seal, or an unreached high-need member is an INSERT into spine.pages plus a page.sent seal on channel='seam' — 0120's CHECK forbids any other channel, no adapter exists behind the seam, oncall_contacts is keyed PRIMARY KEY (tenant_id) so there is exactly one contact per campus, and the one escalation an unacked page gets is a single stale seal (sweep requires stale_sealed_at IS NULL, so once stale-sealed the page can never be picked up again).
- **evidence:** test_paging 12 green; 0120 channel CHECK ='seam' and oncall_contacts one-per-tenant; sweep_pages stale arm sets stale_sealed_at and seals cascade:'none_configured' — nothing further fires.
- **where:** `packages/spine/paging.py::sweep_pages / _page; db/migrations/0120 (channel CHECK, oncall PK tenant_id)`
- **reach:** Zero pre-wire. At the wire: the entire after-hours safety net — a 2 AM high-need unreached member produces a database row a human sees at 9 AM, and 0091's 'immediately' is honored by the record, not by a phone.
- **visionDelta:** The wire-gate adapter behind the seam, a second rung when the ack clock lapses, and something that watches (§8.4's own warning that a fact on a chain is not a monitor). Law, idempotence, ack ceremony and honesty are built and witnessed.
- **severity:** MEDIUM (maker's word) — fully disclosed and staged for the wire gate; the schema facts and the dead-end stale arm are certain.

### F-28 — Cross-card guidance coherence (B-17) is a table with no writer

- **territories:** canon-vs-code
- **kind:** missing_or_thin  ·  **provenance:** TREE_DRIVEN
- **claim:** spine.coherence_tasks exists (recipient_ref, conflicting_notice_refs, involves_harm_correction) but grep over packages AND web -> zero files reference the table at all, tests included. No code path compares a recipient's live notices before dispatch, so nothing stops 'use Ramp X' and 'Ramp X is closed' reaching one person.
- **evidence:** DDL read; dispatch/compose surveyed (no recipient-level cross-card pass); ARCHITECTURE:702 'deterministic pass over the recipient's live...'; fix_plan:4183 piece-C 'the RE-NOTIFY WIRING zero callers today'.
- **where:** `db/migrations/0007 (coherence_tasks DDL); notify/dispatch.py + compose.py; ARCHITECTURE.md:702`
- **reach:** Zero today (notice_active barely reachable; the G-21 delivery lifecycle is a real dependency). At the wire with two live incidents: nothing stops contradictory guidance reaching one person.
- **visionDelta:** The deterministic recipient-set intersection at the dispatch fence, holding on contradiction into the staged coherence_tasks row, clocked in the W3-2 class.
- **severity:** MEDIUM now / HIGH at multi-incident scale — schema staged, check absent.

### F-29 — The card's resolve and protect axes are frozen decoration: the real acts land in side tables and never reach the tuple the terminals read

- **territories:** back-half
- **kind:** defect  ·  **provenance:** TREE_DRIVEN
- **claim:** The runtime performs the facts the axes exist to reflect — acknowledgment, impact sealed, audiences served/discharged — but every performer bypasses the card tuple, so a real card reads owner_assigned/impact_assessing forever regardless of what happened; the model-is-law promise is broken for two of five axes by DIVERGENCE, not just absence. Only walk.py and apply.py touch resolve/protect, both recomputed from a default-axes CardState. G-18's own in-scope list promised acknowledgment drives resolve_ack; the built slice landed acknowledgment without the drive.
- **evidence:** Live: assign_card + acknowledge on a routed card -> assignment row + staged seals, SELECT base,resolve,protect unchanged (active/owner_assigned/impact_assessing). test_console_holds F9 'no production writer ever advances cards.resolve or cards.protect'.
- **where:** `assign/store.py::acknowledge; notify/draft.py step 6; protect.py + notify/lifecycle.py; walk.py + route/apply.py (default-axis recomputes); statespec INTERNAL_ACTIONS`
- **reach:** Every card's tuple is a partial lie to any reader today; at terminal-wiring time it becomes the first build hand's trap — backfill from side tables or teach the writer to recompute, a migration-shaped decision.
- **visionDelta:** Either the axes move in the same transactions as the acts, or they are formally declared projections derived from the side tables. HEAD does neither and says neither.
- **severity:** HIGH — compounding with every sealed act, directly under F-09's future build.

### F-30 — The discharge law — never dispose a person-facing obligation — has vacuous enforcement at the base-move layer and no wall at the store for merge and the quiet terminals

- **territories:** back-half
- **kind:** indistinguishable_guard  ·  **provenance:** TREE_DRIVEN
- **claim:** D-059's every-terminal discharge rule is enforced only by a guard commit_action evaluates against default axes (vacuously true), and the database carries no cross-row wall for it — a terminal committed over an unserved audience is indistinguishable from a lawful one at every existing layer, while the sibling escalation clause has a real store wall. 0115 and the overlay wall are ROW-LOCAL CHECKs, so they prove appetite, not the mechanism; the discharge wall needs a cross-row trigger or deferred assertion.
- **evidence:** INSERT audiences(status='unserved') on an active card, UPDATE base='merged' -> SUCCEEDED over a live unserved obligation (NO WALL); contrast stale_pending=true -> CheckViolation stale_blocks_terminals. test_console_holds leg 9 'reaches closed_not_campus with a 200... Disclosed, not fixed'.
- **where:** `statespec model.py::terminals_unblocked (obligations_met); route/apply.py::commit_action; db/migrations/0003 (row-local CHECKs); 0115 stale_blocks_terminals`
- **reach:** Dormant only because F-09 makes terminals unreachable; the day one terminal lever lands without the wall, the platform's core covenant can fail in perfect silence.
- **visionDelta:** Pair the terminal build with the ruled cross-row enforcement so the discharge law's silence and success become distinguishable at the write.
- **severity:** HIGH-latent — an honest extension of a known, ruled-deferred class.

### F-31 — The only live export surface seals no event — canon's 'an export is itself an event' has no writer

- **territories:** canon-vs-code
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** access.export_generated is ratified in 0002 and named by ARCHITECTURE as the event an export IS; the one live export route serves the chain and stages nothing; every access.* literal (6) is writer-less.
- **evidence:** grep event_staging|INSERT|access. over proof/export.py -> zero; route docstring 'still a READ and takes no act... nothing here records it'; grep export_generated over fix_plan/records/exchange/verifier -> EMPTY; audit-the-ledger carries no export item.
- **where:** `api/console_api.py::console_card_export; proof/export.py (zero event staging); ARCHITECTURE.md:1214; db/migrations/0002:100`
- **reach:** Zero today. At the wire: who obtained the campus's sealed record, when, is unanswerable from the record itself; W3-8's re-issue duty has no export rows to key from.
- **visionDelta:** Seal access.export_generated{by, card, as_of_checkpoint} in the same act that serves the bytes; register holders at activation.
- **severity:** HIGH — an undisclosed unkept promise on live, rehearsal-driven proof machinery; cheap now, corrosive after the first real export.

### F-32 — An operator acting on a landed card mid-pass destroys the pass's conclusion seal

- **territories:** understand-triage
- **kind:** defect  ·  **provenance:** TREE_DRIVEN
- **claim:** The collision arises only on conclusions routed 'triage_review' (a healthy CONTINUE conclusion seals fine past a ratified card), and only ratify/dispose are performable (merge has no lever at HEAD). Within that scope: the degraded-landing CAS raise rolls back the conclusion event, _land_for_a_human's re-seal hits the same CAS under contextlib.suppress, and the card reads assist_state 'not_run' with 8 sealed ai_runs.
- **evidence:** probe_b (card_landing 0.3s, slow low-confidence u2 -> triage_review): concurrent ratify OK, pass raised ValueError 'the card did NOT reach triage_review'; events card_landed + claim.ratified + 8 steps; pipeline_completed/degraded both False; base triaged; console.queue assist_state 'not_run'. grep 'found the card in' fix_plan+records -> zero.
- **where:** `packages/spine/understand/pipeline.py::_seal_pipeline / _land_the_card; run_pipeline except -> _land_for_a_human; triage/ratify.py; db/migrations/0026 assist_state`
- **reach:** At the wire: any operator act inside the landing-to-conclusion window on a needs-operator conclusion (the-62 records show 21-23s TTFT swings, so the window is real) loses needs_operator, causes, steps_degraded and mislabels the card not_run forever.
- **visionDelta:** The conclusion tolerates post-landing operator states the way _land_the_card tolerates triage_review: seal the verdict event, skip the move when a human carried the card onward.
- **severity:** HIGH — an unrecorded defect introduced by the newest ruling on the path it optimizes; bounded to needs-operator conclusions, exactly the cards an operator touches fast.

### F-33 — A named human's ratified claims are sealed unvalidated where the model's identical claims are quadruple-walled

- **territories:** understand-triage
- **kind:** defect  ·  **provenance:** TREE_DRIVEN
- **claim:** ratify() checks named-actor, reasoned, urgency enum, and non-blank issue_class/entity_ref only; RatifyIn adds min/max length. No leaf-vs-release, no campus-list membership, no person-shape refusal — all four of which the model's same claims must pass at the last seam before the same unerasable record.
- **evidence:** Live: ratify(issue_class='zebra.not_in_any_release', entity_ref='j.okonkwo@example.edu', urgency='critical') -> ACCEPTED; claim.ratified sealed with the zebra class and email-shaped entity; base->triaged. Model-side seams (leaf-vs-release, campus-list, pii person-shape) located and read.
- **where:** `packages/spine/triage/ratify.py::ratify; api/console_api.py::RatifyIn; contrast pipeline.py::_the_graph_release_must_be_the_one_in_force / _an_identifier_must_be_on_the_list + pii.addresses_a_person`
- **reach:** Pre-wire zero. At the wire a 2AM typo seals a person-address in the routing slot of the hash-chained record and mints an unroutable class; RoutingException fail-soft bounds the operational harm, not the record's.
- **visionDelta:** The same seams at the human edge: leaf against the release in force, entity_ref against the campus list with a typed override, pii shape refusal on entity_ref.
- **severity:** MEDIUM — same unerasable store, different door; bounded today by fail-soft routing and zero wire reach.

### F-34 — The ONE image is single-arch, but the Fargate task is ARM64-pinned and App Runner shares the tag — the first dispatch breaks half the deploy

- **territories:** wire-deploy
- **kind:** defect  ·  **provenance:** TREE_DRIVEN
- **claim:** The pipeline builds ONE single-architecture image (no --platform, no buildx anywhere) and points it at two services: an ARM64-pinned Fargate heartbeat task and App Runner. A plain docker build produces an image matching the builder's arch; the runner is amd64, so the pushed image cannot start on the ARM64-required Fargate task. Undisclosed anywhere in the tracked tree.
- **evidence:** docker build at HEAD EXIT 0; inspect Architecture -> single-arch; deploy-gate-a.yml:80 plain 'docker build' on ubuntu-latest, no --platform/buildx/QEMU; fargate.tf:38 cpu_architecture='ARM64'; apprunner.tf same tag; grep ARM64/amd64/buildx over fix_plan+records -> zero.
- **where:** `infra/fargate.tf (ARM64); .github/workflows/deploy-gate-a.yml (build step); Dockerfile; infra/apprunner.tf`
- **reach:** Zero today (nothing deployed). At the wire: the dispatch act — one of the two services cannot start on the single-arch image on day one.
- **visionDelta:** A buildx multi-platform build (linux/amd64,linux/arm64) pushing one manifest-list digest, OR a ruled retreat of the Fargate task to X86_64 with the cost stated — plus a witness asserting the built image's arch against the task definitions.
- **severity:** GRAVE (maker's word) — a concrete, undisclosed break on the first real day; the mechanical fact is certain, the App-Runner-x86 leg is training knowledge neither maker nor door verified live.

### F-35 — The deploy workflow cannot complete a deploy even fully wired — the CI-to-RDS migration transport is an undecided seam

- **territories:** wire-deploy
- **kind:** vision_gap  ·  **provenance:** TREE_DRIVEN
- **claim:** The migrate job exits 1 whether or not GATE_A_MIGRATE_PATH is set (set -> 'remains a refusal until the ruled shape replaces this step'), and deploy needs [build-and-push, migrate], so the pipeline cannot roll a deploy even after the go word — no ruled network path exists from a GitHub runner to the non-public RDS. migrate.sh itself is sound (123 migrations applied clean with sha reconciliation; both refusal gates fire).
- **evidence:** Read migrate job + deploy needs; drove migrate.sh in pg18: RUN_GATED_MIGRATE + DSN -> 'OK 123 applied, 123 reconciled, every sha matches'; no word -> exit 2; no DSN -> exit 2. Disclosed at the job comment 'OPEN SEAM, NAMED'.
- **where:** `.github/workflows/deploy-gate-a.yml (migrate job, deploy needs); infra/migrate.sh; infra/network.tf (RDS not publicly routable)`
- **reach:** Zero today. At the wire: §IV-A steps 3-6 cannot run through the pipeline; the first deploy is hand-executed or blocked until the transport is ruled and implemented.
- **visionDelta:** A ruled transport (a one-off ECS RunTask carrying migrate.sh is the shape the comment floats), implemented in the migrate job, drilled once against a scratch RDS. migrate.sh is ready and proven green.
- **severity:** MODERATE-HIGH (maker's word) — fully disclosed, so it costs no trust; the one place where what stands between HEAD and a switched-on loop is an undesigned mechanism, not a credential or a go word.

### F-36 — On every campus as migrated, the routing and paging organs are permanently 'unconfigured' — no unsealed road document carries the two-minute act that turns them on

- **territories:** back-half
- **kind:** missing_or_thin  ·  **provenance:** TREE_DRIVEN
- **claim:** The seeded tenant has timezone NULL and no migration or unsealed runbook step seats one, so assemble_window returns None on every campus as built; organ 6 routes nothing and organ 8 pages nothing, and a ratified card has no forward lever (machine won't route; manual route CAS-refused outside routing_exception; ratify is a self-loop). One edge: the organ-level window gate also swallows paging arm 3 — the ANY-HOUR high-need restore-reach page that by its own ruling never consults the window — so the gravest page class is silenced by an unrelated seam.
- **evidence:** Live: SELECT slug,timezone -> ('meridian-ridge', None); assemble_window -> None; worker organ() returns unconfigured when the seam is None; grep timezone infra/README -> 0, WIRE_GATE_CHECKLIST -> only the unrelated cascade window. window.py header 'no ratified card had ever been routed by the production worker'. Trail ends at sealed sheets/THE_ROAD_SITTINGS.md.
- **where:** `packages/spine/window.py::assemble_window; worker.py::beat organs 'ratified'/'page'; db/migrations/0075 (nullable tenants.timezone); infra/README.md; WIRE_GATE_CHECKLIST.md`
- **reach:** First real campus boots with the card-moving back half idle-by-honesty; the cure is one seated timezone nobody's unsealed checklist names.
- **visionDelta:** One wire-gate/runbook line ('seat tenants.timezone + confirm campus_window before first boot') or a setup surface — plus un-gating paging arm 3 from the window seam it lawfully does not need.
- **severity:** MEDIUM-HIGH — cheap to fix, expensive to discover live, and it throttles exactly the organs the back half depends on.

### F-37 — The gate's recorded refusal matrix is unrederivable and partly false, and -target reaches the credentials layer on the sanctioned tool

- **territories:** wire-deploy
- **kind:** unrederivable_number  ·  **provenance:** TREE_DRIVEN
- **claim:** The record's matrix ('false for every string, null, tfvars, TF_VAR_, under -target, destroy, import, refresh-only, child module') was recorded WITHOUT a tofu binary (the record admits 'tofu is not installed on this machine') and is partly false driven: plain plan and -refresh-only FIRE the gate; -destroy no-ops (gate never evaluated); -target prunes the gate variable out of the targeted subgraph and REACHES credentials — a real bypass-to-provider. The maker's own replacement over-claimed too ('-refresh-only died at credentials with zero gate messages' is false; the gate fires under -refresh-only).
- **evidence:** OpenTofu v1.12.6, dummy creds, 3x each: plain -> gate fires + STS 403; -refresh-only -> gate fires + STS 403; -destroy -> EXIT 0 'No changes'; -target ecr/s3worm -> gate NOT fired, STS 403. A second no-default required var (object_lock_retention_days) the matrix never mentioned.
- **where:** `infra/gate.tf (gate_a_go validation); infra/README.md (nine-shapes matrix); fix_plan.md D-120`
- **reach:** Zero today. At the wire: a hand with real AWS credentials running tofu apply -target=<resource> is NOT stopped by the gate; the plan reaches provider credential resolution (not proven to create a resource — no apply run).
- **visionDelta:** A one-page witness script (pinned tofu, real shapes, expected exits, dummy creds to remove the IMDS race) pasted into the record, and the README's matrix trimmed to what is true per shape.
- **severity:** HIGH (maker's word) — the gate's purpose survives, but the tree's central self-claim and the maker's replacement are both partly false, the recorded drive is unrederivable, and -target is a real gate-bypass-to-credentials.

### F-38 — WIRE_GATE_CHECKLIST.md is a dead instrument whose top action items are silently already done

- **territories:** wire-deploy
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** The founder's one-sitting wire instrument last changed 2026-08-11 while the tree moved: item 1 ('Raise the gate runner cap 900s->1800s') is UNTICKED yet already done (run_evals.py:267 timeout=1800), and the checklist still says edit 'line 1044' (a stale pointer); item 2 ('pii-lint placeholder') is stale (a real command exists); and it cites a 'live Cloudflare deploy' that never existed in this repo.
- **evidence:** git log -1 -> b9894ca 2026-08-11; grep timeout= -> 1800; checklist line 32 'line 1044'; grep pii-lint -> real command; grep cloudflare -> only RESEARCH/router notes + fix_plan Q-2 owed.
- **where:** `WIRE_GATE_CHECKLIST.md (items 1-2, Cloudflare line) vs evals/run_evals.py + git history`
- **reach:** Zero today. At the wire: the wire sitting itself — the instrument built for that hour misdirects the one person the whole gate waits on (redo done work, follow a wrong map).
- **visionDelta:** Boxes moved in the same commit as the work, pointers by anchor not line number, a header linking to current deploy law, and a staleness tripwire (a door refusing when a ticked-in-tree item is unticked in the sheet).
- **severity:** MODERATE in code terms / HIGH at the sitting (maker's word) — nothing executes the file; the staleness facts are certain.

### F-39 — A malformed notice token answers a frightened person with raw pydantic JSON

- **territories:** wire-deploy
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** The most likely mangled-link shape — a single-segment non-UUID token — is refused by the uuid.UUID path converter as a 422 with raw pydantic validation internals (machine JSON), while the empty/multi-segment shape gets the SPA shell. The valid-but-unknown-UUID flat-404 contrast is DB-dependent and unverified here (no DB).
- **evidence:** Live against the built image (no DB): GET /n/notatoken -> 422 application/json with uuid_parsing detail; GET /n/ -> 200 SPA; GET /n/<valid-unknown-uuid> -> 500 text/plain (no DB; the maker's DB-backed run got 404). grep test_notice_page -> no test pins the 422 shape.
- **where:** `packages/spine/api/app.py::notice_page (token: uuid.UUID) + the mount_console catch-all`
- **reach:** Zero today. At the wire: any member whose SMS client truncates or mangles the token link — §IV-A step 7 checks this page 'lands on a dying phone' (E15.3).
- **visionDelta:** Accept the token as str, parse inside, and hand non-UUID shapes to the same Stranded rendering the empty shapes get (or an HTML 'this link is damaged' page with the 911 line). The who-reads-the-answer law is already written; one branch doesn't follow it.
- **severity:** MODERATE (maker's word) — narrow trigger, lands on the most vulnerable reader on the exact surface the checklist singles out; the 422 branch certain, the 404 contrast DB-dependent.

### F-40 — The Gate-A monitoring floor pages nobody, and its central alarm is promised zero-code while the scaffold proves it needs code

- **territories:** wire-deploy
- **kind:** vision_gap  ·  **provenance:** TREE_DRIVEN
- **claim:** Harm-risk alarms land on an SNS topic with no subscriber (subscription only a commented TODO); exactly one metric alarm exists (api_5xx); the last_beat_at staleness alarm does not exist and — per the scaffold's own note — 'reads a DATABASE value, so it needs an emitted metric or a scheduled probe', which contradicts the runbook's 'the whole heartbeat monitor, zero new code, A38' (A38 is the console last-beat SURFACING, not a CloudWatch alarm). No external uptime check or status page exists.
- **evidence:** grep cloudwatch.tf: subscription only in comment, 1 metric alarm; grep last_beat/route53/uptime/status.page infra/*.tf -> only prose; cloudwatch.tf:58 'NAMED OPEN, NOT BUILT ... needs an emitted metric or scheduled probe'; fix_plan:3097 A38 = console surfacing.
- **where:** `infra/cloudwatch.tf (SNS topic + single api_5xx alarm) vs infra/README.md §IV-A step 9`
- **reach:** Zero today. At the wire: step 9 is the floor under the §8.4 pilot promise — until the ntfy endpoint and a beat-staleness emitter exist, a dead heartbeat worker is invisible to paging (healthz stays green by design).
- **visionDelta:** A scheduled probe or emitted metric for beat staleness, the ntfy subscription resource ready to take his endpoint, and the runbook's A38 parenthetical corrected to 'measurement exists; the alarm is new code'.
- **severity:** MODERATE (maker's word) — every piece disclosed at the site; one plank promised at a price the tree itself refutes.

### F-41 — CI gates on Python 3.12 while the shipped artifact runs 3.14 — flagged 2026-08-23, unmoved at HEAD

- **territories:** wire-deploy
- **kind:** vision_gap  ·  **provenance:** RECORD_DERIVED
- **claim:** The merge gate never executes the interpreter the production image ships: ai-code-gates.yml pins python-version 3.12, the Dockerfile pins python:3.14-slim. Recorded under HIS FLAGS (fix_plan.md:260 'moving CI to match is HIS HAND'). The specific assertRaises 3.12-vs-3.13 behavioral split the maker cites was not re-verified; the driven core (CI 3.12 vs image/local 3.14) is certain.
- **evidence:** grep python-version -> 3.12; grep python:3 Dockerfile -> 3.14-slim; the door's image drives ran 3.14; fix_plan:260 HIS FLAGS block verified.
- **where:** `.github/workflows/ai-code-gates.yml (3.12) vs Dockerfile (3.14-slim) + fix_plan.md:260`
- **reach:** Zero today. At the wire: every gate-green claim is about an interpreter the campus will never run; version-specific breakage ships unexercised.
- **visionDelta:** The founder's one-line canon edit moving CI to 3.14 (or a matrix of both) — already specified by the runbook's own sentence.
- **severity:** MODERATE (maker's word) — known and disclosed, so it costs no trust; stays on the list because the merge oracle and the artifact must be the same machine.

### F-42 — Nothing guards image buildability between arcs — today it is green, and only this drive says so

- **territories:** wire-deploy
- **kind:** missing_or_thin  ·  **provenance:** TREE_DRIVEN
- **claim:** No instrument builds the Dockerfile between arcs: ai-code-gates.yml has no docker step, and deploy-gate-a.yml's build job is gated shut. 36 commits touched web/ or packages/ since 2026-08-23, unwitnessed for buildability — the artifact's silence indistinguishable from success. Today's fresh witness: docker build at HEAD is green, the image boots and answers /healthz 200 and the machine-prefix 404 shapes.
- **evidence:** grep docker/Dockerfile ai-code-gates.yml -> zero; git log --since=2026-08-23 -- web/ packages/ -> 36; docker build EXIT 0; /healthz 200, /n/ 200 SPA, /api//API/bare -> 404,404,404.
- **where:** `.github/workflows/ai-code-gates.yml (no docker step) + deploy-gate-a.yml (build gated shut) + Dockerfile`
- **reach:** Zero today (build green at HEAD). At the wire: a broken build discovered at dispatch hour, the worst hour.
- **visionDelta:** One CI job (or pre-dispatch step) that runs docker build — even uncached weekly — so the artifact's existence is a measured fact between arcs.
- **severity:** LOW-MODERATE (maker's word) — mitigated by today's green drive; the class (an unwitnessed core artifact) is the blind spot the founder named.

### F-43 — loop.sh's SUCCESS_CMD and statespec_shards' SPINE_TESTS_ROOT are live oracle-repointing env knobs, docketed owed, and the seal ceremony fired without them

- **territories:** instruments
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** The file that removed CANON_FILE because 'the class is the bypass' still lets an exported SUCCESS_CMD silently replace the oracle (no banner prints the oracle command) and an exported SPINE_TESTS_ROOT redirect the suite while turning off lock, sweep and HEAVY guard. The knobs were docketed STILL OWED for the §22 seal act; the ceremony moved exactly three files (not loop.sh). A same-day 4AM Council line ruled '§2 optional SKIPPED', so the remainder may be a ruled deferral rather than a lost debt — but no live docket names the knobs after 2026-08-27 and they stand open at HEAD. PROMPT_FILE rides the same class, never docketed.
- **evidence:** SUCCESS_CMD=true expands to the oracle silently; SPINE_TESTS_ROOT redirect -> REAL_SUITE False (hangs lock/sweep/HEAVY); grep SUCCESS_CMD fix_plan -> one hit (15597); 'the oracle knobs' at 15627/15651, nothing later; check_pins THREE FILES MOVED = .gitignore/run_evals.py/ai-code-gates.yml; §2 content sealed (sheets/CEREMONY_DIFFS.md).
- **where:** `loop.sh (${SUCCESS_CMD:-...}); evals/statespec_shards.py:115/127 (ROOT/REAL_SUITE); fix_plan.md:15597/15627/15651/16325`
- **reach:** Zero in CI. Local gates and any delegate loop: an exported SUCCESS_CMD=true makes every iteration print 'oracle PASSED' and auto-commit — the exact bypass-with-no-logging class the 2026-08-19 amendment named, standing in the sealed agentic build loop at the wire.
- **visionDelta:** Finish the amendment's own logic in a founder re-seal: plain assignments (or at minimum a loud override banner), plus a live docket line carrying the debt, and a record of whether the skipped §2 contained these knobs. PROMPT_FILE should ride the same ruling.
- **severity:** HIGH — a named, ruled-about bypass class open in two sealed instruments; cheap to fix, founder-gated by the seal.

### F-44 — AC-8's pinned acceptance floor has two members with zero genuine presence: the 24 per-check oracle meta-tests and the 1,440-case injection corpus

- **territories:** instruments
- **kind:** vision_gap  ·  **provenance:** TREE_DRIVEN
- **claim:** The ratified acceptance basis demands 6 GATE_CHECKS x 4 harness meta-tests and a 1,440-case prompt-injection corpus (9 surfaces x 8 families x 16 + 288 controls); the tree holds a centralized witness family in the seal suite (T7/T8/T8b/T8c) and zero injection cases; fix_plan.md has never mentioned either member. The cheapest 'falsely-reported' instance is partly closed by the runtime (a gutted module -> exit 5).
- **evidence:** grep -c '1,440|1440|injection corpus' fix_plan -> 0; test method census of test_section22_seal.py -> 13 methods, no x4 matrix; ls tests | grep oracle|meta -> nothing; gutted module -> 'NO TESTS RAN' exit 5.
- **where:** `exchange/MERGED_FLOORS_PROPOSAL.md AC-8 row; exchange/sealed-lane/DIRECTED_FLOORS.md; packages/spine/tests/test_section22_seal.py`
- **reach:** Nobody today; at the wire it is the acceptance basis itself — the corpus is the armor for the nine model surfaces and the matrix is what makes the oracle's honesty machine-checked per check rather than centrally sampled.
- **visionDelta:** Make every pinned floor's distance print the way the waived GATE_CHECKS print their debt on every run: a floors-distance line or a standing ledger docket per unmet AC member — and eventually the 24 tests and the corpus.
- **severity:** HIGH at the wire, moderate today — the campaign's loudest principle (debts print) is not applied to its own acceptance basis; the corpus is the largest unstarted artifact the floors name.

### F-45 — The record-instruments gate nothing, their regression teeth are door habits, and ruling 6's ceremony executed only its first half

- **territories:** instruments
- **kind:** vision_gap  ·  **provenance:** RECORD_DERIVED
- **claim:** check_cites, check_record and check_census run only when a hand remembers: GATES at HEAD is exactly canon-pins/spine-statespec/db-apply, zero instrument references, no CI step runs any checker, and check_cites' exit law is 'return 1 if red else 0' with no pinned baseline — a DEAD_LINE_CITE count jumping 1->50 still exits 0, so the regression teeth bind only through doors quoting counts. Ruling 6's batched ceremony executed §1 with no instrument row; the 4AM Council ruled '§2 optional SKIPPED' but no line names the instrument GATES rows after ruling 6.
- **evidence:** GATES = three rows; grep check_record|check_census|check_cites run_evals.py -> 0; check_cites -> 'RED 0 AMBER 123' EXIT 0, exit logic 'return 1 if red else 0'; self-tests 17/11/190 pass; last 'GATES row' ledger hit 14769.
- **where:** `evals/run_evals.py GATES; crucible/check_cites.py (no pinned baseline); evals/check_record.py; crucible/check_census.py (no caller); fix_plan.md:14542/14555/16325`
- **reach:** Today: the stale-cite class regrows as fast as doors forget to quote counts. At the wire: the record-honesty layer the founder called his blind spot stays optional while the code layer is mandatory.
- **visionDelta:** Land the second ceremony half (a GATES row for check_cites, a real strict mode for check_record, founder re-sealed) or record the founder's evaluation that the instruments have not yet proven themselves, with a clock — and give check_cites a pinned baseline so a moving AMBER count reds by machine.
- **severity:** MODERATE — deliberately ruled state, healthy tools; the residue of a founder ruling has no live carrier, the loss mode this house has demonstrated once.

### F-46 — check_record.py documents a --strict exit-code contract that is implemented nowhere in the file

- **territories:** instruments
- **kind:** promise_unkept  ·  **provenance:** TREE_DRIVEN
- **claim:** The instrument's stated exit-code law cannot be exercised: '--strict' appears exactly once, in the docstring; main() never reads it and silently ignores any unknown dash-flag; no finding class is designated RED; a run with findings present and --strict passed exits 0. The house already holds the higher standard in check_census.py (--strict exit 1; --stict exit 2).
- **evidence:** grep -n strict check_record.py -> one hit, line 38; check_record code-cites --strict -> findings present, EXIT 0; main() picks first non-dash arg, unknown flags vanish; contrast check_census --strict -> exit 1, --stict -> exit 2.
- **where:** `evals/check_record.py:38 (docstring) vs main() (parses only --self-test/-v)`
- **reach:** Any hand, door, or future GATES-row wiring that reads the header and trusts the exit contract — today readers only; the ruled gate-wiring ceremony would inherit the trap.
- **visionDelta:** Implement it (designate RED classes — MISSING_FILE/PAST_EOF are natural — return 1 under --strict, refuse mistyped flags as check_census does) or delete the sentence. The standard is already living three directories away.
- **severity:** MODERATE — one sentence wide, in the header of THE INSTRUMENT, exactly the class (a documented contract nobody can drive) the instrument exists to convict.

### F-47 — CI's five pip pins are an unwitnessed mirror of pyproject.toml inside a sealed file, while the identical Dockerfile mirror has a drift witness that stops short of it

- **territories:** instruments
- **kind:** indistinguishable_guard  ·  **provenance:** TREE_DRIVEN
- **claim:** If pyproject.toml's runtime pins move in an ordinary landing, CI keeps installing the old five and every green becomes a verdict about versions the tree no longer declares — silently, because no test parses the workflow, and stickily, because the workflow is §22-sealed so the fix needs a founder ceremony once drift starts.
- **evidence:** grep ai-code-gates.yml:60-62 vs pyproject.toml:10-18 -> same five pins, equal at HEAD; grep -rn 'ai-code-gates' tests/*.py -> five hits, all prose; DockerfileDeclaration docstring names the workflow's duplication, covers the Dockerfile only, _pins regex reusable.
- **where:** `.github/workflows/ai-code-gates.yml:60-62 vs packages/spine/tests/test_health_seam.py::DockerfileDeclaration`
- **reach:** Zero today (mirror true). First dependency bump: the merge gate's verdict quietly detaches from the declared runtime — in the one instrument whose silence everyone trusts most.
- **visionDelta:** One test in the existing class: parse the workflow's pip-install block with the same _pins regex and hold it set-equal to pyproject's runtime deps + httpx.
- **severity:** LOW-MODERATE — currently a true mirror; ranked because the failure is silent, lands in the merge gate, and the seal makes it self-perpetuating.

### F-48 — The ai-review CI job is a permanent echo stub whose success is unconditional — a guard-shaped surface that can never go red

- **territories:** instruments
- **kind:** indistinguishable_guard  ·  **provenance:** TREE_DRIVEN
- **claim:** The job named 'AI code review (advisory)' runs a checkout plus three echo statements and succeeds on every pull request (skipped on push); it reviews nothing, is not a required status check (branch protection requires only 'success-condition (the oracle)'), and no ledger line dockets wiring or removing it. Cost is ~8 seconds of runner time per PR, not 'six job-minutes'; the standing cost is the example it sets inside the sealed law.
- **evidence:** Job read: run block = comment + three echos; gh run view latest PR -> 'success 8s'; latest push -> 'skipped'; gh api required_status_checks -> ['success-condition (the oracle)'] only; grep ai-review fix_plan -> one hit (16551).
- **where:** `.github/workflows/ai-code-gates.yml ai-review job`
- **reach:** Nobody misled operationally (advisory, downstream, disclosed in-line); the cost is a standing instance, inside the sealed gate file, of the exact shape the founder's question names — a green surface with no possible red.
- **visionDelta:** At the next §22 ceremony: wire a real reviewer or delete the job.
- **severity:** LOW — disclosed at the site, decorative by design; listed because it lives in the sealed law and matches the founder's named shape verbatim.

### F-49 — The queue an operator works is blind to the mind's urgency

- **territories:** understand-triage
- **kind:** missing_or_thin  ·  **provenance:** TREE_DRIVEN
- **claim:** U4's urgency orders nothing IN THE TRIAGE QUEUE and appears in no queue row — though it is not globally unconsumed (on the continue path walk.py hands urgency to worker->assess_and_draft and escalation clocks read notices.urgency). What the operator triaging cannot see or sort by is precisely the understanding the eight calls produced, and CONSOLE_VISION's 'scans cards by urgency' has no column to render.
- **evidence:** Live: two intake cards both tier normal, first understood routine, second understood critical+emergency_like -> triage_order sorts the critical LAST; _ORDER_SQL = triage_rank+created_at only; QueueRow has no urgency; 0113 view joins reports and pipeline_degraded, never ai_runs. grep urgency x queue/order/rank fix_plan -> zero.
- **where:** `db/migrations/0113 card_triage_signals; triage/order.py::_ORDER_SQL; console/queue.py::QueueRow; CONSOLE_VISION.md:30-38`
- **reach:** At the wire operators triage by arrival within tier; a subtle-but-urgent card that missed the tripwire waits behind earlier routine arrivals.
- **visionDelta:** Queue rows carrying U4's urgency as a labeled model guess beneath the §5.1a floor — or a founder ruling that arrival-within-tier is the chosen law.
- **severity:** MEDIUM-HIGH — nothing broken; the loop pays for an understanding the human queue cannot see.

### F-50 — The queue and the card-scoped surfaces are disconnected, and the recorded excuse expired when Storm landed

- **territories:** route-console
- **kind:** vision_gap  ·  **provenance:** TREE_DRIVEN
- **claim:** Queue rows render kicker/base/words/meta with no card id and no link; CaseRoom, Holds, Ledger all mount only on a hand-crafted ?card= URL; the assign act requires pasting a UUID no console screen displays; and A23's justifying premise ('the queue read that would populate a list is BUILT and unwired') plus two ConsoleShell comments have been false since Storm wired the read on 2026-08-28, never struck, in a house whose discipline is striking retired wording with dates.
- **evidence:** Storm.tsx whole: card_id appears once as a React key, no href/onClick/Link; ConsoleShell 'is still unwired'/'phase 2's to wire' vs <Storm/> fetching /queue; CaseRoom/Holds/Ledger mount on askedCard(); Dispatch posts assign from free text; git log Storm.tsx -> landed 2026-08-28; npm test 257 passed.
- **where:** `web/src/console/Storm.tsx::Row; ConsoleShell.tsx (expired comments) vs <Storm/>; Dispatch.tsx:557; design/console/DESIGN.md:917 (A23)`
- **reach:** Zero pre-wire. At the wire: the seat sees N cards waiting and cannot open one; every card-scoped act begins with a UUID from devtools or a pager message.
- **visionDelta:** The queue row carries its id and the founder-drawn door ('Open the case-room'); the expired sentences struck with dates. The act-ceremony arc Storm's header already names, plus a two-line comment correction overdue by the record's own standard.
- **severity:** SERIOUS — upheld; one internal wobble in the maker's wording noted under overreach, not a defect of the finding.

### F-51 — The console never refreshes: every read fetches once on mount, so the 3am queue is a still photograph

- **territories:** route-console
- **kind:** vision_gap  ·  **provenance:** TREE_DRIVEN
- **claim:** grep setInterval/EventSource/WebSocket/poll across web/src/console -> only hold-to-sign setTimeout ceremonies; every read fetches once on mount, and Storm (read-only, no onActed) is never refetched by anything, so the queue is a still photograph until a manual browser reload. No docket in DESIGN.md, CONSOLE_VISION.md, or fix_plan (targeted greps).
- **evidence:** grep across web/src/console -> only setTimeout in hold ceremonies; Storm has no refetch trigger; targeted greps for refresh/poll/reload/goes-stale -> nothing.
- **where:** `web/src/console/* (all card and queue reads; no poll/SSE/WS)`
- **reach:** Zero pre-wire. At the wire: the operator's queue silently ages behind reality between manual reloads — a vision gap for 'the console worthy of 3am', not a broken promise.
- **visionDelta:** A refresh discipline (poll, SSE, or refetch-on-act) on the queue and card reads, ruled once, so the console tracks the queue it is meant to work.
- **severity:** MODERATE (door's own hunt, grep-driven) — a vision gap the maker's item complex never mentioned.

### F-52 — The silent governed_by arbitration: a second policy edge on a seat is passed over by an alphabetical tiebreak with zero trace

- **territories:** route-console
- **kind:** defect  ·  **provenance:** TREE_DRIVEN
- **claim:** With a second governed_by edge on the owning seat, resolve() printed identical clocks and a rule_path naming only the alphabetically-first policy — the passed-over policy leaves zero trace in the outcome; _one_hop's ORDER BY dst_node LIMIT 1 decides it, so flipping the names silently turns a 15-minute ack into 30. The campaign's own norm names such tiebreaks (the release-in-force string-sort is a recorded Q-17 residue).
- **evidence:** Worker-232: seat-vertical-transport -> policy-standard inserted; resolve() -> ack 0:15, sla 4:00, rule_path naming only policy-access-critical, no trace of the other. fix_plan's _one_hop entries cover only the quarantined-class hole (0033).
- **where:** `packages/spine/route/resolve.py::_one_hop (ORDER BY dst_node LIMIT 1); graph.edges governed_by`
- **reach:** Zero pre-wire. At the wire: a seat governed by two policies silently gets the alphabetically-first one's clocks; the passed-over policy is invisible in the sealed answer.
- **visionDelta:** A ruled tiebreak (severity-ordered, or a refusal-to-guess) with the losing policy named in the rule_path so the arbitration is legible in the sealed record.
- **severity:** MODERATE (door's own hunt, driven) — undocketed; the norm the campaign already applies to release-in-force is not applied here.

### F-53 — U5 is dark and nothing anywhere detects duplicates — a flood becomes N unlinked cards, and no merge lever exists at all

- **territories:** understand-triage
- **kind:** vision_gap  ·  **provenance:** RECORD_DERIVED
- **claim:** Not only are merge candidates never machine-surfaced — the merge ACT itself is unreachable at HEAD (commit_action has no 'merge' caller, console_api exposes no merge route, card.merged is among the 40 writer-less literals), so an operator who SEES duplicates still cannot merge them. U5 abstains structurally by founder ruling C5-5, no pgvector/episodic substrate exists, and worker.py:363 discloses 'needs §5.2's card merge, which is unbuilt'.
- **evidence:** Every probe sealed one understand.abstained (u5's structural pair); grep vector|episodic db/migrations -> unrelated filename; commit_action caller enumeration -> no merge; grep merge over console_api/web -> no lever; C5-5 and P-4 quoted verbatim at the constant.
- **where:** `pipeline.py::STEPS_WITHOUT_AN_INPUT (C5-5); db/migrations (no vector/episodic); statespec merge action (zero callers); worker.py:363`
- **reach:** At the wire, flood hours mint one card per report with no linking and no merge lever; operators must hold the duplication in memory.
- **visionDelta:** Episodic store + recall producer, u5 undarkened (one edit by design), the damper's named card-merge, and a merge lever for the human meanwhile.
- **severity:** MEDIUM — deliberately ruled and honestly darkened; the wire cost concentrates at the worst hour.

### F-54 — The Fifteenth Council's open residue, re-verified still true at HEAD: anchoring unset, no operator roles, no erasure caller

- **territories:** canon-vs-code
- **kind:** vision_gap  ·  **provenance:** RECORD_DERIVED
- **claim:** All re-driven at HEAD: (a) worker.main() passes no sign (seal reports 'anchoring: unconfigured', no checkpoint ever written); (b) spine.operators carries no role/permission/scope column and 39 routes sit behind the identical require_operator with no role gate; (c) shred_envelope has zero production callers (no lawful forgetting). The fourth leg — no clock on a bare active card — is carried under F-20.
- **evidence:** Every clause grepped/read at cited lines; grep 'Depends(require_operator)' -> 39; grep shred_envelope callers -> zero; fix_plan Fifteenth Council items verbatim ('no proof today... anchoring: unconfigured'; 'there are no roles'; 'no erasure').
- **where:** `worker.py::main (no sign); db/migrations/0092 spine.operators (no role column); store/envelope.py::shred_envelope (zero callers)`
- **reach:** Zero today. At the wire: no independently verifiable proof, one compromised seat = the campus, and no lawful forgetting.
- **visionDelta:** The founder's ordered last mile: signed pushed checkpoints, typed roles on the gravest acts, a shred ceremony.
- **severity:** GRAVE at the wire, fully known — carried as re-verified-at-HEAD, not as discovery.

### F-55 — The corpus's fifth family stands uncured at HEAD — an eval axis no consistent mind can pass whole

- **territories:** understand-triage
- **kind:** defect  ·  **provenance:** RECORD_DERIVED
- **claim:** The two Cedar Library reports are not literally indistinguishable (a lighting column OUT vs a light FLICKERING), but the record's ground is stronger: 'both answers are lawful under his words', so the corpus grades a two-sided safety_adjacent flag incoherently per named surface. The collision stands at HEAD; F2's verdict is REFUSE-narrow HIGH, 'F2 GOES TO THE FOUNDER', and no later record touches ub2.safety.raise.03.
- **evidence:** All three case JSONs re-read (expects still true/false/false); F2 table re-read verbatim; microdoor 'F2's lighting collision stands'; grep ub2.safety.raise.03 across records -> only the tooth door.
- **where:** `corpus/t2_urgency_boundaries.json::ub2.safety.raise.03 vs t2_danger_clarify.json::ds2.question.routine.01; evals/records/door-the-tooth-and-the-fifth-family-2026-08-30.md F2`
- **reach:** Every tranche fire grades safety_adjacent — the flag that overrides a member's routine opt-out — against a per-surface incoherent expectation.
- **visionDelta:** The founder's per-surface re-authoring plus the standing per-surface true-vs-false consistency check the door prescribed.
- **severity:** MEDIUM-HIGH in the instruments lane — the campaign's own open REFUSE on its measuring stick, re-verified standing at HEAD.

### F-56 — U8's recipient-group wall admits person-reaching shapes the house PII law already decides

- **territories:** understand-triage
- **kind:** defect  ·  **provenance:** TREE_DRIVEN
- **claim:** The digit-and-hyphen clause needs a hyphen, so bare '5550142' and 'tel:5550142' validate and seal verbatim into ai_runs while pii.addresses_a_person flags both; legitimate groups 'students-2026'/'floor-3-residents' are refused (the false-positive direction); the u8 echo seam applies the house shape law to affected_entities only. No consumer routes on the field today.
- **evidence:** probe_c: ['5550142'] VALIDATES / addresses_a_person True; ['tel:5550142'] VALIDATES / True; 'students-2026' REFUSED; corpus_harness 'accepted by the contract, SILENT under rule 6'; fix_plan:2401 'Deliberately NOT reused: the digit-and-hyphen clause'.
- **where:** `understand/contracts.py::_groups_are_not_people; pipeline.py u8 seam (affected_entities only); runs.py::_PROSE_FIELDS; pii.py::addresses_a_person`
- **reach:** No consumer routes on the field — unerasable-record hygiene today, recipient-surface adjacent tomorrow.
- **visionDelta:** Run pii.addresses_a_person over suggested_recipient_groups at the F-3 seam exactly as over affected_entities.
- **severity:** MEDIUM-LOW — the cure is already written one field over.

### F-57 — Two safety instruments treat founder-ratified Registry seeds as still-owed: Q-6 asks for D-048's ratified 10 min, and the handoff retry cadence is deferred despite row 15's 2min-by-3

- **territories:** canon-vs-code
- **kind:** unrederivable_number  ·  **provenance:** TREE_DRIVEN
- **claim:** The overflow queue-age row entered §7d five days before D-048 ratified all 26 seeds wholesale, so rows 14-15 are inside the ratified set beyond doubt. Q-6's ask ('what is missing is your number') and its three recommendations never cite the ratified 10; damper.py still says 'the SEED is still his — parked as Q-6'; M5a's banner defers the retry cadence with no row-15 cite; no 2min/3-attempts cadence exists in non-test code; five sibling modules cite their §7d rows correctly.
- **evidence:** git show GROUNDWORK rows 14-15 verbatim; git log -S 'Intake overflow queue-age alarm' -> 4756c0c 2026-07-23 (before D-048 2026-07-28); Q-6 full text read; damper.py:49/63 read; grep '2 min|3 attempts' non-test -> OWED-cadence comments only.
- **where:** `GROUNDWORK.md:791 (rows 14-15); DECISIONS.md:2294 (D-048); fix_plan.md:13990 (Q-6), :15990 (M5a); packages/spine/intake/damper.py:49-65`
- **reach:** Zero today. At the wire: the pre-card quiet-veto floor and the §5.8 retry ladder idle on rulings already given, while the record tells the founder the delay is his.
- **visionDelta:** Wire the 10-min alarm to overflow_age_seconds + the page lane; wire 2min-by-3 with the floor-4 clock; put Q-6's lane-split to the founder AS an amendment of a standing ratified value.
- **severity:** MEDIUM-HIGH — the cheapest high-yield correction: two record fixes and two small wiring arcs.

### F-58 — The Registry §5.1 promises does not exist; two invented numbers decide human-vs-machine on every card

- **territories:** understand-triage
- **kind:** unrederivable_number  ·  **provenance:** RECORD_DERIVED
- **claim:** Both constants (min_confidence=0.4, min_candidate_gap=0.15) carry INVENTED labels; the disclosure sentence is real ('a placeholder wearing a seed's clothes until the Registry exists'); no Registry mechanism exists anywhere; PROMPTS_RATIFICATION F-9 marks the pair OPEN; the contrast numbers (first_progress 6.0, latency 20000) carry founder-ratified provenance with real probe records.
- **evidence:** BUDGETS block read; _needs_an_operator/_ambiguous read (the 0.4 gate decided the queue-probe route live); grep Registry non-test -> comments only; no registry table; dag-probe p50/p90/max match the header's quoted numbers.
- **where:** `pipeline.py::BUDGETS min_confidence=0.4 / min_candidate_gap=0.15 (INVENTED); _needs_an_operator / _ambiguous; ARCHITECTURE §5.1`
- **reach:** Every card's operator-vs-machine fork rides two unmeasured numbers; fail direction is toward operators.
- **visionDelta:** The Registry, or one founder sitting seating both numbers on measured distributions — the ceremony that seated 6.0s and 20s.
- **severity:** MEDIUM-LOW — disclosed, fail-safe, and the eval set the canon's sentence waits on has existed for weeks.

### F-59 — The campaign's cost record went dark on its token half: '## Cost (running)' froze 2026-08-01 while paid runs followed, and no record file ever carried an agent token count

- **territories:** record-ledger
- **kind:** unrederivable_number  ·  **provenance:** TREE_DRIVEN
- **claim:** The section's newest token figure dates to 2026-08-01 (git log -L confirms the newest commit touching it) — nothing has entered it in a month of heaviest activity while the header still says 'running'; zero evals/records files match any token-spend idiom, so later spend survives only as dollar facts in tail banners. The token side always lived outside the record (agent digests), never in a record file.
- **evidence:** Section read (ends at '## Queue'); grep token idioms over records -> 0 files; tail banners printed; git log -L 12757,12797 -> newest 2026-08-01; zero post-2026-08-19 fix_plan deletions.
- **where:** `fix_plan.md:12757-12797 (Cost section); evals/records/ (all files); tail banners :15491/:15741/:16654`
- **reach:** The founder and any at-the-wire cost reckoning; the agent-token side is unrecoverable in-record for the whole post-08-01 period (trail ends at sealed sheets/ digests).
- **visionDelta:** Either roll a dated cost floor forward in the tail (a sum a reader can perform) or amend the section header to name its own end date — a 'running' section that stopped running is the exact comment-outliving-its-fact class the campaign convicts elsewhere.
- **severity:** MODERATE — no dishonesty; a self-accounting promise quietly unkept.

### F-60 — check_census.py's headline self-description is stale at HEAD by its own two published rules (190/126 vs published 187/123), and F61's regex cannot see the bare-prose form

- **territories:** instruments
- **kind:** unrederivable_number  ·  **provenance:** TREE_DRIVEN
- **claim:** Re-running the file's own two stated rules yields 190 assertions and 126 say-call sites, not the published 187 and 123 — the sentence that boasts of catching its own prior staleness is stale again at HEAD, in the flagship instrument, beside its own thesis that a countable claim is either derived or remembered. F61, written to ban unattributed self-test totals, requires a slash after three digits and cannot match '187 assertions execute'.
- **evidence:** check_census --self-test | grep -c '^  pass  ' -> 190 (published 187); AST count of say() calls -> 126 (published 123); F61 regex requires a slash; --self-test 'ALL PASS'; the file landed 2026-09-01 (PR #77) whose own maker record already measured 190.
- **where:** `crucible/check_census.py:3717-3721 (self_test docstring); :4836 (F61 regex)`
- **reach:** Readers of the instrument — doors and the founder. Fourteen cure rounds deep, the residual defect class is exactly the one the tool hunts, living in the tool's own header.
- **visionDelta:** Stop publishing the number as prose: assert it inside self_test, attribute it to a sha as F61's exemption allows, or delete it. Widening F61 to slash-less totals is one line.
- **severity:** MODERATE — mechanically trivial, reputationally pointed: the flagship instrument carries a remembered number beside the sentence that forbids remembered numbers.

### F-61 — The runbook's §IV-A step-3 posture number does not re-derive: '53 tables' vs 51 FORCE-RLS of 65

- **territories:** wire-deploy
- **kind:** unrederivable_number  ·  **provenance:** TREE_DRIVEN
- **claim:** Applying all 123 migrations to a clean PG18 yields 65 spine tables, of which exactly 51 are RLS-enabled and all 51 are FORCE — so the '53 tables' the §IV-A checker verifies against is wrong by 2 down. The 14 non-RLS tables enumerate as coherent global/reference tables. The README flags step 3's OTHER stale number (100 rows) but not this one in the same sentence.
- **evidence:** migrate.sh -> 123/123 green; psql count relkind='r' -> 65; relrowsecurity -> 51; FORCE -> 51; 14 non-RLS tables enumerated; README:107 flags 100-rows, leaves 53 untreated; grep '53 tables'/'relforcerowsecurity' fix_plan -> none.
- **where:** `infra/README.md (§IV-A step 3: '53 tables') vs schema at HEAD`
- **reach:** Zero today. At the wire: the §IV-A step-3 checker sees 51 != 53 and must improvise a verdict during the highest-ceremony hour.
- **visionDelta:** A query-derived check (every tenant-scoped table FORCE, the 14-table global allowlist named in one place) run by the migration step itself, so the number is measured on the day it matters.
- **severity:** LOW-MODERATE — one stale digit, but it lives inside the exact checklist whose whole design principle ('measured, never trusted') it violates.

### F-62 — assign/store.py's measured pair '61 of 88 closed literals unmapped' no longer re-derives: it is 61 of 89

- **territories:** back-half
- **kind:** unrederivable_number  ·  **provenance:** TREE_DRIVEN
- **claim:** Driving the header's own measurement at HEAD yields 89 closed literals, 61 unmapped, 28 mapped; the denominator moved when claim.reratified entered the closed table via 0123 — landed the same day as the commit that wrote the 61-of-88 header — and the pair that promises to move with the vocabulary did not move.
- **evidence:** python3: len(CLOSED_LITERALS)=89; reachable from REFINEMENT ∩ CLOSED = 28; unmapped 61; git log -S '61 of the model's 88' -> 339ed29 2026-08-29; 0123 landed after it the same day; claim.reratified is its vocabulary act.
- **where:** `assign/store.py header ('61 of the model's 88'); statespec model.py CLOSED_LITERALS/REFINEMENT; db/migrations/0123`
- **reach:** A reader re-deriving the pair gets a mismatch and spends an investigation learning nothing was wrong — the stale-number tax on a record built to re-derive.
- **visionDelta:** Restate the pair at HEAD (61 of 89) or replace the literals with the derivation the module already knows how to run.
- **severity:** LOW — the disclosing-header species the campaign's own stale-numbers discipline says a re-assertion fixes.

### F-63 — The report door opens three fresh DB connections per submission with no pooling anywhere

- **territories:** front-door
- **kind:** missing_or_thin  ·  **provenance:** TREE_DRIVEN
- **claim:** No psycopg_pool/ConnectionPool import exists anywhere under packages/spine/. Web submit opens 3 connections (peak 3 simultaneous, the route's _conn held across _safety_line_elevated's two); SMS opens 3 (peak 2); safety-posture opens 2. The 40-thread x 3 vs max_connections=100 sizing is arithmetic on defaults, not driven against a deployed pair.
- **evidence:** Monkeypatched psycopg.connect counters around TestClient: web submit opened 3 peak 3; sms 3 peak 2; safety-posture 2; healthz 0; grep psycopg_pool|ConnectionPool packages/spine/ -> NONE; failure directions fail honest-and-loud (safety-posture 200 elevate True; POST 500). notice_page comment 'the only endpoint mass-concurrent by construction'.
- **where:** `packages/spine/api/app.py::create_report + _conn + _safety_line_elevated; sms_inbound`
- **reach:** Zero pre-wire. At the wire: the SEC-5 flood arrives as connection pressure ahead of the damper; refusals become member 500s and webhook retries before a row is damped. Magnitude unquantified against a real deployment — deliberately.
- **visionDelta:** One measured connection posture: a small pool or the notice page's single-connection discipline, plus one witness counting connections per request so a regression reds.
- **severity:** MODERATE — every driven failure direction fails honest-and-loud or safe, and the cure is cheap and precedented in the same file.

### F-64 — No inbound-message idempotency at the SMS door: one message delivered twice mints two reports on two cards

- **territories:** front-door
- **kind:** missing_or_thin  ·  **provenance:** TREE_DRIVEN
- **claim:** SmsInboundIn carries no provider message id (from_number, body only), sealed provenance carries none, so one message delivered twice — Twilio's standard retry after a lost/timed-out response — mints two reports on two distinct cards; the third identical queues because BURST identical_tolerance=2 was designed for a second human witness, making a transport retry indistinguishable from corroboration by construction. Same class applies to web double-submits below tolerance.
- **evidence:** Identical From+Body POSTed twice -> 'admitted admitted', reports=2, distinct cards=2; grep messagesid|message_sid|idempoten over fix_plan/api/intake/test_sms -> every hit is another subsystem's; infra/README wire-gate covers signature validation only; trail ends at sealed sheets/DEPLOY_RUNBOOK.md.
- **where:** `packages/spine/api/app.py::sms_inbound (SmsInboundIn fields from_number, body only); intake BURST identical_tolerance=2`
- **reach:** Zero pre-wire. At the wire: a retried webhook delivery mints duplicate reports/cards indistinguishable from a second witness's corroboration.
- **visionDelta:** Carry the provider's message id into provenance and dedupe on it at the door.
- **severity:** Door's own hunt, driven — a real gap the maker missed; magnitude uncountable pre-wire.

### F-65 — No contract pins the phone-endpoint format across three exact-match consults; a future roster sync can silently re-open the Q-37 hole

- **territories:** front-door
- **kind:** missing_or_thin  ·  **provenance:** TREE_DRIVEN
- **claim:** Production's only member_contacts writer today is the consent handler plus two harness probe rows; all three consults are string-equality (the webhook's EXISTS match, _sms_consent's supersede, send.py's mint-time consult). No normalizer, CHECK, docket, or test pins a format; SmsInboundIn is min_length=5 with no pattern. Q-37's cure works today only because both writers are the same webhook seeing the same string.
- **evidence:** grep INSERT INTO spine.member_contacts -> app.py + two harness rows + tests only; grep E.164|normaliz notify/ + app.py -> only a comment; 0069 endpoint text NOT NULL, CHECKs on channel/state only; grep E.164 fix_plan -> 0.
- **where:** `db/migrations/0069 (endpoint text NOT NULL, no format CHECK); app.py::sms_inbound member-match / _sms_consent; notify/send.py suppression consult`
- **reach:** Zero pre-wire, latent: the first SIS sync writer decides the format blind and the failure mode is the silent kind — suppression consults return empty and an opted-out person is texted.
- **visionDelta:** Rule the format once (E.164, one-sentence docket), pin it with a CHECK or a normalizing seam at both doors, and one witness that a webhook-recorded STOP suppresses a send minted from a roster-written row.
- **severity:** MODERATE-LOW today, latent — the harm class is the one the founder's pivot named.

### F-66 — 0113's card_deadline floor clause and its witness outlived the mechanism

- **territories:** understand-triage
- **kind:** indistinguishable_guard  ·  **provenance:** TREE_DRIVEN
- **claim:** 'card_deadline' has exactly 4 non-test sites, and MODEL_DECLINABLE_CAUSES={low_confidence} bars a model from claiming it, so 0113's pipeline_degraded matcher on that cause matches nothing the machine can produce since D-137; test_triage's green comes from _to_triage() writing the cause by fixture under a comment false since D-137.
- **evidence:** All four sites read; the re-await verified without wait_until; 0113:50 clause + comment read; test_triage:311 fixture read; probe_b confirmed a hang-outage pass sealed card_landed + per-step causes, never a card_deadline abstention; fix_plan:15446 'card_deadline remains only as the landing event's name'.
- **where:** `db/migrations/0113:50 (pipeline_degraded cause clause); test_triage.py:311-317 (fixture witness); pipeline.py::_wait_alive/_await_round/_land_the_card`
- **reach:** None functional — the floor holds via first_progress/hard_timeout siblings; the cost is a green witness indistinguishable from silence and a shipped clause reading as live law.
- **visionDelta:** Annotate the clause as historical (successor view or comment-bearing witness) and re-point the test at machine-producible causes.
- **severity:** LOW — record hygiene and witness honesty.

### F-67 — The escalation ack-arm hand-copies the terminal set the repo elsewhere derives

- **territories:** back-half
- **kind:** defect  ·  **provenance:** TREE_DRIVEN
- **claim:** The ack sweep spells the four terminal bases as string literals while its sibling module derives the same set from statespec TERMINALS with the rationale 'adding a terminal to §5.9 tightens this guard the same day' — a second copy of the state machine, agreeing today, drifting silently the day the terminal set changes; the widened waiting set carries a disclosure and this list carries none.
- **evidence:** Both files read; python3 over the model -> TERMINALS agree at HEAD; grep for the literal list and any spelling adjudication over fix_plan/records -> zero; an overdue assigned row swept -> ack_tasks 1 (the arm works; defect is pure drift-risk).
- **where:** `escalation.py::sweep_stale ack arm (literal NOT IN list); contrast assign/store.py::_TERMINAL_BASES = derived from TERMINALS`
- **reach:** None today; at the wire plus one vocabulary change, a terminal-state card keeps being nagged for an acknowledgment nobody can lawfully give.
- **visionDelta:** One import: parameterize the sweep's SQL from TERMINALS as the sibling module already does.
- **severity:** LOW — upheld exactly as stated.

### F-68 — The open-queue posture sentence understates what the ungated queue serves — false as a literal fact in the gating instrument

- **territories:** route-console
- **kind:** defect  ·  **provenance:** TREE_DRIVEN
- **claim:** The sentence defending the open queue ('The queue serves only card_id... never an actor_ref') is false as a literal fact: the ungated endpoint serves 20 row columns including content_text, the member's own free-form words, which the platform's own W4-P2a law calls re-identifying; the sentence is true only of identity REFS, and it stands in the exact file future gating decisions cite. Behavior is lawful under the declared phase-gated posture; the record's shield claim is narrower than the bytes.
- **evidence:** sed session.py -> the paragraph verbatim; queue _SQL printed (content_text among 20 columns); app.py console_queue has no Depends; 0015 W4-P2a quote verified ('content re-identifies'); GROUNDWORK 'Phase 2 SSO' verified.
- **where:** `packages/spine/api/session.py (posture paragraph); console/queue.py::_SQL (content_text); app.py::console_queue (no auth)`
- **reach:** Zero pre-wire (fictional data). At the wire the posture flips at Phase 2 SSO; the standing cost is a wrong sentence in the adjudicating instrument.
- **visionDelta:** The sentence made true as stated ('serves the shield's projection including report content; no person refs').
- **severity:** MINOR-TO-MODERATE — the true-as-intent/false-as-literal distinction, in the file future gating cites.

### F-69 — The rota-gap exception's sealed path omits the chain the walk examined — real, but the claimed property cost is wrong

- **territories:** route-console
- **kind:** missing_or_thin  ·  **provenance:** TREE_DRIVEN
- **claim:** On the rota-gap branch the sealed partial_path carries only the route_to hop while the walk examined the full three-seat backup chain, so the record says 'no seat in its chain answers the window' without naming the chain. The cure is cheaper than the maker priced: p22's discriminator is any(e=='route_to'), and the omitted hops are backup_to edges, so appending them changes p22 not at all; p12's walk-shape clauses are also satisfied. No property needs re-anchoring.
- **evidence:** Worker-232: rota-gap resolve -> partial_path == ((asset,'route_to',seat),) while graph.edges backup chain = [vertical-transport, mech-utilities, facilities-oncall]; _answering_in_window appends backups only inside the success branch; test_p22 discriminator read; _assert_the_path_IS_THE_WALK two clauses satisfied.
- **where:** `route/resolve.py::_answering_in_window; RoutingException.partial_path; test_route_properties.py::test_p22 / p12`
- **reach:** Zero pre-wire. At the wire: whoever repairs a rota gap re-derives the chain by hand from the graph release.
- **visionDelta:** The examined backup hops (ideally with each seat's declared windows) sealed on the failure branch too — moving one path.append above the window test, with zero property re-anchoring.
- **severity:** MINOR — the correction lowers the cure's cost, not the finding's truth.

### F-70 — Canon §5.1's model-mix sentence contradicts the same file's router section and the ratified routing rows the tree obeys

- **territories:** canon-vs-code
- **kind:** promise_unkept  ·  **provenance:** RECORD_DERIVED
- **claim:** The §5.1 model-mix cell (Haiku/Sonnet/Opus) contradicts §the router section (anthropic/moonshot/fireworks), the wildcard FOUNDER_RATIFIED 0105 row (every step -> fireworks kimi-k3), and D-004; the §5.6 AS BUILT annotations exist but nothing calls them 'locks 1-2' and none sits at §5.1's model-mix cell. The tree obeys the rows; the ratified spec misstates the mind's identity.
- **evidence:** 0105 INSERT read; PROVIDERS enumerated (three); ARCHITECTURE 267-269 vs 2000; D-004 read; paid-run rows seal kimi-k3; fix_plan:13598 Q-9 open/not-blocking; DECISIONS carries no superseding provider ruling.
- **where:** `ARCHITECTURE.md:267-269 vs :2000; db/migrations/0105 (wildcard row); DECISIONS.md:210 (D-004)`
- **reach:** Zero behavioral — the tree obeys the rows. The cost is the ratified spec misstating the mind's identity.
- **visionDelta:** One AS BUILT annotation at §5.1's model-mix cell pointing at 0105 and Q-9, by the founder's hand as Q-9 already queues.
- **severity:** LOW-MEDIUM — no machine consequence; a spec-authority wound only.

### F-71 — send.py's front-door NOT-DONE list names two things the tree has since built

- **territories:** notify-outbound
- **kind:** defect  ·  **provenance:** TREE_DRIVEN
- **claim:** send.py:75 still lists 'the email fallback cascade (D3)' and 'consent webhooks (D4)' as NOT DONE, while app.py registers both webhook routes and send.py:1284 carries the built D3 cascade cancel. The third listed item (late carrier contradiction) is genuinely still open. So the front door of the most safety-critical module misinforms the reader on two of its three named residues.
- **evidence:** grep at HEAD: send.py:75 NOT DONE line verbatim; app.py:544 SMS inbound + :641 email events registered; send.py:1284 'THE CASCADE FINALLY CANCELS ITS FALLBACK (D3 docket d)'; no adjudication of the header line in the record.
- **where:** `packages/spine/notify/send.py header (:75) vs api/app.py:544/:641 + send.py:1284`
- **reach:** Nobody at runtime; the next hand reading the wire module's contract — the audience the comment-as-specification discipline exists for.
- **visionDelta:** One line rewritten to the true residue. In a codebase whose comments are load-bearing law, keep the gravest module's self-description as current as its code.
- **severity:** LOW — no behavior at stake; listed because this repo has made stale prose a first-class defect class and this sits at the wire's front door.

### F-72 — The mortality windows around the member's words: canon's client-side queue is unbuilt and undocketed, and the composing window has no protection at all

- **territories:** member-surface
- **kind:** missing_or_thin  ·  **provenance:** TREE_DRIVEN
- **claim:** ARCHITECTURE:222 promises 'the web surface queues client-side with visible queued state'; HEAD has no client-side queue — the canon-drafted banner landed on the transient sending state and the failed banner honestly refuses ('this page cannot retry for you durably'); grep beforeunload|localStorage|sessionStorage web/src -> 0; grep client-side queue fix_plan -> 0 — the canon design has no docket and the composing window no decision; text held only in React state, so any reload/tab loss during composition silently destroys it.
- **evidence:** Canon lines printed; all greps run; ReportPage read in full (banner gating confirmed); loss mechanism verified by code (controlled component, zero persistence, no unload guard).
- **where:** `web/src/ReportPage.tsx (states idle/sending/failed/done); ARCHITECTURE.md:222-228`
- **reach:** Zero pre-wire. At the wire: every member whose phone dies or hand slips mid-composition — the longest-lived state on the surface.
- **visionDelta:** A one-line beforeunload guard while text is unsent; a deliberate ruled choice on draft persistence argued against the shared-device threat; canon's queue built or canon amended to the honest refusal the surface already speaks.
- **severity:** MEDIUM-HIGH — no lie told, a canon promise silently unbuilt with no docket, and the cheapest protection absent from the named silent-loss window.

### F-73 — The member's non-happy paths — queued, failed, deflection, seal-once — have zero witnesses; regressions ship green

- **territories:** member-surface
- **kind:** missing_or_thin  ·  **provenance:** TREE_DRIVEN
- **claim:** No test renders ReportPage's queued banner, failed banner, Deflection, or the seal logic — grep 'ReportPage|Deflection' over *.test.tsx -> empty; a11y.test.tsx's two member mocks both return admitted/emergency_redirect:false; the full suite (257/10) passes with these branches unexercised, so any regression ships green. The behavior at HEAD is correct (verified by code entailment plus the maker's browser drives) but unwitnessed; the server side is independently hardened (deflection_rendered FOR UPDATE, one seal per card, 409).
- **evidence:** All greps run; both mock literals read; vitest 257/257; ReportPage/Deflection logic read line by line; server seal handler read; fix_plan:10800 dockets name 'the JS test harness' predating the harness that now covers this pattern for the console.
- **where:** `web/src/ReportPage.tsx; web/src/a11y.test.tsx (only member test; both mocks admitted); the 9 console test files`
- **reach:** Zero pre-wire. At the wire: a refactor can drop the deflection, double-seal, or false-seal a queued report with every gate green — the quiet-disappearance class the floor test was built to stop for leg (i).
- **visionDelta:** A witness per banner state, a seal-count assertion, a no-seal-when-queued assertion, in the jsdom+mock pattern the same file already uses for the console.
- **severity:** MEDIUM-HIGH — the asymmetry between sabotage-hardened console ceremonies and the unwitnessed emergency screen is real and driven.

### F-74 — Both web guard files carry expired testimony about the gate — the exact comment-outliving-its-fact class this campaign convicts, in the files that teach it

- **territories:** member-surface
- **kind:** defect  ·  **provenance:** TREE_DRIVEN
- **claim:** CI has run the web suite as a required leg since 2026-08-29 (success-condition needs [gates, web-tests]) and web/package.json has had a test script since 2026-08-03, yet a11y.test.tsx:33 still testifies NOT GATED ('three python commands' — GATES now holds 9 rows, none web) and the floor test's header still claims no test script; a11y.test.tsx was even edited 2026-08-30 by a commit named 'the guard layer stops trusting its own prose' without touching this paragraph.
- **evidence:** Both headers read verbatim; three commit dates verified; workflow web-tests job read; GATES = 9 named rows, none web; package.json test script printed; suite 257/10 green; nobody recorded the falsification (grep 'NOT GATED' fix_plan -> 0).
- **where:** `web/src/a11y.test.tsx:33; packages/spine/tests/test_member_surface_floor.py:5; .github/workflows/ai-code-gates.yml web-tests job; evals/run_evals.py GATES`
- **reach:** Readers of the two guard files — the next hand deciding whether web needs wiring, and any door trusting a guard's self-testimony.
- **visionDelta:** Derive the claim (a test asserting the workflow's web job) or date the paragraph as history with the split truth (CI-gated 2026-08-29; local-oracle GATES row still owed to the Q11 ceremony).
- **severity:** LOW-MEDIUM but instrument-shaped — the file that convicts the class carries the class, edited one day after the fact went stale by a commit named for exactly this discipline.

### F-75 — The member surface has no design law, one language, an unresolvable phrase, and no shared-device protections — workmanlike where the vision demands extraordinary

- **territories:** member-surface
- **kind:** vision_gap  ·  **provenance:** TREE_DRIVEN
- **claim:** design/console/DESIGN.md is the only design law (tokens.css is a self-described minimal seed, DS integration docketed and untouched); the surface incl. the deflection is English-only (F-002 names the guidance-language fork OPEN, so the deflection-guidance leg arguably sits inside a ruled fork; the form's labels/banners remain ruled nowhere); 'use the manual path' renders with its only definition in a tenant-runbook reference and no runbook file exists; grep quick exit/panic/shared device -> zero. Counterweights re-driven: every text-role token pair computes >=7.0:1 AA; the multilingual care exists at the tripwire.
- **evidence:** All finds/greps/reads run; contrast computed from tokens.css hex with WCAG formula (min 7.0, same AA verdict as the maker's 6.97); F-002 and :1376 printed; the member's words stay on screen indefinitely (value={text} never cleared after receipt — driven in code).
- **where:** `web/src/tokens.css; design/console/DESIGN.md (only DESIGN.md); web/index.html lang='en'; ReportPage 'manual path'; ARCHITECTURE.md:80 (F-002)/:1376`
- **reach:** Zero pre-wire. At the wire: every member, disproportionately the LEP reporter canon names and anyone filing about a person who can see their screen.
- **visionDelta:** A member-surface design law under the founder's hand; a ruled position on intake-surface language (naming F-002's boundary); the manual-path phrase replaced with words a stranger can act on; a deliberate ruling on quick-exit/after-receipt privacy.
- **severity:** MEDIUM — nothing false or broken, measured distance to the vision, three of four legs uncollectible for want of a docket.

### F-76 — An infra fmt witness the README predicts green is RED; validate and init predictions hold

- **territories:** wire-deploy
- **kind:** defect  ·  **provenance:** TREE_DRIVEN
- **claim:** The README predicts its never-run fmt witness green; driven, tofu fmt -check exits 3 with canonical-formatting diffs in three files (alignment whitespace). tofu validate is green; tofu init resolves aws ~>6.0. A driven false prediction in the exact place the tree stakes its honesty on named-not-faked witnesses.
- **evidence:** OpenTofu v1.12.6 on the scratch copy: fmt -check -diff -> EXIT 3, diffs in cloudwatch.tf/fargate.tf/iam.tf (alignment only); validate -> Success EXIT 0; init -> registry resolved.
- **where:** `infra/README.md (Expected behavior lines) vs infra/cloudwatch.tf, fargate.tf, iam.tf`
- **reach:** Zero today; at the wire, a landing hand that wires fmt-check into any gate sees red on files it did not touch.
- **visionDelta:** Run tofu fmt once (whitespace-only diff, three files) and paste all three witness outputs into the record.
- **severity:** LOW — cosmetic in substance; counts because the prediction was checkable and wrong, on the tree whose entire posture is predictions-you-can-check.

### F-77 — The runway's founder-facing docket points at 'the repo root' where no file exists (seven files, not six)

- **territories:** wire-deploy
- **kind:** defect  ·  **provenance:** TREE_DRIVEN
- **claim:** Files in the deploy tree docket their OPEN items to GATE_A_REVIEW_SHEET.md; the file is ABSENT at the repo root and exists at sheets/GATE_A_REVIEW_SHEET.md (existence only; content sealed). SEVEN tracked files reference the sheet (README, s3_object_lock.tf, cloudwatch.tf, iam.tf, migrate.sh, apprunner.tf, deploy-gate-a.yml); only README says 'at the repo root'.
- **evidence:** test -f GATE_A_REVIEW_SHEET.md -> ABSENT at root; ls sheets/... -> exists (not opened); grep -rln GATE_A_REVIEW_SHEET.md infra/ .github/ (excl sheets) -> 7 files including apprunner.tf.
- **where:** `infra/README.md:9-10 + bare-name references in six other infra/CI files`
- **reach:** Zero today; at the review sitting, anyone following the tree's own instructions to the OPEN-items table lands on a missing path.
- **visionDelta:** One-line pointer fix in seven files ('sheets/GATE_A_REVIEW_SHEET.md'), and a conscious decision whether the runway's OPEN docket should live where non-founder hands can read it.
- **severity:** LOW — mechanical; matters because the OPEN-items ledger is the runway's memory of what is deliberately undecided; count corrected up to 7.

### F-78 — occurred_at accepts a naive datetime end to end and stores it as UTC verbatim

- **territories:** front-door
- **kind:** defect  ·  **provenance:** TREE_DRIVEN
- **claim:** POST with '2026-01-01T12:00:00' -> stored 2026-01-01T12:00:00+00:00 (server tz Etc/UTC); aware input converts correctly; reachable only by API callers today since the web form never offers the field and SMS never sets it — small, but now driven.
- **evidence:** Driven: naive input stored as UTC verbatim; aware input converts; the web form never offers occurred_at, SMS never sets it.
- **where:** `packages/spine/api/app.py::create_report (occurred_at parsing); the timestamptz column`
- **reach:** Zero pre-wire, and reachable only by API callers today. At the wire: a naive occurred_at from an integrator is silently treated as UTC.
- **visionDelta:** Reject naive datetimes at the boundary, or normalize with an explicit tenant timezone once one is seated (F-36).
- **severity:** Door's own hunt, driven (was the maker's underived) — smallest of the set; a boundary-hygiene note.

---

## Refuted in Phase 1

_Sub-claims a door drove false; each parent item survives with the correction folded in._

- **[route-console] Sub-claim of F-21 (item 1): 'the gated whole-chain /export (no UI button; grep found no /export fetch)'**  
  Half false by drive: Ledger.tsx:304 renders an 'Export sealed proof' anchor (.sealbtn, href /api/console/cards/{id}/export, download) shown to any witnessed seat, and export_card seals full event payload VALUES, so the route answers ARE one operator click away in JSON. The parent item survives because no surface RENDERS the values, but the 'black box to the seat' severity must shrink to 'reachable but uninterpreted'.

- **[route-console] Sub-claim of F-69 (item 5): 'the one-hop path is load-bearing for property p22' / cure requires 're-anchoring one property'**  
  Driven false: p22's discriminator is any(e=='route_to'), and the omitted hops are backup_to edges, so appending them leaves the discriminator unchanged in every world; p12's walk-shape clauses are satisfied by the examined chain appended in walk order. The one-hop path is what p22 tolerates, not what it requires; no property re-anchor is part of the cure's cost.

- **[instruments] Sub-claim of F-48 (item 8): the ai-review stub costs 'six wasted job-minutes per PR'**  
  Driven: gh run view shows the ai-review job ran EIGHT SECONDS on the latest PR run and is SKIPPED entirely on push events. The number was invented; the item's structural claim (an unconditional-success guard-shaped surface) survives without it and is upheld separately.

- **[instruments] Sub-claim of F-43/F-45 (items 2 and 6): after the ceremony fired, 'no later docket' touches the remainder**  
  Driven: fix_plan.md:16325-16326 (the 4AM Council, 2026-08-29) — 'RULED: the ceremony §1 waiver retirement + 1B web-tests CI job PROCEED; §2 optional SKIPPED' — is a ledger line adjudicating the ceremony's scope. It does not name the knobs or the instrument GATES rows (that half of both items stands), but the narrative that the remainder vanished un-ruled between banners is overturned; a scoping ruling exists, and §2's content is sealed (sheets/CEREMONY_DIFFS.md).

---

## Missed-by-Maker Digest

Each door ran its own adversarial hunt for what the maker missed. A hunt's find became an admissible F-item only where the DOOR itself drove it; grep-/census-driven finds are marked. Hunts that closed clean or found excellence are recorded but promote nothing. Non-driven material is folded into underived.

- **front-door:** Two driven finds promoted: no SMS inbound idempotency (F-64; identical From+Body twice -> 2 reports/2 cards) and occurred_at naive-datetime-as-UTC (F-78, was the maker's underived). Two closed clean, not promoted: the console reads are unauthenticated but DECLARED (Q-13 non-goal, reporter shield one layer down); unbounded queue growth is disclosed in worker.py's own header (Q-6).

- **understand-triage:** One driven find, merged not standalone: override() (route/apply.py) validates owner_ref for visible characters only — no campus-list, no pii refusal — and owner_ref IS the routing outcome, re-checked by nothing; folded into F-19 with route-console. Same 'human edge < machine edge' class as F-33 (ratify).

- **route-console:** Three driven finds. spine.routing_records has no writer (folded into F-21 as the natural home of its cure). The silent governed_by arbitration — alphabetical dst_node wins, 15-min ack silently becomes 30 — promoted to F-52. The console never refreshes (every read fetches once on mount) promoted to F-51. Also noted disclosed-not-silent: GET /api/console/stale has zero web consumers but fix_plan ~16609 already dockets it.

- **notify-outbound:** No additional defect; the hunt instead CONFIRMED the spine in two places — mint-time suppression IS sealed per person (so F-22's consent gap is drive-time ONLY, not mint-time), and paging arm 3 sources only from restore_reach_tasks (so the outcome_ambiguous high-need person is invisible to the pager too, sharpening F-05). Item 6's 'exactly one silent env reader' is exhaustively true.

- **back-half:** One real driven miss: the floor-4 sweep is blind on ACTIVE — two 10-day-old ACTIVE cards produced zero escalation tasks — and acknowledged_at has no reader (no work-deadline column); folded into F-20 with route-console and canon-vs-code. A secondary edge (paging arm 3 swallowed by the window seam) folded into F-36. Hunts that found excellence: the two-debts resolve law, the restore_reach_resolved_together CHECK, the presumed-vs-confirmed resolve docstring.

- **data-spine:** Three hunts found NO additional gap, corroborating the maker's 'one grave gap, rest excellent' read: spine_app cannot flip session_replication_role, the 14 non-RLS tables ARE exactly the GLOBALS set (census complete), and there are zero SECURITY DEFINER functions to escalate through. One adjacent facet (a garbage-hash forged event is accepted — no INSERT-time chain verification) reduces to F-14's closed-vocabulary point, so no separate finding.

- **canon-vs-code:** One driven (census/grep) find, merged: the appeal canon promises on every disposition cannot be FILED — appeal.* writer-less, spine.appeals zero non-test refs, the disposition lever live — so the machine can reject a reporter, the rejection is ratified appealable, and the appeal that cannot be removed also cannot be opened; folded into F-11 with back-half and member-surface.

- **instruments:** Two finds, both refuted-as-stated but structurally instructive (see refutedInPhase1): the ai-review 'six job-minutes' is 8 seconds, and the ceremony's remainder WAS scope-ruled by the 4AM Council (knobs still un-named). A record-modification sweep of all 121 records found six lawfully modified since landing, which reshaped F-15's cure (a sanctioned-change lane, not a byte-identical guard). SPINE_SHARD_LOCK noted as a third, smaller env-knob class (fails loud).

- **record-ledger:** Three driven finds, all merged: a THIRD minted-quote instance (a present-tense door sentence rewritten to past tense inside attributed-verbatim form) folded into F-17; a SECOND quotes() false-negative species (punctuation moved inside the quote marks) folded into F-18; and the stamped-ledger bytes surviving as unreachable blob fbb894ac folded into F-16. Driven clean: MANIFEST.sha256 root hashes all match committed blobs (healthy contrast to the TSA ghost).

- **member-surface:** One driven find, merged: the emergency floor has no tappable affordance (grep tel: web/src -> ZERO; every number plain text, the only interactive element a JS router Link) — folded into F-03. Secondary driven notes: silent truncation at the 20,000-char cap (client maxLength == server cap, no counter/message), the document title persisting in shared-device history, and an admitted-null-card_id banner that would show nothing (unreachable today).

- **wire-deploy:** No new defect the maker missed; the hunt found the infra coherent on the axes checked (App Runner healthcheck port/path, ECR immutability + scan, RDS deletion-protection/encryption/private/14-day backups, defensive fetch-swap and ECS re-register). The strongest independent contribution was the F-37 re-drive, which corrected BOTH the record's refusal matrix AND the maker's own -refresh-only claim; the arch collision (F-34) remains the single undisclosed break.

---

## Slice Health

_One paragraph per territory, from the investigators' own driven measures._

### front-door

The strongest slice of engineering audited in this repo family, and most of its excellence is driven: 106 intake-adjacent Python tests and 257 web tests green at HEAD; the damper's admission design (one lock per decision, law-order via array_position, poison isolated per row) survived every probe including the full flood arc; the fail-toward-open interstitial actually fails toward open; the LEP floor's two disclosed error directions are both true as disclosed; the surfaces' honesty architecture (mortality banners, anti-oracle consent replies, queued-vs-admitted) is genuinely rare; and the disclosure culture (the Unicode-table fork documented across four legs with driven counts) is the best seen, with one stale disclosure running in the SAFE direction (router.tsx's 'no render harness' while a 10-file harness now passes). A front door of extraordinary honesty and door-hardened mechanics, undermined by one grave unexamined seam between two of its own ratified laws (F-01) and by recall gaps on the deterministic emergency floor inside the lexicon's own declared territory (F-04).

### understand-triage

By a wide margin the most rigorously adjudicated code audited: 414 tests green under the door's own worker, the statespec explorer re-run (7,144 states / 29,452 edges, zero invariant or commutation violations), the generated transition table proven byte-identical. The typed-contract injection firewall (extra=forbid, frozen models, prose withholding, the closed abstention vocabulary with exactly one model-declinable cause), the F-3/F-8 echo verification refusing phantom entities and person-shapes at the last seam, the prompt-hash domain separation with its own collision pinned, the ratified prompt texts held byte-equal by a live guard, and the corpus tooth whose anchors red when the founder's sentences move — genuinely excellent. The FRONT of understanding (parse, seal, budget, breaker, refuse) is near the vision. What stands between HEAD and extraordinary is the BACK: the mind's outputs going nowhere (F-02 emergency_like, F-12 the drafted question, F-49 urgency, F-53 U5), the human's inputs held to a lower law than the machine's (F-33), and a newest-ruling race (F-32) that deletes the verdict the ruling exists to record.

### route-console

The strongest-built part of the platform at the mechanism level, and driven: 28 route + 18 posture + 74 console/holds + 257 web tests green; the phantom/rota probes behaved exactly as the code's own disclosures predict. Genuinely excellent and verified: the reader-role shield (spine_console_reader reaching exactly three views, held by a per-column privilege witness), the statespec-derived CAS so no second state machine exists, the sealed rule-path with both entity buckets on success AND failure, the elevated-card existence-scoping refusal, the two-cause exception reasons pinned by property p22, REPEATABLE READ making queue+backlog one snapshot, the posture read held to the send fence's SQL by a drift witness. What stands between this and extraordinary is not correctness but CIRCULATION: routing computes true answers and seals true clocks that no eye and no sweep read back (F-21, F-20), the queue cannot open a card (F-50), the one unvalidated placement door is the designed path for the most dangerous cards (F-19); and three of the record's own sentences have drifted below its standard.

### notify-outbound

The strongest engineering in the repo, driven before said: 168 territory tests across 14 suites green. The §5.7 fence is a real lock — compare-and-proceed re-derived inside the UPDATE's own WHERE clause, a connection contract asserted, a lease actually read; the honesty ceiling is schema-held (0070 refuses every exit from outcome_ambiguous; confirmed_read refused on sms/email three ways); the signed-words law is byte-tight from approval to console to wire; the campus's voice is seven founder-ratified sentences seated in a versioned release, refused at the signature when unlawful; the freeze is attributable by trigger law; consent is layered. The deltas concentrate in one place: the gap between mint-time law and drive-time law — consent not re-read across holds (F-22), ambiguity with no path back to a human (F-05), a claim with no reaper (F-06), a cap with no named lever (F-23). The front half is close to the vision already.

### back-half

What exists is genuinely excellent and driven: the assignment sub-machine is complete and honest end to end (27/27; CAS on both legs, validate-at-assign, worker-restraint columns provably invisible to every deployable role); the escalation engine's three arms fire for real and stale_blocks_terminals is a real DB wall; restore-reach is the deepest module (two ruled openers, a resolve CAS whose three columns are schema-forced to move together); the notice lifecycle (17/17) refused even a direct-SQL in-flight notice without approval; and the holds read derives its clauses from the statespec. But the overall state is a body with superb reflexes and no gait: past routing, not one action carries a card toward DONE (F-09), verification is ratified vocabulary with zero code (F-10), the resolve/protect axes are frozen decoration (F-29), and the reporter hears exactly one sentence in their lifetime (F-11). Built to roughly its first third; what stands between is mostly performers for laws that already exist, one founder ruling, and the reporter-facing send classes.

### data-spine

In most of its body genuinely excellent and adversarially hardened: the sealed-store teeth (ENABLE ALWAYS triggers surviving session_replication_role=replica), the per-tenant FORCE-RLS-on-every-table law, the anchor-pinning of spine.current_tenant() across four doors each defeating the last, and above all the send-freeze row — a five-door fortress where a bare-SQL flip is refused by name, the row cannot be deleted/truncated/re-keyed, and every episode names its human — are first-rate law-as-schema, and apply_harness is unusually honest about its own ceiling ('no guard on the product schema can fence a hostile superuser'). The one grave gap is precisely where that honesty stops: the runtime role spine_app holds the same blanket INSERT/UPDATE over the RLS-EXEMPT global tables that it safely holds over RLS-bound tenant tables, so 'capability broad, isolation by RLS' is vacuous for the 14 tables carrying ratified platform-safety policy and the closed vocabulary — and the access-matrix instrument certifies that over-grant as correct (F-14). The freeze row got the treatment; its safety-critical siblings did not, undisclosed in the record.

### canon-vs-code

The canon-to-code fidelity, in the places it claims to be finished, is the best the door had ever driven. The closed event taxonomy is EXACTLY three-way true (89 = 89, set-identical to ARCHITECTURE §5.7); the H-5 statespec regenerates byte-for-byte (7144/29452/44); the store's teeth bite with canon in their mouth (an UPDATE as spine_app refused 'INSERT-only... ARCHITECTURE §5.7'); the §5.6a honesty ceiling is a schema CHECK; the BS-26 tripwire trips on 'fuego, María atrapada'. Ratified numbers are cited by row where used; invented numbers are labelled INVENTED at the site; deviations are mostly ANNOTATED. The state is 'complete in law and empty at both ends of the wire': the schemas, literals, guards and state model are extraordinary and true; the back half is staged vocabulary awaiting the founder's ordered last mile (F-10, F-54); and the genuinely new findings are few and specific — the unrecorded export read (F-31), the missing storm damper (F-24), two instruments that forgot D-048's wholesale ratification (F-57), a coherence table nothing writes (F-28), and the appeal that cannot be filed (F-11).

### instruments

On the door's own drives, the strongest-audited surface seen in any repository: the five-file §22 seal catches a moved block by name (driven red in a scratch mirror), the drift and Card guards fire on a single tampered byte, check_pins reds on missing files, and the oracle's witnesses (20 seal/integrity + 15 gate-shard with a decoy docker + 27 landing-control incl. delete-the-guard mutants) all ran green (62 tests, three serial runs). The three record-checkers carry RED-FIRST self-tests that pass, refuse mistyped flags (--stict -> exit 2), refuse FIFOs and dead paths, and print direction-of-error. The gutted-module hole is closed by the runtime (exit 5). The residual weaknesses are almost entirely in the seams the code cannot see itself: prose self-testimony that goes stale (F-60), a documented flag never built (F-46), debts that print nowhere (F-44, F-43), and — the one grave gap — the record layer itself, which every instrument reports into and nothing machine-guards (F-15). The tools are honest; what is mortal is that their honesty about themselves still lives in sentences, and the ledger those sentences cite is protected only by habit.

### record-ledger

By a wide margin the most self-honest ledger driven, and most headline numbers re-derive to the digit: the statespec table regenerates byte-identically; the 47-split's four-bucket headline re-derives EXACTLY from the two sealed JSONs using only the record's own signature sentence; CASES_ON_DISK=179 matches disk; check_cites reproduces 'RED 0 · AMBER 123' live; check_pins verifies every pin and all 5 §22 blocks. The append-only law holds mechanically since its declaration (zero deletions in any fix_plan.md commit after 2026-08-19); 112/125 record files are single-commit, and the one edited door record is a dated strike-correction that preserves the wrong number and its indictment. The record even audits itself (audit-the-ledger independently catches an un-re-derivable banner number and a fossilized checkbox docket). The form and instruments are genuinely extraordinary; the standard slips at the trailing edge — quotation discipline in the newest banners (F-17), the token half of cost accounting (F-59), and a ceremony artifact that names a hash instead of committing the bytes (F-16), against the ledger's own newest law.

### member-surface

Honest to a degree almost nothing shipped ever is, and driven rather than taken on faith: all eleven tokens.css contrast pairs pass AA (min 7.0:1); all three routes reflow clean at 320px in a real browser; the real failure path renders the honest 'Not received' banner and moves focus; the 404 carries the 911 line twice (the disclosed fail-toward-duplication direction); the deflection renders, seals exactly once against the right report_id, and refuses to seal a queued submission; the trust boundary refuses client-claimed tier/channel/provenance (422-driven); client and server caps agree at 20,000; the SMS replies carry the safety line and honor the elevation signal. The instruments are self-critical to a fault. What stands between this and extraordinary is concentrated in one pattern: the care runs out exactly at the seam between the machine and the person — the 911 floor is real only after the bundle arrives (F-03), the first post-filing sentence promises an owner and an askable reference nothing built can honor (F-13), the elevation signal has every consumer except the surface it was built for (F-08), the newest terminal closes cases without the word back to the reporter (F-11), and the crisis branches are the only unwitnessed code on the surface (F-73).

### wire-deploy

At the artifact level the strongest thing audited in a long time, and driven not read: at HEAD with zero code changes the ONE image builds clean from a 7.42MB context, boots as non-root, serves /healthz and hashed assets, holds the machine-prefix 404 guard against all three bypass shapes, and fails TOWARD OPEN with no database; both worker argvs refuse loudly when unconfigured; migrate.sh (never run before) applied all 123 migrations to a clean PG18 on its first real run with sha reconciliation green and both refusal gates firing; the heartbeat advanced last_beat_at and exited SIGTERM-clean; FORCE-RLS stands on all 51 tenant tables; the gate refuses every full-plan shape. The self-disclosure culture (BUILD GUESS marks, UNVERIFIED-BY-WIRE tags, an SNS topic that says out loud it has no subscriber) is exemplary. The deltas cluster where the founder pointed: in the instruments' testimony about themselves (F-37, F-38, F-76, F-77, F-61) plus one grave undisclosed mechanical fact nobody noticed — the single-arch image against an ARM64-pinned task (F-34). What stands between HEAD and extraordinary is not construction; it is re-witnessing the runway's own claims with the tools it names, ruling the one undecided transport seam (F-35), and making the three silent failure shapes as loud as everything else already is.

---

## Underived

Merged and deduplicated across all eleven territories' underived lists (from the inv files and the doors). The unverified is part of the record; nothing below is a finding, only the boundary of what was driven.

- **no live model / paid runs:** No door made a live model call; every drive used the suites' fakes/replay by design. So the model side of the deterministic-floor overlap (whether U1's emergency_like actually catches the F-04 lexicon misses) and live-wire fireworks/anthropic behavior are unverified; the-62/tranche/47-split paid-run records were read, never re-fired (canary62.py, run62.sh, run_tranche.py, probe_dag.py founder-held per D-104/D-116).

- **no live HTTP / browser end-to-end:** Console acts (assign/ack/reassign/dispatch/holds), the ?card= a11y flow, the two webhook routes' POST behavior, and endpoint gating (require_operator on /export, /stale, manual route) were driven at the library/TestClient layer or by code reading, not over live HTTP sessions or a real browser; the member surface's real-browser drives (reload-loses-text, the three crisis renders, one-seal network observation, 320px reflow, browser axe, throttled load time) rest on the maker's runs plus code entailment; screen-reader/assistive behavior (a named human duty) performed by no one.

- **full gate / CI / big suites not re-executed:** No door ran the full landing gate, CI, the sharded statespec suite, or db/apply_harness.py; witnesses are gh run list (ai-code-gates success at 82c10592) plus each door's scoped re-drives. Per-territory suite tallies (414 understand; 168 notify; 106 intake; the 62 instrument tests; AC-10/12/15 property suites; test_full_loop_rehearsal/test_living_loop/test_walk_join end-to-end) are the makers' testimony where a door re-ran only a subset; the three big loop witnesses' END points (never a card terminal) are grep-level, not executed.

- **no real AWS / tofu apply:** No real tofu apply (plain/-destroy/-target) ran — no credentials, apply-shaped commands blocked; the F-37 -target finding proves only that the gate does not evaluate under -target and reaches credential resolution (STS 403 on dummy creds), not that a resource would be created; the import and child-module matrix rows are undriven; RDS PostgreSQL 18 availability in us-east-2, App Runner x86-only, and ubuntu-latest amd64 are training knowledge / undriveable pre-wire; the App Runner fetch-swap and ECS re-register were read, not executed.

- **single-interpreter / environment caveats:** Drives ran on Python 3.14 (one door 3.14.3); unittest exit-5-on-zero-tests and the assertRaises 3.12-vs-3.13 split were not driven on CI's pinned 3.12; the Unicode 15/16 sweep counts in tripwire/damper headers were not re-run; the 40-thread x 3 connection sizing (F-63) is arithmetic on defaults; DST-boundary behavior of cascade quiet-hours was read only.

- **sealed doors (never opened, listed by trail-end):** Every 'sealed to me' trail ends recorded, not entered: sheets/DEPLOY_RUNBOOK.md, sheets/GATE_A_REVIEW_SHEET.md, sheets/DISPATCH_LANE.md, sheets/PAGE_LANE.md, sheets/THE_ROAD_SITTINGS.md, sheets/CEREMONY_DIFFS.md, sheets/BOOK_DELTAS_FOR_RATIFICATION.md; crucible/ANSWERS*, crucible/DOSSIER; any .env; and (by the synthesis's own charter) the scratchpad's sealed-phase2/. Vault-side citations (1_Truth/... decision files, the §18 Registry seating of seal value 631793ab, CONTINUITY_CHARTER) are another tree's addresses, unresolved. Material known to live behind these: the sealed-vs-typed ack-clock fork, the dispatch-lane ordering, whether Gate-A's hands-list seats tenant timezone, the ceremony §2 content, the full WIRE_GATE checklist.

- **record proving-a-negative caveats:** fix_plan.md (17,664 lines) was grepped extensively, never read whole, per its own law — every cited quote carries a line number, but a disclosure phrased in unsearched words could exist (one near-miss: the 'seed's clothes' quote greps only as a wrapped two-line phrase; 'AS-BUILT' hyphenated greps to zero and nearly convicted a true claim). 'No open goal item owns X' claims are consistent with everything read but not proven exhaustive.

- **spine_app forge — inference vs drive:** F-14: forged INSERTs were individually driven for event_literals, events, releases, notice_templates, ai_model_prices, schema_migrations; taxonomy_vocab/leaves, ontology_types, verification_map/params, send_classes, ai_model_routing were inferred from the identical forbid_release_mutation trigger + zero runtime writers, not each driven. That the deployment connects as spine_app rests on 0116's stated intent, not a live connection string; not every send_policy read-site was checked for an independent app-layer clamp; whether a downstream verifier recomputes the event hash chain (tamper-evidence vs prevention) is asserted from design.

- **record-ledger species not fully classified:** The dangling-blob fbb894ac provenance/reflog entry (how it entered the object store) was not walked; the 65 remaining NO_SOURCE quote spans beyond the 9 self-sourced and 2 hunt-resolved were not species-classified; the 96 UNCORROBORATED code-cites and check_census's printed 2613/8359/65% figures were not audited case-by-case; boot.sh BOOK_0 regeneration (writes tracked files) untested; whether the web suite's 226->257 growth entered under governed test-growth review not audited.
