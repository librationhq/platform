*Saved by the orchestrator from investigator 4831's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# INVESTIGATOR 4831: the tree's own confessions (marked ceilings, deferral words, fictional-only capabilities, unseated words, unmeasured values)

## Basis

**Who ran.** Claude Opus 5.5 (`claude-opus-5-5`), report-only. The harness does not show me my effort level. My definition pins extra-high and the founder asked for high, so which one this run used is not established.

**Clock.** `date` read Thu Oct 1 15:56:29 IST 2026 at the start and Thu Oct 1 16:20:55 IST 2026 at the last reading before this hand-back.

**Where I read.** Nothing tracked was written anywhere. My scratch is `<S>/4831/`.
- I read through C's repository with `git show` and `git grep` at `origin/main` = `f05c1bc6`. C is at `26fadf2d`, branch `claude/checkpoint-continuation-20260923`; both verified with `rev-parse`.
- I read C's `exchange/` records from C's working tree.

**Read whole:**
- COMMON.md and this scope brief;
- THE_HANDOFF §8, lines 1932–2112;
- the THIRD STOP section, `HANDOFF-2026-10-01-usage-limit-stop.md:131-204`;
- `PROVISIONAL_SETTINGS.md`;
- `exchange/SEATED_SENTENCES_2026-09-24.md` on main;
- `web/src/console/lexicon.ts`;
- `web/src/{SafetyLine,EmergencyHelp,router,main,ReportPage}.tsx`;
- `api/app.py` lines 54–93 and 225–1524;
- the audit table T-4781, whole;
- `PROGRAM-PHASE-1.md` §B, lines 233–735;
- MB-1's `receipt_door.py`, lines 1–330 on its branch;
- every `ponytail:` window: product ±10 lines, tests ±5;
- the 312 strong-term deferral lines;
- the ponytail, fiction and sentence additions in every branch's own diff.

**Read in part:**
- ACTIVATION_SHEET: its heads, its tail and greps;
- the capability ledger: its header and greps;
- `ride_back.py`, `handoff.py`, `worker.py`, `send.py`, `pii.py`, `pipeline.py`, `router.py` and `templates.py`, by region;
- `console_api.py` and `session.py`, through an AST pass that pulled out the refusal sentences;
- the ten console screens, through a lexical extractor plus the regions around what it found;
- migrations 0001, 0076, 0083, 0085, 0100, 0102, 0103, 0104, 0106, 0115, 0118, 0120, 0125 and 0127, by region;
- rulings 69, 100–118 and 147–149.

**Facts of the briefs I checked against the bytes:**
- The tips match.
- All ten branches exist.
- `RULINGS_2026-09-30.md` runs from `## 122` to `**Ruling 197`, and main's copy ends at `## 160`.
- PR-191 is the last presumed ruling and PS-15 the last provisional setting.

**Where the bytes contradict the brief:**
1. **The three-dot command.** The scope's `git diff origin/main...origin/claude/<name>` measures from merge base `aec4670b` for ra1, em1, ov1, mb1, em2, dl1 and the template-DB branch (gs1's base is `aec4670b` too, but I diffed it from EM-2's tip `3d383b9d`, below). For four of them (ra1, em1, ov1, mb1) that range includes the ride-back stack that already landed on main as `e1273607`. The product paths of `d3c31be4` and `5beccf8f` (main's last ride-back commit) diff to nothing. So I read each unit's **own** range instead:
   - ra1, em1, ov1, mb1: `d3c31be4..tip`;
   - em2: `aec4670b..3d383b9d`;
   - gs1: `3d383b9d..69b312ff`;
   - sms1: `e1273607..f1322b98`;
   - dl1: `aec4670b..093314c0`;
   - th1: `e1273607..8db17903`;
   - template-DB: `aec4670b..fd31329c`.
2. **DL-1 is inside SMS-1.** DL-1's six commits are cherry-picked into SMS-1's range (THIRD STOP §A says so), so there are nine distinct diffs, not ten.
3. **A confession that miscounts.** `tests/test_capability_ledger.py:136` says "four deliberate ceilings" and then enumerates seven, (a) through (g).
4. **A stale line number.** PS-1 cites `worker.py:341-343` at `aec4670b`. On main, `BEAT_SECONDS` is at :344. This is drift, not a contradiction.

## The table

**What the ids mean.**
- **PT-**: a ceiling on main, part (a).
- **PB-**: a ceiling on a branch, part (a).
- **DF-**: a deferral, part (b).
- **FC-**: a capability true only on the fictional campus, part (c).
- **UV-**: an unmeasured or provisional value, part (e).
- The W-list (part d) is its own section below.

**Counts.**
- **(a) on main.** `git grep -n -i "ponytail:" origin/main -- packages db web verifier tools evals` gives **101 lines**:
  - 53 in product code (packages outside tests, db, web);
  - 32 in tests;
  - 5 in tools, 5 in the verifier, 4 in the evals checkers;
  - 2 in `evals/records`, which quote earlier ceilings and are not themselves ceilings (noise, no row).
  - Of the 53 product lines, 2 are struck through (`~~ponytail:`), 1 points to another ceiling, 1 is a description and 1 is a caution.
- **(a) on the branches.** The own ranges add **23 lines**. Four of them are the DL-1 lines counted again in SMS-1, and one (th1 `verifier:585`) is main's :478 moved. That leaves **18 new ceilings**.
- **(b).** The scope's pattern over `packages db web/src`, minus tests, matches **757 lines** (the command is in `<S>/4831/defer_main.txt`'s producer, recorded in my transcript).
  - I read whole the 312 lines carrying a strong term.
  - Of the other 445, I read the 30 with an uppercase `SEED` not "awaiting ratification", the 46 `Q-N` lines that carry an open-ness word, and the 21 `stub` lines.
  - The remaining 348 were not read line by line; by the filter they are "seeded" or citations of ruled questions.
  - **Rows kept: 33.**
- **(c).** The fiction grep matches **388 lines**. **Rows kept: 20.**
- **(e).** **Rows kept: 14.**

**The decider column.** It applies COMMON's test (F1–F5, H or F?). Wherever the code claims ruling 100 for a word, I still mark it F3 under COMMON's test, and I say so.

