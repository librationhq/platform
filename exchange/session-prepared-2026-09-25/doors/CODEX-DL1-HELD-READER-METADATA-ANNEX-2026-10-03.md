# DL1 held-reader metadata annex for Q39

## Status and source basis

T0/off cliff, read-only metadata investigation. No held file content was read, hashed, searched or scanned. This annex qualifies an existing automated reader; it grants no runtime, source access, implementation or landing. Requested worker GPT-6.1 Sol High; served-model telemetry unavailable.

Candidate: `9f281a1aa1f772477c9db5a9b3917b7c89bd40c3`, tree `fcaedfeccfedf8272918861331b9e869dc361dcd`, fresh-main basis `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`. Candidate root is the DL1 integration worktree. Local Git was transport denied, with no lazy fetch, no global/system configuration or replacement objects. The intersection uses tracked path names and filesystem presence only. These are working-tree reader facts, not content or remote-freshness evidence.

Actual source:
- `packages/spine/tests/test_fictional_register.py`: 96133 bytes, SHA256 `4393a6e723a4b52a5a496c34bda4dc34253847d3c5a23e0db7f1b908393ddfbb`.
- `tools/session.py`: 202502 bytes, SHA256 `09673c70bcdc6dda5d623704aa8aab76c0fd2531016e9aabaf6094c363690a60`; public wall constants at129–130 only supply the named path classes.
- `evals/run_evals.py`: 19408 bytes, SHA256 `adb83571c3c7697d698f13c92eac6509acb750e383b12cc97d51ee69907d5d69`.
- `.github/workflows/ai-code-gates.yml`: 8848 bytes, SHA256 `694d3454a53a1b88cf241ab4ff6d1b6ccfe7f05fa55b0fe5e535c9e04257054f`.
- Retained full shard-runner review: `evals/statespec_shards.py` 29014 bytes, SHA256 `581bd90c2f29225025e832c6612473fafcabf1fb7e5a25d59890d5078a7b2a89`; flat `test*.py` discovery and actual unittest module invocation. No collection/import was performed here.

## Actual readers and diagnostics

`_files`356–405 asks local Git for the index's complete tracked path list and yields scannable paths. Content comes from working-tree `read_bytes`, rather than from a pinned Git blob. It excludes vendors, its own source and .pyc/.sha256 only; it does not apply the session wall classes. Its independent `_everything`491–557 checks the indexed path set and filesystem metadata, without reading those files' contents.

The whole requested module reads every yielded file at:
- Email-register assertion904–923, content read915.
- Telephone-register assertion925–939, content read929.
- Telephone non-vacuity assertion941–973, content read957.
- Email non-vacuity assertion1563–1602, content read1579.

Normal register failures accumulate relative paths and report the class, never the matched value. Non-vacuity assertions report aggregate counts/absence. Exemption matching224–248 compares bytes with fixed public pins; it does not print the matched value.

These scanner paths have no catch-and-sanitize wrapper around an unexpected read, Git or predicate exception. Ordinary unittest exception formatting can expose exception type/message, Python source-line context and command/path information. The inspected ordinary read/Git failure paths do not deliberately print the held file's contents or matched bytes; this is not a guarantee against arbitrary unexpected diagnostics. Any unexpected exception is setup/error evidence, not a clean person-data verdict. Stop the step and retain raw capture under its authorized custody; publication into records/chat must be limited to reviewed path/class/count/type facts, withholding raw messages/source context if they expose prohibited content. Do not weaken or replace the checker to achieve that publication limit.

Affected local command, unchanged whole selection:
`/opt/homebrew/bin/python3 -S -B -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii`.

Affected unchanged CI:
all six shard jobs call `python3 evals/run_evals.py`; `spine-statespec` invokes the complete shard runner. The fictional-register module necessarily belongs to one shard. Additionally `GATE_CHECKS`'s wired pii-lint command explicitly names the same whole module alongside test_pii. No claim is made that each of the six shards individually runs it. The web job does not supply this scanner proof. Aggregate success requires the unchanged shard and web outcomes.

## Exact intersection: 43 consumed paths

Every entry below is tracked and present in the candidate and is not excluded by this reader. Counts: one specifically held SQL record, four founder-lane paths, five sealed-lane paths and33 sheets paths. The class intersection is computed from the already named wall constants; no semantic judgment or content identity is inferred.

1. `evals/records/the-47-mind-outputs-2026-08-29.sql`
2. `exchange/founder-lane/DIRECTED_DRAFTS.md`
3. `exchange/founder-lane/DIRECTED_FLOORS.md`
4. `exchange/founder-lane/EXAM1_INDEPENDENT.md`
5. `exchange/founder-lane/EXAM2_HORIZON.md`
6. `exchange/sealed-lane/DIRECTED_DRAFTS.md`
7. `exchange/sealed-lane/DIRECTED_FLOORS.md`
8. `exchange/sealed-lane/EXAM1_INDEPENDENT.md`
9. `exchange/sealed-lane/EXAM2_HORIZON.md`
10. `exchange/sealed-lane/ORIENTATION.md`
11. `sheets/A45_NOTICE_TEMPLATES_v2.md`
12. `sheets/AMBER_WORKSHEET.md`
13. `sheets/BOOK_DELTAS_2_FOR_RATIFICATION.md`
14. `sheets/BOOK_DELTAS_3_FOR_RATIFICATION.md`
15. `sheets/BOOK_DELTAS_FOR_RATIFICATION.md`
16. `sheets/BOOK_I_QUESTIONS_SHEET_Q13.md`
17. `sheets/CEREMONY_DIFFS.md`
18. `sheets/DEPLOY_COUNCIL.md`
19. `sheets/DEPLOY_RUNBOOK.md`
20. `sheets/DISPATCH_LANE.md`
21. `sheets/FM16_FOLDIN_SHEET_Q10.md`
22. `sheets/GATE_A_REVIEW_SHEET.md`
23. `sheets/GATE_B_CHECKLIST.md`
24. `sheets/HOLDS_LANE_SENTENCES_FOR_RATIFICATION.md`
25. `sheets/MEASURES_SHEET_Q14.md`
26. `sheets/PAGE_LANE.md`
27. `sheets/Q2_CONSEQUENCES_BRIEF.md`
28. `sheets/README.md`
29. `sheets/ROAD_WALK_HANDOFF_2026-08-29.md`
30. `sheets/SEND_RAIL_REGISTRATIONS.md`
31. `sheets/SENTENCES_FOR_RATIFICATION_2026-08-29.md`
32. `sheets/SESSION_CONTINUITY_LAW_FOR_RATIFICATION.md`
33. `sheets/SITTING1_RIDER_SEED_PENDING.md`
34. `sheets/THE_CONNECTION_TEST_FOR_RATIFICATION.md`
35. `sheets/THE_HOUR_COUNCIL.md`
36. `sheets/THE_ROAD_SITTINGS.md`
37. `sheets/THE_RULING_SITTING.md`
38. `sheets/THE_STOP_COUNCIL.md`
39. `sheets/TRANCHE_2_REVIEW_SHEET.md`
40. `sheets/VAULT_51_ALIGNMENT_CANDIDATE.md`
41. `sheets/VAULT_CURES_SHEET_Q12.md`
42. `sheets/VERIFIER_PUBLICATION.md`
43. `sheets/WORDS_SHEET_Q9_Q16.md`

The additional tracked/present `exchange/sealed-lane/MANIFEST.sha256` is excluded by its suffix. It is not a44th consumed wall-class file and needs no scanner consumption grant on this evidence. No tracked path matched the known DOSSIER, .env or crucible/ANSWERS names. This bounded intersection is not an exhaustive discovery of every possible private/prohibited source.

## Reading52: distinct original and landed counterpart

Root supplied the original locator solely from allowed composite metadata:
`P/doors/l8-GUARD-REPINS-BYPASS-DOOR-4725/REPORT.md`, historically30302 bytes/SHA256 `82f76dbf57c7f20d3ef8a876c0d30767749981df13048f0c1e6dc297b9f4a736`, excluded source lines213–214. Those historical identity facts are root-supplied metadata, not a new read/hash receipt. The original is present in C, absent and untracked in the candidate, so this candidate scanner does not consume that source path.

Names-only candidate lookup identifies the already-landed `evidence/doors/r16-part8-2026-09-30/BYPASS-4725.md`: tracked, present and scanner-consumed. No contents or hashes of either file were inspected. Their byte correspondence, transformations and location/presence of the originally excluded material are explicitly UNVERIFIED. Include this exact named counterpart as a separate44th consumed path in the conservative bounded request; do not infer the historical original hold disappeared merely because the counterpart is public.

## Conditional disposition and minimal release

The requested combined local pii-lint selection and whole unchanged shard/gate execution are NOT READY under the retained holds. Q37's five named source releases do not silently release these intersections.

Credible FIRST recommendation: authorize the unchanged automated checks to consume only the exact already tracked public bytes at the43 paths and the named landed counterpart above, solely in the approved DL1 candidate/local and unchanged CI gate. Require clean index/working-tree agreement at runtime, path/class/count-only disclosure from these scans, and withholding/review of unexpected diagnostics before publication. Grant no manual semantic reading, content copying, private/vault/transcript access, rewrite, hold-source lookup, new identity discovery or unrelated execution. The excluded .sha256 stays outside this scanner grant.

Credible second option: retain these holds and leave the affected whole command/CI gate stopped. Do not delete/hide inputs, narrow selection, substitute a reader or treat skip as pass. Independently qualified safe DL1 commands may proceed through a separate explicit dispatch.

No tests, imports, database/container/socket/provider/network action or held bytes were executed/read. This annex itself is the only new authorized write. Qualification of safe commands and fixture custody continues separately; no overall candidate acceptance follows.

## A1 — Unchanged CI publication correction

This corrects the conditional-publication advice above without changing its original bytes or path inventory. Local controlled capture can withhold unexpected diagnostics before record/chat publication. **Unchanged CI cannot enforce that review before publication.**

Actual runner source: statespec_shards.py527–528 prints the last25 raw child stdout+stderr lines on failure; run_evals.py286–288 prints the last15 raw outer stdout+stderr lines; workflow108 runs the outer command directly in Actions console. No sanitizer/private artifact review barrier was found in this exact output path. Ordinary unittest traceback/error messages and checker Python source context can therefore enter public failure tails before any review. Normal scanner mismatch assertions still withhold matched values.

The viable unchanged-gate FIRST option must expressly disclose and authorize that existing bounded failure-tail exposure alongside the exact named public-source automated consumption. A universal path/class/count-only guarantee is not established. If guaranteed sanitized CI diagnostics are required, the affected gate stays held pending a separately authorized finite diagnostic control; no existing control or unchanged-gate compliance may be claimed. No held bytes were read or hashed to make this correction.