| id | where (file:line, or ruling / PR / plan row) | what stands today (≤30 words, from the bytes) | the complete version for the person (≤30 words) | who took the smaller road | owned today by | decider + why | settling it is |
|---|---|---|---|---|---|---|---|
| PT-1 | main `db/migrations/0083…:131-133`; `console/posture.py:132-135` | "no index … Add (tenant_id, at) the day an episode READ matters"; posture.py is that read; still no index | the prescribed index once the rail reads it | the build's note | NO OWNER | H, a performance knob | cheap |
| PT-2 | main `api/app.py:543-547` | reporter's read keyed by report id; "routed, done, closed … this read's to carry when their unit lands; until then … the flat 404" | every seated §3 disposition, through an opaque receipt | the build (ruling 117 narrow) | MB-1 (branch; two refusals, cure pending, THIRD STOP C.5) | H to build; F3 for unseated words | cheap |
| PT-3 | main `console_api.py:340-345`; `api/session.py:230-236` | third copy of `_conn`; "The day a third module needs it, lift both" — that day came (session.py) | one shared connection helper | the build | NO OWNER | H, maintainability | cheap |
| PT-4 | main `console_api.py:3516-3520` | an already-closed work order answers the CAS's own words "was not in ('linked', 'status_synced') …" to the operator | a state read with its own operator sentence | the build | NO OWNER | F3, an operator reads it | cheap |
| PT-5 | main `console/ledger.py:96-101` | "the whole tenant chain, in memory, per ledger read"; upgrade is a Merkle consistency proof | the ledger starts from the last verified checkpoint | the build | NO OWNER (TH-1 stamps the head; no consistency proof planned) | H | cheap |
| PT-6 | main `console/notice_read.py:442-443` | N+1 reads on drafts | batched reads | the build | NO OWNER | H | cheap |
| PT-7 | main `intake/damper.py:52-55` | `drain_overflow` uncapped; a standing worker "must impose its own rate" | the worker's window binds every drain | the build | `intake/worker.py:85-99` says the window is the rate (not driven by me) | H | cheap |
| PT-8 | main `intake/damper.py:768-774` | per tenant×channel advisory lock ~7 ms per submission, "~7s at 1000-way", hashtext collisions | a partitioned counter before a campus nears it | the build | NO OWNER | H | cheap |
| PT-9 | main `notify/compose.py:599-603`; `worker.py:802-804`; `confession.py:511-515` (3 hits) | `OFF_SPAN` is used, not the model's active/reopened set, because 83 fixture tests approve on `triaged` cards | the model's full set, once the fixtures route their cards | the build (door 4471 W1) | NO OWNER | H | cheap |
| PT-10 | main `notify/confession.py:703-708`, `:1043-1050`, `:1098-1102` (3 hits) | one coarse lock for all confessions; a waiter has no time bound; a bad-mode caller waits behind one act | per-(tenant, correction) locks if volume matters | the build | NO OWNER | H | cheap |
| PT-11 | main `notify/correction.py:317-319` | one reach read per confession, per reopened card, per beat | a per-notice reach column | the build | NO OWNER | H | cheap |
| PT-12 | main `notify/draft.py:182-196` (struck; residual below it) | "FOUR transactions … a crash after this move leaves an honest `guiding` card owing a notice nobody drafted. NO automated recovery exists" | one transaction, or a recovery beside walk.py's | the build | NO OWNER | H; people are never told while it is stranded | cheap |
| PT-13 | main `notify/lifecycle.py:577-581` | `dead_letter` shared by recall and failure; "a claim whose dispatcher died is never released" | a `superseded` state and a reaper | the build | IF-2 (claim reaper; G-A10-a RED) | H | cheap |
| PT-14 | main `notify/send.py:1311-1318` | one HMAC secret; "a rotation voids every link already sent … the member has no working stop until the next email" | a dedicated link key, kept as current plus previous | the build | NO OWNER (PR-184 D-1 covers only MB-1's receipt key) | H | cheap |
| PT-15 | main `pii.py:91-96`, `:97-102`, `:110-119` (3 hits) | fail-safe over-refusal of `+`-digit runs; look-behind witnessed only at pattern level; two fiction spellings over-refused | decode the field before the scan; a pattern-only leg | the build (PII-1) | NO OWNER | H | cheap |
| PT-16 | main `proof/verify.py:243-244`; `verifier/verify_libration_export.py:172-173` | nesting capped at 100; "widen … only with the format" | the format names its cap | the build | NO OWNER | H | cheap |
| PT-17 | main `proof/verify.py:425-426`; `verifier/…:478-480` | "past the pin only the last event is compared" | look up the pinned seq's row | the build | NO OWNER | H; a stranger's verdict is less precise | cheap |
| PT-18 | main `proof/verify.py:450-452`; `verifier/…:505-507` | a leaf row naming no event "is passed over unnamed" | a `malformed:` line | the build | NO OWNER | H | cheap |
| PT-19 | main `verifier/…:432-434` | the escaping is Python's repr; ports differ | the escaping specified in EXPORT_FORMAT.md | the build | NO OWNER | H | cheap |
| PT-20 | main `verifier/…:632-633` | "3.x only, as measured; widen once 4.x is measured" | a stranger on OpenSSL 4 can verify | the build | NO OWNER | H; a stranger is refused | cheap |
| PT-21 | main `ride_back.py:364-366` | a campus with no clock or window is held as quiet, so the ask ends NOT_SENT; "Q-31 makes the clock an activation constraint" | activation enforced, so it never happens | the build | NO OWNER (see FC-16) | H | cheap |
| PT-22 | main `ride_back.py:494-497`; `worker.py:1357-1363`; `worker.py:1530-1534` (3 hits) | reads taken before the engine's lock, "sound" only while one worker runs per campus | re-read under the card lock if a second worker ever runs | the build | NO OWNER | H; a two-worker deploy is unsafe | cheap |
| PT-23 | main `ride_back.py:682-684`, `:773-775` | every ask every beat, no LIMIT; a correlated read per active card | a per-beat LIMIT and indexes | the build | NO OWNER | H | cheap |
| PT-24 | main `triage/handoff.py:851-855` | `_discover` does not re-read the predicate under the lock; "Revisit when a merge performer lands" | re-read under the lock | the build | RX-1 (plan first) | H | cheap |
| PT-25 | main `triage/handoff.py:856-857`, `:926-927` | tenant scan by overlay; unbounded unpaged read | an index and a LIMIT | the build | NO OWNER | H | cheap |
| PT-26 | main `triage/handoff.py:1512-1513` | the version-1 settings constant is used, not a read of the row; "_start refuses one that differs" | moves with ruling 189's version-2 row, or the handoff halts | the build | ruling 189's 0127 amendment (PS-12; in the stack's queue); not established that the plan names this constant | H | costly to reverse if missed |
| PT-27 | main `understand/prompts.py:678-681` | ~14 short reads per card | a per-card cache | the build | NO OWNER | H | cheap |
| PT-28 | main `worker.py:367-368` | a stop waits up to 1 s | an Event | the build | NO OWNER | H | cheap |
| PT-29 | main `worker.py:916-918` | a return the fold quarantines is marked folded and never sealed | read `staging_quarantine` the day one does | the build | NO OWNER | H | cheap |
| PT-30 | main `worker.py:1164-1170` | a card that raises before the lease INSERT "would hold all ten slots every beat and starve every younger card" | per-card backoff or `attempted_at` (a migration) | the build | NO OWNER | H; younger cards never get work orders | cheap |
| PT-31 | main `worker.py:1180-1181` | one port for every campus | a per-tenant port with the live adapter | the build | NO OWNER (Phase 2, no unit) | H | cheap |
| PT-32 | main `worker.py:1261-1264`, `:1310-1313` | anchoring stops at the first refusal; one openssl per candidate | skip-and-continue; a bound on the walk | the build | NO OWNER | H | cheap |
| PT-33 | main `worker.py:1398-1401` | "the corner canon does not draw — a harm correction naming people on a card that never dispatched … ask him if such a card ever appears" | a ruled path for the confession | the build | NO OWNER | F?; a person-facing apology path | cheap |
| PT-34 | main `worker.py:1501-1505` | every attempt exports and verifies the WHOLE tenant | a per-tenant head checkpoint | the build | TH-1 (branch built; doors owed) | H | cheap |
| PT-35 | main `worker.py:1749-1751` | "a half-open socket (no RST, no FIN) hangs the organ instead — TCP keepalives in the DSN if a partition ever does that"; the repo has no keepalive anywhere (grep: 0) | the beat cannot hang silently | the build | NO OWNER | H | cheap |
| PT-36 | main `worker.py:1774-1781` | dispatch is "gated on the SMS seam alone … an email-only campus would strand them" | email dispatches when SMS is absent | the build | NO OWNER | H; see the ones that matter | cheap |
| PT-37 | main `workorder/store.py:765-767` (`:744` points here) | "THEIR close … states nothing" about who closed it | say who, once a tracker reports it | the build | NO OWNER (Phase 2) | H | cheap |
| PT-38 | main `web/src/console/Ledger.tsx:359-362` | the draft mark wears `.exportnote` | goes when he locks | the build | ruling 147's weekly lock | F3 | cheap |
| PT-39 | main `tools/door.py:486-489` | model family matched by substring; "an unknown family reads as None, which fails OPEN" | an unknown family refuses | the build | NO OWNER | H, a checker change (ruling 64) | cheap |
| PT-40 | main `tools/archmap.py:53-54`, `:103-104`; `tools/session.py:3337`, `:3361` | regex in place of a SQL lexer; working tree in place of `ls-files`; no remote parse; one `rev-list` per branch | as named | the build | NO OWNER | H | cheap |
| PT-41 | main `evals/check_landing.py:251`, `:299`, `:810`; `evals/check_record.py:75` | one digest-claim shape; membership in place of syntax; one `git diff` per path; stdlib only | as named | the build | NO OWNER | H, checker (ruling 64) | cheap |
| PT-42 | main tests (32 hits): `test_journey_1/2/3:379/354/230` (one method hides later legs); `test_journey_2:706` (text scan of web/src); `test_journey_4:289`, `:409` (stall driven by halves, "once AC-10's kill harness exists"); `test_journey_5:284`; `test_living_loop:314`, `:948`, `:976`, `:1010`; `test_notice_page:720`; `test_cascade_cancel:738`; `test_rls_probe:49`, `:90`; `test_governed_handoff_races:305`, `:349`, `:365`; `test_human_act_actor:149`, `:350`, `:587`; `test_console_route_guard:231`, `:319`, `:332`; `test_console_lexicon:1100`; `test_capability_ledger:136` (lists 7 while saying four), `:256`, `:261`, `:285`; `test_archmap:143`; `test_full_loop_rehearsal:722`; `test_your_number_never_reaches_the_mind:51` | each names a witness's own ceiling and its upgrade | witnesses that prove what their names claim | the witness makers | journey 4's stall: DL-4 (AC-10 harness); rule 13's lexical marker: NO OWNER; the rest NO OWNER | H, checker or instrument (rulings 64, 123 for bound files) | cheap |
| PB-1 | ra1 `notify/living_audience.py:107` | every standing notice, every beat | a per-beat bound with a reported backlog (plan D-8) | RA-1's maker | RA-1 (door owed) | H | cheap |
| PB-2 | em1 `triage/release.py:117` | the SMS-only predicate is spelled twice ("if one changes, change the other") | one predicate | EM-1's maker | EM-1 | H | cheap |
| PB-3 | em1 `web/src/console/Holds.tsx:422` | the draft mark wears the Ledger's face | goes when he locks | EM-1 | ruling 147 | F3 | cheap |
| PB-4 | ov1 `0129…:55-58` | three index rebuilds inside the transaction block the queue (reads too, per door 4806 A5) | CONCURRENTLY, in a separate file, before live traffic | OV-1 | OV-1 (W1 cure pending) | H; intake stalls during a real migration | cheap |
| PB-5 | ov1 `intake/damper.py:146` | "schema skew (42703, 42P01) is ProgrammingError too and still files as poison" | re-raise SQLSTATE class 42 (plan D6, second option) | OV-1 | OV-1 | H; a report is destroyed on skew (DF-3) | cheap |
| PB-6 | ov1 `tests/test_drain_worker.py:512` | one real 61 s wait | as named | OV-1 | OV-1 | H | cheap |
| PB-7 | mb1 `api/receipt_door.py:152` | "one key, no keyring — the operator-session secret"; rotation voids every receipt | a dedicated receipt key, current plus previous | MB-1 | PR-184 D-1, "before any real campus" | H | cheap |
| PB-8 | em2 `intake/damper.py:812` | the reserved-word fold runs inside the admission lock, up to 3 calls | one `engages` result threaded through | EM-2 | EM-2 (SAFE, waits on ruling 194) | H | cheap |
| PB-9 | sms1 and dl1 `tests/test_delivery_receipt_matrix.py:60`, `:67`, `:71`, `:834` | channels only (sms, email); reused numbers; at most 7 steps; library call, not the route | in_app/push/voice when wired; per-notice numbers; route-level matrix | DL-1 | DL-1 (L11 ready) | H | cheap |
| PB-10 | th1 `worker.py:1241-1252` (3 ceilings) | a stored row with the chain head and a non-verifying token silences the stamp; a per-beat scan above the head; sequential scan of `chain_checkpoints` | verify the stored max against the pin; partial index; index | TH-1 | TH-1 (doors owed) | H | cheap |
| PB-11 | template-DB `tests/db_util.py:85`, `:102`; `tests/test_zero_leak_template.py:192` | clone leaks named; SIGKILL skips the hook; a failed mutation leaks to the next class | fingerprint terms; TERM before KILL ("a canon-embedded block, his to change") | template-DB | template-DB (two refusals; :83-84's sentence refused as false, THIRD STOP C.6) | H; the runner half is F1 (sealed `statespec_shards.py`) | cheap |
| DF-1 | main `db/apply_harness.py:48-54` | migrations run as a superuser, so FORCE RLS does not bind their author; "Parked for the founder as Q-7" | migrations run as a non-owner, non-BYPASSRLS role | the build parked it for him | NO OWNER (reserved file: "Q-7" 0 hits, "superuser" 0 hits) | F?: the build says his; ruling 100 would make it the hand's | cheap |
| DF-2 | main `understand/taxonomy.py:47-49`; `worker.py:1942-1945`; `0005…:12-13` | "Tenant release pinning lands with tenant activation and does not exist yet"; every campus runs the newest global release | a per-campus pinned taxonomy and graph release | the build | NO OWNER (program: "pinning" 0 hits) | H | cheap |
| DF-3 | main `0100…:78-85`; `Quarantine.tsx:64-71`; `ReportPage.tsx:172-176` | the queued reporter is told "it is saved, it is not lost, and it will be picked up"; a destroyed row's reporter is never told: "WHAT THE PERSON IS TOLD … Docketed, not built" | the reporter learns the truth, with what to do next | the build docketed it; Quarantine.tsx says the question is reserved at C4-3 | NO OWNER (reserved file 0 hits for quarantin/destroyed; no ledger row) | F3 + F5: words and a promise | cheap |
| DF-4 | main `notify/send.py:78-84`; `notify/dispatch.py:48-58` | "NO OPERATOR EVER LEARNS OF A SUPPRESSION OR A STRANDING … the §8.1 page … does not exist"; "NO REAPER … a stuck notification … silently never goes out" | a visible dead-letter page that pages a human | the build | IF-2 (reaper and dead-letter; G-A10-a RED); the §8.1 page: NO OWNER | H | cheap |
| DF-5 | main `notify/templates.py:173-178` | "WHAT IS NOT BUILT: a first-class operator task for a card the machine could not give words to"; the card strands | a task a named human sees | the build ("would be inventing a lane") | NO OWNER | F?: one of its two closes is "a statespec edge, which is sealed structure and his" | cheap |
| DF-6 | main `web/src/console/ConsoleShell.tsx:860-870` | ruled 2026-08-29 "storm above quarantine on storm days"; "until that arc lands, a real storm renders in calm order" | storm order on storm days, as ruled | the build | NO OWNER (program, reserved file, ledger: 0 hits) | H, building a ruled behaviour | cheap |
| DF-7 | main `Holds.tsx:123-131` | `RestHold` and `RideBackHold` are read and "Not rendered … no sentence for it is seated" | the operator sees what holds the card | the build | NO OWNER (THIRD STOP B.5 lists TL-1's Holds drafts, not these) | F3 | cheap |
| DF-8 | main `lexicon.ts:315-316` against `SEATED_SENTENCES_2026-09-24.md` §4 | both verification headlines were seated 2026-09-24 and still map to `null`, so they render raw; "his phrasing of the three classes is owed" | his seated headlines, wired | nobody (silent) | NO OWNER | H to wire; F3 for the `{class}` phrasing | cheap |
| DF-9 | main `console_api.py:1548-1556` | E10.6, a harmed person's own case record, "NOT built here … a FUTURE LAWFUL …" | the person obtains their own case record, redacted (`1_Vision.md:58`) | the build | NO OWNER (T-4781 A36) | F?, a covenant promise | costly to reverse |
| DF-10 | main `console_api.py:2706`; `notify/freeze.py:128`, `:170`; `confession.py:268`; `dispatch.py:441` | the two-person ceremony is unbuilt, so a correction under a live freeze is refused | canon's "never deadlock" correction | the build | NO OWNER (T-4781 A22) | F? | cheap |
| DF-11 | main `console_api.py:2445-2451` | a freeze has no chain literal; a fifth card-free namespace is "his to rule … §11-A34" | the gravest switch sealed in the proof chain | the build | NO OWNER | F1, canon §5.7's literal table | cheap |
| DF-12 | main `0102…:94-104` | an overflowed re-admission's human act stays on the row, "not yet what C5-7 asks … ⚑ HIS" | sealed in the chain | the build | NO OWNER | F?, a vocabulary widening | cheap |
| DF-13 | main `0107…:117`; `console_api.py:2243` | a stricter "zero-width" predicate "PARKED FOR HIM" | his reading, ruled | the build | NO OWNER | F5 | cheap |
| DF-14 | main `0108…:36`; `understand/pipeline.py:2027` | whether a model-id mismatch must degrade a card "is the FOUNDER'S fork" | ruled | the build | NO OWNER | F5 | cheap |
| DF-15 | main `intake/tripwire.py:275-284` | an emergency word glued to a word character does not fire; "THE FORK … THE FOUNDER'S AND IS DELIBERATELY NOT TAKEN" | ruled recall against false positives | the build | NO OWNER (reserved A-4 is format characters, not this) | F5 | cheap |
| DF-16 | main `notify/confession.py:27-33`, `:176-180` | a harmed member with no membership refuses the WHOLE confession (retention ruled but unbuilt) | the apology reaches the people it can | the build | NO OWNER (T-4781 A27) | F? | cheap |
| DF-17 | main `api/app.py:1482` | "Nothing here can turn routine email back on yet." | an opt-back-in, and a standing surface showing opt-outs (ruling 116's reading) | the build | MB-2 (not planned) | H | cheap |
| DF-18 | main `api/app.py:1456`; `notify/send.py:1564-1572` | no `List-Unsubscribe` one-click; a hard bounce writes no suppression (interim until SES's bounceType) | both, with the real adapter | ruling 6's interim | AD-3/AD-4 (plan first) | H | cheap |
| DF-19 | main `assign/store.py:534-537` | an orphaned assignment on a terminal card "has no honest end until a VOID edge exists … ⚑" | a VOID edge | the build | NO OWNER | F?, vocabulary | cheap |
| DF-20 | main `worker.py:221-226` | the heartbeat is stamped and "nothing anywhere WATCHES this column" | a watcher that pages | the build | OP-3 (plan first) | H | cheap |
| DF-21 | main `worker.py:197-210` | `resume_send`/`mark_ambiguous` are not run; "No dead-letter, no reaper" | crash recovery in the beat | ruling 7, then 130/131 | IF-2 (in flight; PS-13) | H | cheap |
| DF-22 | main `damper.py:820-823`; `worker.py:430-436` | the corroboration count "needs §5.2's card merge, which is unbuilt" | one desk item with a count | the build | RX-1 (plan first) | H | cheap |
| DF-23 | main `workorder/contract.py:23-24`; `workorder/store.py:311`, `:639` | the vendor wire is stubbed in Phase 1; tracker wiring and orphan recovery are "Phase 2" | facilities' own tracker receives the work | GROUNDWORK's phase | NO OWNER (no unit) | F2, a real provider | cheap |
| DF-24 | main `api/session.py:637-646` | sign-in timing oracle: "IN THE BODY, NOT YET THE CLOCK"; dissolves at the SSO cutover | constant time, or SSO only | the build | NO OWNER | H | cheap |
| DF-25 | main `notify/token.py:375` | "The fence is the epoch, it lives in lock 3, and it is unbuilt." | the authorization epoch | the build | LK-2/LK-3 | H | cheap |
| DF-26 | main `notify/reassess.py:62-63` | the `notice_active` → `corrected` REVISION branch is "NOT BUILT (named, G-21-gated)" | built | the build | not established (only two lines read) | H | cheap |
| DF-27 | main `store/envelope.py:155-160` | "The card-less scrub is DEFERRED, not built … destructive primitive and is the founder's to rule" | ruled | the build | NO OWNER found | F4, irreversible erasure | irreversible for a person |
| DF-28 | main `understand/prompts.py:52-58` | U8's dependency edges are not rendered (§11-A40); "a renderer no text uses would be a machine deciding" | his U8 text decides | the build | NO OWNER | F1, `prompts.py` is sealed | cheap |
| DF-29 | main `understand/spend.py:76-80` | DELETE plus re-INSERT resets the rate version ("FLAGGED not built") | an insert-only covenant on `send_policy` | the build | NO OWNER | H, a schema act | cheap |
| DF-30 | main `intake/worker.py:66-68` | "A second tenant needs a second worker until that slice lands." | multi-tenant scheduling | the build | NO OWNER | H | cheap |
| DF-31 | main stale deferral prose: `damper.py:34-40` (says the §5.8 handoff is unbuilt; 0127 landed it); `damper.py:57-62` (says the throttle needs migration 0009; 0011 built it); `compose.py:60` (says "the console does not exist"); `app.py:1026` (says "Q-27 asks the founder" against `:1195` "ratified 2026-08-07") | deferral words that are no longer true | dated corrections | nobody (silent) | NO OWNER | H, words only | cheap |
| DF-32 | main `0048…:43-46` | managers' reach to individual records through "a graph-release policy flag the institution ratifies* is NOT built" | the flag, if the institution ratifies one | the build (restraint) | NO OWNER | F5 | cheap |
| DF-33 | EM-2 W6 (`82506f44` "a web report carrying a reserved word is not held (ruling 127 names texts)") | a web text "SOS" relies on the tripwire alone | one hold rule for every channel | ruling 127 as framed (texts) | EM-2 (as ruled) | F5 | cheap |
| FC-1 | main `triage/handoff.py:200-207`, `:218`, `:1440-1441`, `:1515-1517`; `0127…:455`, `:496-497` (`eh_synthetic`); `worker.py:1762-1764` | a real campus gets `HandoffRefused: This handoff unit serves the fictional enclosure only.` every beat: no discovery, no SMS-only manual obligation, no emergency page | a real desk reached on Registry row 15's ladder | the cut plan (presumed rulings) | NO OWNER for lifting (EM-1…EM-5 all inside the enclosure; the activation sheet has no act) | F2, real people and provider | costly to reverse |
| FC-2 | main `triage/handoff.py:756-759` | claiming a handoff task needs `t.synthetic`: "The witnessed fictional operator is unavailable." | a real operator claims it | same | NO OWNER | F2 | cheap |
| FC-3 | main `ride_back.py:36-40`, `:178-183`, `:234-235`, `:287-301`, `:520-521`, `:797`; `verification.py:52-60` | a real campus never asks a reporter; the operator's attestation falls through to "the recorded weakening" | the reporter asked whether the fix held | PR-130/134/135, ruling 137 ("before any real wire") | NO OWNER for lifting | F2 | cheap |
| FC-4 | main `web/src/ReportPage.tsx:12-16`, `:72`, `:106` | every web report on any campus is filed as `member-demo@example.edu`, self-asserted, "Reporting as … (local dev session — fictional)" | each person reports as themselves | the build ("The local-auth session layer replaces this constant") | MB-2 (not planned; ruling 144) | F2 + H | cheap |
| FC-5 | main `SafetyLine.tsx:11-13`; `EmergencyHelp.tsx:10-12`; `ReportPage.tsx:150`, `:157`, `:178`, `:215` | "555-0199 (demo)" campus safety and "555-0100 (demo)" facilities on every member page | the real campus's numbers, per campus | the build | NO OWNER (ledger: 0 hits for "0199" or "safety line"; program: none) | F3 + F2 | cheap |
| FC-6 | main `worker.py:2084-2125`; `understand/provider.py:3-4`; `understand/router.py:53-65`; `pii.py:3-6`, `:184-235` | the route's provider is "T0/sandbox … owes the full control before any real person is reachable"; a report with contact data parks; names are never checked | a governed real-data route | ruling C3-1a ("fictional inputs, REAL model") | MD-1 (wiring) and activation §4 (fictional fire only); real data: NO OWNER | F2 | costly to reverse |
| FC-7 | main `worker.py:2194-2238` | anchoring uses only `SPINE_LOCAL_TSA_DIR`, a local test authority; otherwise `anchoring: unconfigured` | DigiCert and Sectigo, CA-pinned | ruling 139/138 | PF-1 (plan first); activation §3 | F2 | cheap |
| FC-8 | main `notify/sms.py`, `notify/email.py`; `api/app.py:273-282` ("fake-Twilio shape … UNAUTHENTICATED"), `:315-329` | fakes only; inbound takes JSON, not Twilio's form; no signature checks | real wires with signatures | rulings 71, 85, 138 | AD-1…AD-4; activation §1, §7 | F2 | cheap |
| FC-9 | main `operations/alert_port.py:1`, `:8`; `operations/beat_watch.py:112-120` | beat alert "fictional local acceptance only" | a real page when the beat dies | the build | OP-3 (plan first) | F2 | cheap |
| FC-10 | main `ConsoleShell.tsx:737-740` (drawn L274) | "SANDBOX — non-production · every person and place is fictional · nothing here can reach a phone", unconditional | the strip leaves when a real campus goes live | the drawing | NO OWNER (no switch, no act) | F3, his drawn words | cheap |
| FC-11 | main `0001…:38`; `0076…:99-104` | `activated_at` "NULL until the activation constraints hold: handoff channel · after-hours approvers · shield officer + backup · timezone"; nothing reads or writes it (`git grep activated_at`: 5 hits, all DDL or comment) | a campus cannot go live without its constraints | silent | NO OWNER (activation sheet 0 hits) | H to enforce what canon names | cheap |
| FC-12 | main `notify/templates.py:196-200` | a body or label with non-fictional contact data refuses "this is a fictional-only system", and the card strands (DF-5) | a real campus's notices render; person data is refused by a real-campus rule | the build | NO OWNER | F3 + H | cheap |
| FC-13 | main `console/…` seats `0092…:19`, `:76`; `ConsoleShell.tsx:134-135` | operators are seeded fictional seats; the sandbox password retires at the IdP crossing | real seats on a real campus | rulings 140, C3-1c | activation §8 (his) | F2 | cheap |
| FC-14 | main `ride_back`, `handoff`, RA-1 and MB-1 each read `tenants.synthetic` separately (three copies; RA-1 adds a fourth, THIRD STOP C.8) | an enclosure spelled four times | one enclosure, one lift | the builders | NO OWNER | H | cheap |
| FC-15 | ra1 `notify/living_audience.py:98-106`; `living_candidate.py:10-17` | a real campus returns `{"enclosed": "not_fictional"}`; a standing notice's changed audience is never observed | a newly affected person is noticed and parked for a human | the hand (plan F-1, "reversible by his word") | NO OWNER for lifting (needs §10's access logging ON) | F2 + F5 | cheap |
| FC-16 | mb1 `api/app.py:631-637`; `receipt_door.py:29-31`, `:204`; `ReportPage.tsx:167` | a receipt is minted and opened only on a fictional campus; elsewhere "Received. Your report is on the record." and nothing more, since main's reference is removed | a status link on every campus | MB-1 plan (PR-184 D-1) | MB-1's cure covers words only; lifting: NO OWNER | F2 + F3 | cheap |
| FC-17 | em1 `api/console_api.py` (branch) refusal: "this is a fictional-only system (@example.edu / 555-01xx only)" | a real operator who types a number is told the system is fictional | a refusal true on every campus | EM-1 | EM-1 | F3 | cheap |
| FC-18 | main `api/app.py:1031-1035` | a notice token "DOES NOT EXPIRE, AND IT CANNOT BE ROTATED — a leaked token has no cure today short of a migration (Q-29)" | expiring, rotatable links | the build | NO OWNER found | H | cheap |
| FC-19 | program SH-1 and RX-3; rulings 140, 148 | fictional shield seats and a simulator keyring by ruling; real ones are his | his acts at activation | his rulings | SH-1, RX-3 (plan first); activation §6, §8 | F2 | cheap |
| FC-20 | main `send.py:623-640` | a campus with no timezone REFUSES holdable sends ("activation constraint") | enforced at activation (FC-11) | Q-31 | NO OWNER (FC-11) | H | cheap |
| UV-1 | main `worker.py:342-344` | `BEAT_SECONDS = 30`, "Unratified and deliberately a knob" | measured and ratified | the build | PS-1 (not brought, not ratified) | H sets, he ratifies (ruling 72) | cheap |
| UV-2 | main `worker.py:334-340`, `:900` | `CARDS_PER_BEAT = 10` "No ratified value exists; this is a knob"; `RATIFIED_PER_BEAT = 10` | registered under ruling 72 | the build | NOT in PS | H (ruling 72) | cheap |
| UV-3 | main `understand/pipeline.py:111-121` | `min_confidence 0.4`, `min_candidate_gap 0.15`, "INVENTED" | measured and ratified; they decide machine routing versus human | the build | NOT in PS | H to register; he ratifies | cheap |
| UV-4 | main `understand/pipeline.py:124-134` | breaker `window 10`, `error_rate 0.5`, `min_samples 4`, `open_seconds 30`, "Four INVENTED" | ratified; they decide when the 911 line elevates | the build | NOT in PS | same | cheap |
| UV-5 | main `notify/send.py:654-659`; `confession.py:376-381`, `:878-895` | notice expiry "SUPPLIES IT VISIBLY — 7 days, a seed awaiting ratification"; "fork D6, surfaced and PENDING" (only in code: `git grep "fork D6"` finds confession.py and test_confession.py) | an expiry the founder ruled, or set per notice | the build | NOT in PS; NO OWNER | F3 + F5: the page says "valid until" and the sweeper ends the notice | cheap |
| UV-6 | main `notify/send.py:961-965` | `SPINE_PAGE_BASE_URL` defaults to `https://notice.example.edu`, "SUPPLIED VISIBLY (a pilot seed …)" | the campus's branded domain, or refuse to send | the build | NOT in PS; NO OWNER | F2 + H | cheap |
| UV-7 | main `0120…:223-229`; read at `0127…:1455` | `oncall_page_ack 30 min`, "BORROWED INTERIM … no page number was ever ratified"; 0118 ratified 0115's two borrowed rows, not this one | ratified, since it clocks emergency pages | the build | NOT in PS | H, then he ratifies | cheap |
| UV-8 | main `notify/draft.py:49-54` | `FRESHNESS_THRESHOLD 2 days`, "NO RATIFIED VALUE … SUPPLIED VISIBLY — see Q-23" | ruling 192: 48 h, deciding inclusion | ruling 192 (on C only) | PS-7, then PS-15; AU-2a | H | cheap |
| UV-9 | main `0127…:80-90`; `triage/handoff.py:36-46` | 14 provisional clocks, `first_deadline 60s` | Registry row 15 (ruling 189) | PR-81 | PS-3, then PS-12; the next 0127 amendment (see PT-26) | H, executing his ruling | cheap |
| UV-10 | main `ride_back.py:122-134` | `UNSENT_ASK_SECONDS 900`, `STALE_SENDING 300`, `NEGATIVES 2`, PROVISIONAL | ratified | the hand | PS-4 (brought, not ratified) | H, then he ratifies | cheap |
| UV-11 | main `intake/worker.py:89-99`; `damper.py:124`; `session.py:205-208` | `TICK 5 s`, `BACKOFF 30 s`, `MAX_ROWS 50`, `_DRAIN_BATCH 3`, `SESSION_TTL 12 h` with no server revocation | registered knobs | the build | NOT in PS; revocation is OP-1 | H | cheap |
| UV-12 | main `0085…:36-51` | six topic send classes "SEED AWAITING RATIFICATION (Q-20 topic axis)" since 2026-08-09; no product reader (grep outside 0085: 0) | ratified or retired | the build | NOT in PS | F? | cheap |
| UV-13 | origin/main `exchange/CAPABILITY_LEDGER.md` (floor column) | 72 of 212 rows have the floor UNMEASURED (`grep -c '\| UNMEASURED \|'`): 16 AC rows and 56 G rows; 47 RED, 17 AMBER, 8 WAITS-FOUNDER | each floor measured on its record | the program's order | each row's unit in PROGRAM-PHASE-1 | F3 for row metadata (ruling 175) | cheap |
| UV-14 | main `notify/cascade.py:11-14` | still says "SEEDS AWAITING RATIFICATION" though ratified | a dated correction | nobody | PS-10 (words-only correction owed) | H | cheap |

## The ones that matter most

1. **FC-5.** Anyone in danger who opens any member page on a real campus is shown "Campus Safety at 555-0199 (demo)", a fictional number, and nothing anywhere owns replacing it.
2. **FC-1 and FC-2.** On a real campus, a person whose report is an emergency gets no handoff, no manual-obligation conversion and no emergency page. The handoff organ errors every beat, and no operator can even claim the task.
3. **PT-36.** On a campus activated with email only (SES is activation act 1, Twilio act 7), no recipient receives any notice, email included, because dispatch waits for an SMS seam.
4. **DF-3.** A reporter whose queued report the machine destroys was told "it is saved, it is not lost, and it will be picked up", and is never told otherwise. OV-1's PB-5 adds a new way to be destroyed.
5. **FC-4.** Every web report on any campus is filed as the same fictional member, so nothing can ever be returned to the person who reported.
6. **FC-16.** With MB-1 as built, a web reporter on a real campus loses even today's 8-character reference and gets no status link at all.
7. **FC-3.** On a real campus no reporter is ever asked whether the fix held. An operator's attestation, recorded as a weakening, stands in for their word.
8. **PT-35, with FC-9.** A half-open database socket can hang the whole beat (emergency handoff, pages, sends) silently, and the beat watcher alerts only a fictional local socket.
9. **W-18.** A web reporter is told "you can ask about this report with that reference", and no route or channel accepts that reference.
10. **W-47.** A reporter answering a lapsed ride-back, or tapping a dead link, sees the raw text `{"detail":"no such notice page"}`: no page and no 911 line. `test_verification.py:3284` pins those bytes.
11. **UV-5.** A critical notice ends "on its clock" after seven days whether or not the hazard is over. The number was never ratified, and its fork (D6) is recorded only in a code comment.
12. **DF-5 and FC-12.** A card the machine cannot give lawful words to strands with no operator task, so its audience is never told and nobody is asked.
13. **FC-11.** Nothing enforces activation, so a real campus could run without its handoff channel, after-hours approvers or shield seats.
14. **DF-6.** On a real storm day the operator's console shows the calm order the founder ruled against.
15. **FC-6.** Real reports would reach a model route its own comment says "owes the full control before any real person is reachable". Names are never checked, and lifting this has no owner.

## What nobody has named

- **Seated words contradicted by the page they point to.** The ratified notice templates say "Open the link in this message for what is known." (`0104…:62-111`, `0106…:122-170`). The page they link says "The notice's own content is not published here yet." (`app.py:1306-1307`). T-4781 A33 counts the missing content, but not the contradiction with his seated words.
- **No one can call a texter back.** EM-1's own draft tells the operator "This panel shows no number for them, and nothing on this console can call or text them" (`Holds.tsx:393-397` on em1). On the texted-emergency path the platform gives no human a way to reach the person; TL-1 is blocked on F-8.
- **Raw machine words reach operators.**
  - `Storm.tsx:139-140` shows `intake_priority` and `overlay: {overlay}` raw.
  - `Holds.tsx:366` shows `{overlay}`, and `:448-450` shows `status {a.status}`.
  - `Ledger.tsx:31-35` renders `actor_ref` handles, not names ("The ref renders as the ref").
  - `console_api.py:3516-3520`, the CAS sentence (PT-4).
- **Refusals cite internals.** Operators read "§5.6 has the approval carry a RECORDED REASON" (`console_api.py:1830`) and "0083 refuses control characters at the schema" (`:2368`).
- **Key-identifying metadata in a comment.** `understand/router.py:59-64` carries a provider key's identifier and its last four characters. I name the class only.
- **No number in the text channel.** Only the web shows a (demo) safety number. The SMS standing line, the seated ride-back SMS and every notice template say "call 911 or campus safety" with no campus number.
- **"Four" ceilings, seven listed.** `test_capability_ledger.py:136` says four and lists seven, (a) through (g).

## The W-list: every sentence a person reads that is not SEATED, verbatim, numbered

How the standing is marked:
- **U** = UNMARKED AND UNSEATED;
- **R100** = the hand's words under ruling 100, marked so in code;
- **D** = marked "DRAFT — not seated" or "DRAFT, not locked";
- **⚑** = machine-authored, flagged in code under §11-A42 and listed on a walled sheet I did not open;
- **?** = the text appears in `design/console/DESIGN.md` but no seating cite sits beside it, so its standing is not established.

**What is SEATED and so is not listed:**
- `ride_back.py:78-113`, the seated §1 words;
- notice templates v1 and v2, FOUNDER_RATIFIED `A45-RAT 2026-08-20`;
- every console string carrying an `A43-RAT 2026-08-15`, `A44-RAT 2026-08-16`, `A35-RAT` or `L<line>` cite within three lines;
- every console string found verbatim on `design/console/variants/LOCK-CANDIDATE…`;
- MB-1's `SEATED` dictionary.

### A. The member's web pages (main): all U
- W-1 `SafetyLine.tsx:11-13`: "Emergency? Call 911 now, or Campus Safety at 555-0199 (demo). This page never waits on AI for an emergency."
- W-2 `SafetyLine.tsx:14`: "Is this an emergency?"
- W-3 `EmergencyHelp.tsx:8`: "If someone may be in danger"
- W-4 `EmergencyHelp.tsx:10-12`: "Call 911 now. Then, if you can, tell Campus Safety: 555-0199 (demo) — they coordinate with emergency services on campus."
- W-5 `EmergencyHelp.tsx:15-16`: "A person answers those numbers. Nothing on this page — and no AI — stands between you and them."
- W-6 `EmergencyHelp.tsx:19`: "Back to reporting a non-emergency campus issue"
- W-7 `router.tsx:71`, `:107`: "That page does not exist"
- W-8 `router.tsx:72`, `:108`: "Something went wrong here"
- W-9 `router.tsx:54-55`: "The page you asked for is not here — but the numbers above are, and a person answers them."
- W-10 `router.tsx:57`: "Go to the report form"
- W-11 `ReportPage.tsx:104`: "Report a campus issue"
- W-12 `ReportPage.tsx:106`: "Reporting as member-demo@example.edu (local dev session — fictional)."
- W-13 `ReportPage.tsx:120`: "If someone may be in danger"
- W-14 `ReportPage.tsx:125`: "What is happening, and where?"
- W-15 `ReportPage.tsx:136`: "Send report" / "Sending…"
- W-16 `ReportPage.tsx:148-150`: "Not yet received. If this page closes before confirmation, your report is NOT saved. Call Campus Facilities 555-0100 (demo), or use the manual path."
- W-17 `ReportPage.tsx:154-157`: "Not received. The send failed and this page cannot retry for you durably. Please try again, or call Campus Facilities 555-0100 (demo)."
- W-18 `ReportPage.tsx:163-166`: "Received. Your report is on the record — reference {first 8 of card id}. A named person owns what happens next; you can ask about this report with that reference."
- W-19 `ReportPage.tsx:172-179`: "Received, and waiting in line. Campus is getting an unusual number of reports right now, so yours is queued rather than opened yet — it is saved, it is not lost, and it will be picked up. It does not have a reference number until then. If this is urgent, do not wait for us. Call Campus Facilities 555-0100 (demo), or 911 if anyone is in danger."
- W-20 `ReportPage.tsx:212`: "If someone may be in danger, call 911 now"
- W-21 `ReportPage.tsx:214-216`: "Your words suggest this could be an emergency. Call 911, or Campus Safety at 555-0199 (demo) — a person answers, immediately."
- W-22 `ReportPage.tsx:220-223`: "Your report is saved but still waiting in line — campus is receiving an unusual number of reports right now, so it has not been opened yet and has no reference number. Do not wait for it. Call the numbers above."
- W-23 `ReportPage.tsx:227-229`: "Your report was not discarded — it continues on the normal path too, and the campus team will see it. Redirecting you to people is a step we record, not an exit."
- W-24 `ReportPage.tsx:233-235`: "This screen is shown by a fixed rule, before any AI reads your report. It errs toward showing you this — a false alarm here is cheap; a missed emergency is not."

### B. SMS replies (main `api/app.py`)
- W-25 `:234-235`: "If this is an emergency, call 911 or campus safety now." These are the seated §1 SMS's first-sentence words, but their use as the standing line on intake replies carries no seating mark: U.
- W-26 `:239-241` (U): "If this is an emergency, call 911 or campus safety now — do not wait for this channel. Your report was still received."
- W-27 `:254-257` (U): "{W-25} If this number is registered for campus notices, it is now opted out of routine texts; reply START to opt back in. Emergency alerts may still be sent."
- W-28 `:258-260` (U): "{W-25} If this number is registered for campus notices, it is now opted in; reply STOP to opt out of routine texts."
- W-29 `:261-263` (U): "{W-25} Campus notices: reply STOP to opt out, START to opt in. To report a campus issue, describe it in a message."
- W-30 `:814` (U): "Your report was received."
- W-31 `:816-817` (U): "Your report was received and is queued — not yet processed."

### C. Server-rendered pages and member refusals (main `api/app.py`, unless named)
- W-32 `:1297-1299` (U): "Campus notice"
- W-33 `:694` (U): "This notice has been resolved."
- W-34 `:695` (U): "This notice has expired."
- W-35 `:696-697` (U): "This notice was withdrawn before it was ever approved, and a message should not have gone out for it."
- W-36 `:698-699` (U): "This notice was not approved, and a message should not have gone out for it."
- W-37 `:701-702` (U): "The status of this notice could not be determined, so this page does not say whether it is still in effect."
- W-38 `:1267-1268` (U): "It is shown so the record of what you were told does not vanish."
- W-39 `:1270-1272` (U): "This notice has expired — it expired on {expiry}. It is shown so the record of what you were told does not vanish."
- W-40 `:1275` (U): "Approved by {approver_ref} on {approved_at}."
- W-41 `:1277-1278` (U): "This page's notice carries no recorded approval, which should not happen; nothing was sent on its authority."
- W-42 `:1284-1293` (U): "No expiry was recorded for this notice." / "Its recorded expiry was {expiry}." / "This notice was valid until {expiry}." / "This notice is valid until {expiry}."
- W-43 `:1301` (U): "Owner: {owner_ref}."
- W-44 `:1306-1307` (U): "This page carries the record of who authorized this notice. The notice's own content is not published here yet."
- W-45 `:1326-1333` (U): "Opening this page was counted as a page fetch on this notice's delivery record. A fetch is not a claim that anyone read it." / "Opening this page was not added to this notice's delivery record." followed by " Nothing about your device or location is added to that record."
- W-46 `:1334`, `:1437` (U): "If this is an emergency, call 911."
- W-47 `:1095`, `:1372`, `:1380` (U): the raw 404 body `{"detail":"no such notice page"}`, shown for a dead notice link, a dead ride-back link and every refused ride-back answer.
- W-48 `:1392-1395`, sent as a JSON 404 (U): "This link stops nothing: it is not one this campus sent, it was already used, email to this address is already stopped, or this campus now checks links with a different key than the one that signed it."
- W-49 `:1459-1465`, `:1435-1436` (U): "Stop routine email" (title and button) / "This stops routine campus notices by email to the address this link was sent to. Emergency alerts may still be sent to it. Text messages are not affected." / "Opening this page changed nothing. Only the button below stops the email."
- W-50 `:1477-1482` (U): "Routine email stopped" / "Routine email to this address is stopped. Emergency alerts may still be sent to it." / "Text messages are not affected: to stop routine texts, reply STOP to a campus text." / "Nothing here can turn routine email back on yet."
- W-51 `:391-395` (R100, marked `:383-390`): "Your report was looked at again. The campus had decided it was not something the campus can act on, and that decision was wrong. It is back with the campus, and a person will look at it next. We do not know yet who will handle it. You do not need to report it again."
- W-52 `:563` (U): 404 "Nothing to tell on this report."
- W-53 `:442`, `:445-447`, `:454-455` (U). These are reachable only through the page's own call: "unknown report" / "This endpoint cannot confirm a web deflection for this report." / "no live deflection on this card — sealing it would be a false event"
- W-54 `ride_back.py:120`, rendered `:809` (D; the hand's reading of ruling 147, `:117-119`): "DRAFT, not locked"

### D. Email (main `notify/send.py`)
- W-55 `:1299-1301` (U): "To stop routine campus notices by email, open this link: {link}" (newline) "Emergency alerts may still be sent. Text messages are not affected."
- W-56 `:966-972` (U): the email SUBJECT is the whole rendered notice body; "No ratified subject exists".

### E. Branch MB-1 (`mb1-receipt-door-build-4795`)
- W-57 `receipt_door.py:65` (R100): "Report status"
- W-58 `:66-68` (R100): "This link does not open a report here. Check that the whole link was copied. To tell the campus about a problem, make a new report."
- W-59 `:69` (R100): "This page cannot be shown right now. Please try again later."
- W-60 `:75-80` (R100): W-51's sentence, moved here.
- W-61 `:97` (D): "DRAFT — not seated"
- W-62 `:99-100` (D): "We have your report. It is with the campus. This page will say what happens next."
- W-63 `:101-102` (D): "We have your report. The campus has not yet decided who will handle it. A person will look at it next."
- W-64 `:103` (D): "Your report has been given to the people responsible for it."
- W-65 `:104` (D): "The work you reported has been recorded as done."
- W-66 `:105` (D): "Your report is closed. The fix held."
- W-67 `:106-108` (D): "Your report is closed. We could not confirm the fix with anyone. If it has not been put right, tell us again."
- W-68 `:109` (D): "If you think that is wrong, report it again and say why." This replaces the seated appeal sentence, because there is no appeal route yet (MB-4).
- W-69 `:110-111` (D): "Your report was opened again. We do not know yet what happens next."
- W-70 `:112-113` (D): "The campus has your report, but this page cannot say where it is now."
- W-71 `:115` (D): "You do not need to report it again."
- W-72 `:116-117` (D): "Anyone with this link can see this page, so keep it to yourself."
- W-73 `ReportPage.tsx:167` (U; edits main's W-18): "Received. Your report is on the record."
- W-74 `ReportPage.tsx:195-197` (D): "Keep this link to see what happens to your report. We cannot give it to you again." / "Your report's status" / "DRAFT, not locked"

### F. Branch EM-1 (`em1-texted-end-build-4788`; operator-facing; drafts marked in comments as W-1…W-11 of EM-1's own list)
- W-75 `Holds.tsx:390-392` (D): "A named human recorded an attempt to reach this person. A named human confirms the person reached the emergency channel — or records another attempt."
- W-76 `Holds.tsx:393-397` (D): "This person reported by text. This panel shows no number for them, and nothing on this console can call or text them. If your campus tries to reach them by its own means, record here what was tried and what happened; the handoff can be confirmed after that."
- W-77 `Holds.tsx:433-434` (D): "What was tried, by what means, and what happened — in your words. Not their number or name."
- W-78 `Holds.tsx:435`, `:437` (D): "Hold to record your attempt" / "Your attempt is sealed in your name."
- W-79 `Holds.tsx:438-440` (D): "your record of what was tried — never a claim that anyone was reached; the emergency hold stays until a named human confirms the handoff"
- W-80 `release.py:108-110` (D): "a contact attempt carries its reason — what was tried to reach the person is the whole of what this records"
- W-81 `console_api.py` (branch; U): "the attempt's reason was refused: it holds non-fictional person-data ({kinds}); this is a fictional-only system (@example.edu / 555-01xx only), and a person's contact details must never be sealed into the record"

### G. Operator console (main `web/src/console`)

**ConsoleShell.tsx.**
- W-82 (U): "Sign in to the console" (:187); "The handle and password did not match an active seat." (:189); "The sign-in could not be sent. Please try again." (:194); "Operator handle" (:214); "This campus signs in through its identity provider." (:173); "could not read" (:598); "frozen · no episode recorded" (:615); the labels "This seat" (:556), "Thrown by" (:629), "Last beat" (:670).
- W-83 (the hand's, flagged §11-A32 at `:321-328`): "Lift the cover to thaw" (:440); "Why it is safe to send again, in your words" (:449).
- W-84 (?): "Every send stops. The ones already held stop too." (:429); "Sends can move again. The fence re-opens; nothing is re-sent by lifting." (:430); "Operator sign-in" (:186); "Sign in with your campus account" (:208); "no heartbeat recorded" (:677); "the switch was refused ({status})" (:380).

**Dispatch.tsx (⚑, `:65-67`).**
- W-85: "Hold to acknowledge the page" (:270); "acknowledged by {seat} · sealed" (:271); "The page stops waiting." (:276); "an answer by name — never the breach beneath it closed" (:278).
- W-86: "An acknowledgment is the assignee's own act — and {assignee_ref} is not at this seat." (:330-332); "Why you are closing this for {…}, in your words" (:336); "Hold to close on their behalf" (:348); "closed on behalf by {seat} · reason required · sealed" (:349-350); "The ack closes on their behalf." (:355); "your own act, sealed in your name, for the absent assignee — never dressed as their statement" (:357).
- W-87: "The seat that takes it now" (:412); "Minutes allowed to acknowledge" (:422); "Why this passes to another seat, in your words" (:434); "Hold to reassign" (:446); "reassigned by {seat} · reason required" (:447); "The assignment passes to a new seat." (:453); "the old assignment closes in your name, with your reason — the new seat's clock starts fresh" (:455).
- W-88: "Hold to acknowledge the assignment" (:503); "The work clock starts." (:509); "your own statement, sealed in your name - the guard admits only the assignee's seat" (:511).
- W-89: "assign a case" (:573); "The card to assign, by its id" (:577); "The seat that takes it" (:587); "Hold to assign the case" (:611); "assigned by {seat} · sealed" (:612); "One card lands on a named seat." (:617); "an assignment recorded — never the work begun" (:619).
- W-90: "stale — its ack clock ran out · unanswered" (:649); "assigned · unacknowledged" (:681); "no operator is signed in — pages and assignments answer only to a witnessed seat" (:728); "Dispatch — pages and assignments" (:759); "the dispatch lane could not be read" (:765); "Nothing waits on this lane — every page answered, every assignment acknowledged." (:774); "{n} page(s) unanswered · a named answer is owed" (:784-785); "{n} assigned · awaiting acknowledgment" (:797).

**Holds.tsx (⚑, `:85-96`).**
- W-91: "emergency overlay · the hold is live" (:365); "the deflection was rendered — a named human confirms the person reached the emergency channel" (:378); "the deflection has not been rendered to the person yet. Nothing here can confirm a handoff that has not been attempted; this row will offer its act once the member surface records the attempt." (:380-383); "How you know the person was handed off, in your words" (:390); "Hold to confirm the handoff" (:391); "The emergency hold releases." (:393); "your acknowledgment that the person reached the channel — never a claim that anyone answered them" (:394-395).
- W-92: "obligation · a notice is standing to these people" / "obligation · a notice is still owed" (:442-443); "· a notice on this slot has not finished — the record does not yet say these people were reached, and it does not say they were not. There is nothing to excuse while a notice is standing: end the notice below, and this row ends with it" (:451-454); "· this campus has not told these people and has not said why not" (:455-456); "Why these people are no longer owed a notice, in your words" (:467); "Hold to discharge the obligation" (:468); "This campus stops owing these people a notice." (:470); "your ruling, sealed in your name, with your reason — never a record that anyone was told" (:471-472).
- W-93: "notice · still in flight" (:493); "this notice's dispatch is live" (:506); "this one is not ended here — an approved notice is recalled in the case-room, and one already dispatching is on the wire, where the honest answer is to wait" (:507-509); "Why the matter is over, in your words" (:516); "Hold to resolve the notice" (:517); "The notice stops standing, and its audience ends with it." (:519); "held rows end unsent, with your reason on each — never a recall of anything already delivered" (:520-521).
- W-94: "escalation · the clock noticed silence" (:541); "What you did about the silence, in your words" (:553); "Hold to answer the clock" (:554); "This escalation stops waiting." (:556); "no operator is signed in — what holds a card open answers only to a witnessed seat" (:599-600); "What holds this card open" (:654); "what holds this card open could not be read" (:660); "Nothing holds this card open — no emergency hold, no obligation outstanding, no notice in flight, no clock waiting." (:669); "emergency hold · blocks every terminal" (:678); "{n} audience(s) still owed a notice" (:688-689); "{n} notice(s) in flight" (:709-710); "{n} escalation(s) unanswered" (:723-724).

**Storm.tsx (⚑, `:37-38`).**
- W-95: "content withheld — elevated shield" (:111); "floored — §5.1a lifted this card · " (:138); " · stale escalation open" (:141); "{n} card(s) waiting for a person" (:193); ", {n} shown on this page" (:178); " — and {n} more submission(s) ({n} tripwire-tier) wait(s) behind it, {n} of them damper-held" (:182-189); "The queue — Screen 2, storm" (:243); "the queue could not be read" (:245); "no cards waiting" (:256).

**LateDisposition.tsx (U; no mark, no cite, no flag).**
- W-96: "Late disposition facts" (:83); "Late disposition facts could not be read" (:84); "The operator session could not be read; obligations are unknown." (:85); "Sign in to read this card." / "Read unavailable ({status})." (:70); "The response was incomplete; obligations are unknown." (:72); "Read unavailable. Obligations are unknown." (:75).
- W-97: "Late completion is not available." (:92); "Ending this card as not campus: this is a snapshot, not permission to close. Viewing it changes no work or obligations." (:93); "This card is not active; late disposition does not apply to its current state:" (:94); "Existing holds above: {n} owed audience slots, {n} notices in flight, {n} open clock tasks. Emergency hold: {…}. Clearing these is not readiness." (:96).
- W-98: "Audience history" (:97); "No audience rows recorded. This does not establish readiness." (:98); "Audience slot {…}: … . Dispatch record:" (:100); "Final update still needed; its performer and linked completion evidence are unavailable. Ending an old notice is not this update." (:101); "This audience is still owed. Withdrawn or rejected drafts do not discharge it." (:102); "Recorded discharge by {…}; reason {…}. A future disposition by the same human has not been evaluated." (:103); "No notice rows recorded; no claim that people were reached." (:104).
- W-99: "· harm correction, not a routine final update" (:106); "· no delivery rows recorded" / ": {n} delivery rows" (:107); "Delivery states are historical facts, not final-update reach. Missing, suppressed or ambiguous rows and email provider acceptance do not establish that people were reached." (:110).
- W-100: "Work-order history" (:111); "No work-order rows recorded; foreign work has not been ruled out." (:112); ". Local close causes: {…}. Foreign cancellation is unknown; local closure is not a vendor receipt." (:113); "Last-inch work" (:114); "Open high-need tasks already enter the on-call page lane at any hour when configured. That lane does not prove a physical send, receipt, acceptance or transfer." (:115); "No last-inch task rows recorded. Acceptance and transfer remain unevaluated." (:116); "Human resolution claim by {…} — not a delivery receipt" (:117).

**Ledger.tsx (U, except W-103, which is D).**
- W-101: "Cutoff returned by the server" (:157); "Read started" (:159); "Chain scope" (:162); "Not established" (:165); "tenant chain at read time; not a historical prefix proof" (:146).
- W-102: "chain UNVERIFIED · {n} entries · {n} break(s)" (:229-230); "The chain does not verify." (:247); "— the record cannot prove itself here." (:249); "The export below still carries what exists; a skeptic verifying it offline will reach the same conclusion, which is the alarm working." (:250-251); "this walk checked {…}, genesis-rooted, over the campus's whole chain — it did not check {…}, which need the export and a CA you pin out of band." (:260-263).
- W-103 (D): "DRAFT, not locked" (:363).
- W-104: "Recorded on or before" (:364); "Use a full ISO date and time with Z or a numeric offset, such as 2026-01-15T14:30:00+05:30. Matching includes the cutoff." (:369); "Enter a full ISO date and time with seconds and Z or a numeric offset." (:338); "Apply cutoff" (:373); "Return to current ledger" (:376); "✕ no ledger" (:384); "Nothing is sealed under this card yet." (:397); "Sign in to export. The sealed proof carries the people this campus wrote to, so it answers only to a witnessed seat." (:475).

**Raw keys that reach an operator untranslated (`lexicon.ts`).** 92 of 118 keys are `null`: 84 event literals, 6 delivery states and 2 channels (`grep -c -E "^\s+'<axis>:…': null"`, per axis).
- W-105: 50 null event literals have a product mention or a 0127 trigger, so they can reach the card Ledger headline raw. This is a mention census, not a driven producer check:
  - `assign.acknowledged`, `assign.acknowledged_on_behalf`, `assign.assigned`, `assign.reassigned`, `assign.stale_escalated`;
  - `card.reopened`, `card.reterminalized`, `claim.ratified`, `claim.reratified`;
  - `delivery.endpoint_suppressed`, `delivery.page_fetched`, `delivery.release_refused`, `delivery.state_changed`;
  - `emergency_handoff.artifact_ratified` and `emergency_handoff.artifact_revoked` (both card-free);
  - `impact.expanded`, `impact.reassessed`;
  - `notice.dispatched`, `notice.expired`, `notice.rejected`, `notice.stale_escalated`;
  - `page.acknowledged`, `page.sent`, `page.stale_escalated`;
  - `protect.obligation_discharged`, `quarantine.readmitted`;
  - `redirect.contact_attempted`, `redirect.handoff_confirmed`, `redirect.handoff_progress`;
  - `report.dispositioned`, `report.stale_escalated`, `restore_reach.opened`;
  - `route.exception`, `route.resolved`;
  - `understand.abstained`, `understand.card_landed`, `understand.pipeline_completed`, `understand.pipeline_degraded`, `understand.step_completed`;
  - `verification.class_selected` and `verification.confirmed` (both SEATED in §4 but unwired, DF-8), `verification.negative`, `verification.ride_back_sent`;
  - `workorder.closed`, `workorder.conflict_detected`, `workorder.drafted`, `workorder.linked`, `workorder.pushed`, `workorder.status_changed`, `workorder.sync_degraded`.
- W-106: the delivery states `carrier_delivered`, `confirmed_read`, `dispatched`, `outcome_ambiguous`, `queued`, `sending` and the channels `in_app`, `push` render raw on the fate and terms rows.

### H. Refusals shown to an operator (main `api/console_api.py`, `api/session.py`): all U (0 of 32 found in `A43_PANEL_SENTENCES.md`, `A44_PANEL_SENTENCES_2.md` or DESIGN.md by text match)

**Reasons required, from console_api.py.**
- W-107 `:875`: "putting a destroyed report back carries its reason — why the recorded reason was wrong about this payload, or why the defect behind it is cured. A report re-admitted with no account is a machine's judgment overruled on nobody's stated grounds"
- W-108 `:1484`: "a discharge carries its reason — 'why these people are no longer owed a notice' is the whole of what this seal records"
- W-109 `:1646` and `:1740`: "a withdrawal carries its reason — an ending nobody can explain is an ending nobody can appeal" / "a resolution carries its reason — an ending nobody can explain is an ending nobody can appeal"
- W-110 `:1830`: "§5.6 has the approval carry a RECORDED REASON — an approval with no reason is a signature with nothing above it"
- W-111 `:1939`: "a refusal carries its reason — the covenant owes the drafter the reason their notice was refused, and a refusal nobody can explain is one nobody can appeal"
- W-112 `:2195`: "closing the last inch carries its reason — how this person was reached, or why the obligation is closed. A task that closes with no account is a person taken off the queue on somebody's word alone"
- W-113 `:2361`, `:2368`: "the gravest switch is never unexplained — say what is happening on this campus. A freeze with no account of itself is every send stopped on nobody's stated grounds, and a lift with none is a campus un-silenced the same way" / "the recorded reason is one line of plain text — 0083 refuses control characters at the schema, and this reason is read back on a standing row beside the human who typed it"
- W-114 `:2613`, `:2714`, `:2789`: "a correction states why the record is being corrected — an institution correcting itself with no account of what it got wrong has corrected nothing" / "a confession's expiry is when this apology stops being in effect, and it cannot already have passed — §5.6's third triad leg is a promise about the future" / "a reopen carries its reason — what was found after the card closed that it must be reopened to correct"
- W-115 `:3162`, `:3250`: "a reassignment carries its typed reason — the old assignee's closure is part of the record, and a closure nobody can explain is one nobody can answer for" / "closing an ack on a colleague's behalf carries its reason — it ends another person's clock, and the absent assignee deserves a record of why somebody answered for them"
- W-116 `:3368`, `:3375`, `:3427`, `:3500`: "an attestation carries its evidence — what was tested, how, and what was observed; a line nobody can see is the paperwork §5.4 says never mints verified_resolved" / "an override reason, when given, is a line a person can read — it is the record of why a person-facing class was weakened to the floor" / "an approval carries its reason — why the reporter is the one to ask" / "a note, when given, is a line a person can read — a close's own words sit in the record beside its cause"
- W-117 `:2058`: "an instruction is a sentence a person acts on — a line with nothing visible in it would be signed for, sealed, and read by nobody. Send null to clear it"

**Other fixed refusals, from console_api.py.**
- W-118 `:383`, `:961`: "the current step could not complete. Refresh and review the card before acting again." / "recorded_before must be an ISO timestamp with a timezone."
- W-119 the flat misses `:891`, `:940`, `:999`, `:2210`, `:2628`, `:2899`, `:3060`, `:3509`, each ending "This refusal does not say which, deliberately.":
  - "no quarantined row is readable for that id from this seat — it may not exist or may belong to another campus."
  - "no sealed record is readable for that card from this seat — it may not exist, may belong to another campus, or may have nothing sealed yet."
  - "no notice record is readable for that card from this seat — it may not exist, may belong to another campus, or may carry no notice yet."
  - "no open last-inch task is readable for that id from this seat — it may not exist or may belong to another campus."
  - "no sealed correction is readable for that id on that card from this seat — it may not exist, may belong to another campus, may not be a correction, or may still be staged and unfolded."
  - "no page is readable for that id from this seat — it may not exist or may belong to another campus."
  - "no assignment is readable for that id from this seat — it may not exist or may belong to another campus."
  - "no work order is readable for that id from this seat — it may not exist or may belong to another campus."
- W-120 `:3074`, `:3079`, `:3439`, `:3534`, `:3549`: "this assignment is not the card's live one — it was reassigned or already closed; act on the row the lane shows" / "an acknowledgment is the assignee's own act — this assignment belongs to another seat" / "the ride-back ask is refused: an ask is already open on this card (ride_back_asks_one_open)" / "The result is not confirmed. Read or replay this request identifier." / "The governed handoff record refused this act."

**Sign-in, from session.py.**
- W-121 `:401`, `:414`, `:687`: "this seat has no witnessed session — an operator must sign in. This refusal does not say whether a session was absent, expired, or forged, deliberately." / "sign-in refused — this identity does not hold a seat on this campus, or the sign-in could not be completed. This refusal does not say which, deliberately." / "sign-in refused — the handle and password did not match an active seat. This refusal does not say which was wrong, deliberately."
- W-122 `:423`, `:437`, `:448`, `:460`, `:469`: "no identity provider is configured for this deployment — the campus sign-in crossing is not wired here. This is a statement about this deployment, not about you." / "the campus identity provider could not be reached — sign-in cannot start right now. This is a statement about the provider, not about you; nothing here is wrong with your account." / "the campus identity provider was reached but identifies itself differently than this deployment expects — sign-in cannot proceed until the configured issuer matches it. This is a configuration fault to fix, not a problem with your account." / "this deployment requires campus single sign-on, but its identity provider is not fully configured — sign-in is unavailable until an administrator completes it. No password fallback is offered while single sign-on is required, deliberately." / "the sandbox password retired when this campus crossed to its identity provider (T1, founder ruling C3-1c, 2026-08-13). Sign in at /api/console/session/oidc/start — the seat is the same; only the proof of who you are moved."
- W-123: refusals passed through verbatim from store or model exceptions (`console_api.py:902`, `:1117`, `:1207`, `:2101`, `:2405`, `:3532`) reach the operator in the exception's own words. I did not enumerate them.

**The list's size.** W-1 to W-123 are 123 numbered entries. Several entries bundle the sentences of one element or one act, which is why the count is of entries and not of sentences.

## Could not verify

- **Lexicon producers.** The census behind W-105 is lexical: the literal is mentioned in product Python or staged by a 0127 trigger. I did not drive a single producer.
- **The console extraction.** It is a regex over JSX text and string literals, after merging `' + '` concatenations. Sentences built inside nested ternaries or template literals may be split or missed. A match in DESIGN.md does not prove a seating; those entries are marked "?".
- **The A43/A44 cites.** I attributed them by proximity (a cite within ±3 lines), not by reading the sheets row by row.
- **Other paths to an emergency page.** FC-1 rests on the handoff sweep and on paging.py's three arms (escalation task, fold quarantine, high-need restore). Whether a stuck emergency card on a non-fictional campus would eventually open an escalation task through the waiting-card clock (240 min) and so page through arm 1 is not traced.
- **Unanchored cards.** Whether a card on a real campus without `SPINE_LOCAL_TSA_DIR` can ever reach `resolved` is not traced.
- **Ownership.** My "NO OWNER" findings come from text searches of PROGRAM-PHASE-1, the THIRD STOP section, the reserved file and the ledger. A unit could own an item under other words.
- **Not covered.** The verifier CLI output a stranger reads; the 32 test files beyond their ponytail windows; DF-26 (reassess) beyond two lines; `understand/client.py:312`; `verification.py:122` ("REACH … IS STILL UNMEASURED"); `workorder/store.py:711`.
- **My effort level** (see Basis).

## Closure

**Scratch left in `<S>/4831/`:**
- `pony_main*.txt`, `defer_*.txt`, `fiction_main.txt`;
- `diff_<unit>.patch` (10 files);
- `console_*.tsv`, `null_*.txt`, `ledger.md`, `activation.md`, `lexicon.ts`, `app.py`, `console_api.py`, `session.py`, `files.txt`;
- `src/` (the console screens, the lock and final HTML, DESIGN.md, A43.md, A44.md);
- `extract.py`, `extract2.py`, `cites.py`, `refusals.py`.

**Harness refusals:** none.

**What I changed:** nothing tracked. `git status --short` in my worktree is empty. In C it shows ` M exchange/session-prepared-2026-09-25/scripts/agent-ids.md`, which I never touched; it was already modified by another hand.

**My slips:**
1. While trying to redact a comment in `understand/router.py`, my own tool output printed the last four characters of a provider key from `:64`. My sed missed the pattern. I do not repeat them here.
2. One `git ls-tree | grep` printed the file name `sheets/A45_NOTICE_TEMPLATES_v2.md`, a name under a walled path. Its content was not opened.
3. `git merge-base --short` does not exist and printed a usage error; I re-ran without it.
4. An `echo ======` failed in zsh, with no effect.

No `cd` was used, no network, no `gh`, no containers, no test suite.
