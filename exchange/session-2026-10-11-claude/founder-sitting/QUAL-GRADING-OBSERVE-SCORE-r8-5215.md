# Qualifier5215 round8 complete return

Private preservation 2026-10-16T23:04:03.093809+05:30. Source SHA256 5af556a7a0e65d261c78fc90d5aa6fec9114e67d95813866783c1438fda0f7ad. Full verbatim report follows; supplied-projection component only.

Independent qualifier 5215, round 8: **PASS for the bounded public supplied-projection observation/scoring component at `0513a8af63e7f18da6385b4a8493686253ff83bc`.** The final 55 methods passed. Five intermediate baseline methods newly reproduced their charged failures; the seven original baseline methods had already reproduced their charged failures in round7 and were not repeated. This is T2, off-cliff, independent component qualification only. Platform acceptance remains `not_assessed`; whole-prototype completion, production parity and real-host trust are not established.

Round8 brief SHA256 `0f7c2b415645347b8f3988d93334545d79bd1c329ccda1136cf4d1cf0eca565b` and root reconsideration SHA256 `f19c95183bef1b7f3d465fd18d5db69b0b196c97cd7f6ed46b6b917d5ad26075` matched and were read whole. Static preparation verified the unchanged command plan `135d7bcb4c29eeb7d41f598fd58b0aa301fab22480fc91feab0830ea1290fa72`, composition manifest `e6bea7c961114b8ca960154e12c9ba22c1b7a75dbe530848eba64c921d2a8785` and capture driver `a2fe377c2916c3c86d2c6202d87e043af3bc2f2874b4e7f6cd1a9ffa640fe114`. All 16 remaining positive export files matched their recorded hashes, and all 18 remaining capture destinations were absent before runtime. No source, test, fixture, plan or driver changed or was reexported.

Root transferred the sole runtime interval at `2026-10-16T22:59:46.294453+05:30`. The prior round7 denial remains intact. The fresh approval request named that denial, the original expectation of seven causal failures, and root's verification of seven charged failing methods/nine failure records/zero errors/no timeout. Approval was granted for the same baseline2 quiet command through the same managed escalation route. No alternate execution path or permission bypass was used.

Before each newly executed test invocation, fresh quiet used helper SHA256 `5cf5e383e20933dc0c43f417d1f9dd07e8e61c4cf145898cd3a1294e5b617641`, exited zero, and reported zero oracle processes and no admitted captures younger than 180 seconds. Separate immediate uptime measured load1 `6.28` before baseline2 and `6.37` before final, both within the ceiling of 8. Exact argv, cwd, explicit positive PYTHONPATH, UTC/IST start/end, source identity, stdout/stderr hashes, exit and timeout are preserved in the original planned capture locations.

Results, with method counts separate from failure-record counts:

| Invocation | Interval | Methods executed | Distinct failing methods | Failure records | Errors | Exit |
|---|---|---:|---:|---:|---:|---:|
| Original f35 baseline | Previously measured round7 | 7 | 7 | 9: seven method-level plus two schema subtests | 0 | 1 |
| Intermediate c74 baseline | Newly measured round8 | 5 | 5 | 5 method-level; zero subtests | 0 | 1 |
| Final 0513 component | Newly measured round8 | 55: sixteen observation plus thirty-nine scoring | 0 | 0 | 0 | 0 |

No invocation timed out. No baseline1 or previously qualified 30-contract test was repeated. Across the registered three-invocation component sequence there are 67 method executions, consisting of 12 baseline executions and 55 final executions; those 12 baseline methods are among the final 55, not additional distinct final coverage.

The intermediate baseline failures are causal. Observation root reinitialization and root deletion each failed because the required immutable-public-observation TypeError was not raised. Both hostile object and str-subclass field methods reached the supplied equality callback at baseline2/grading/score.py:80 instead of fixed ScoreError rejection. The scorer snapshot method failed because nested reinitialization did not raise TypeError. All five were assertion/callback failures at the charged boundary, with no import/setup error. Early failure stopped later vectors in those baseline methods; those later branches are not claimed reproduced.

Baseline2's test ran from `23:00:14.081047` to `23:00:14.169488+05:30`; unittest reported five tests in 0.004 seconds. Final ran from `23:00:31.899372` to `23:00:32.049116+05:30`; unittest reported 55 tests in 0.039 seconds and OK. Both used the unchanged planned `python3 -P -B -m unittest -v` argv, the owned round7 capture cwd, and PYTHONPATH pointing only to the corresponding positive export. Final invoked exactly `tests.test_observe` and `tests.test_score`. The full final output was read, including the source-conflict regression: its test passes by requiring the component result to remain `not_established`, with separately retained production/harness outcomes and no failed check. The underlying policy conflict is not resolved or converted into a pass.

The three compositions remain explicit eight-path exports, originally obtained by `git show COMMIT:path`. Final uses 0513 throughout; intermediate replaces only grading/observe.py and grading/score.py with c74; original replaces only those two modules with f35. Tests, fixtures and initializers are identical final bytes across all compositions. These source pins bind the final eight paths:

| Final path | SHA256 |
|---|---|
| grading/__init__.py | e2f8b3a56b9591f3a91d288a68612b082eb9f93a5db0c31ddf7175c8a125409e |
| grading/observe.py | 7e76eeb5c66177bead8d5c6a7449a8ce1e3bd158684da7b54572a5acd33567e7 |
| grading/score.py | 54d96ef0990ea9ef1583152cd123a71bc5ca87793953dbe8665344bd04b30d62 |
| tests/__init__.py | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| tests/test_observe.py | 4118441b9202acd0e4573a91e2e9344b58dcc16c4c2782144b8bcf3180f96cc1 |
| tests/test_score.py | 1a9f75e43353f804df239f232d058d52a4b7ea508aadabba3d1ee53e52fe024e |
| fixtures/public_observation_gated.json | a494670919e6a5fd8a7257fee7348c208a7e2b5fe5906beb1122f611c2210207 |
| fixtures/public_expectation_gated.json | 4a4b5079069b66d0f215ff79315ba610e57f542b095b897bb54614dbdf123570 |

Intermediate observe/score pins are `cbfab65373d004c39b90862c68c47d8e5b5628df08cc917ea2647f8db0e38cf2` and `cf10ed614e64fb347d198c62e5b8e2d279cdabebec3a144e5894fb0da6097da9`. Original observe/score pins are `9aab552fce1f641f408757d6416f35e230b3be709e45dfbd095bcf6f686718b3` and `603e7ea86213bc6f89183bb49cf0b2da7a63f5abbe6d3132c01604ffab4010d1`. The composition manifest also binds exact commit and Git blob identities.

All original round7 artifact hashes and byte sizes were reverified unchanged after the two remaining invocations, including the refusal, baseline1 evidence and old report. The round7 manifest was not rewritten. New raw files occupy only the previously absent, originally planned baseline2/final capture destinations. No captured record was replaced.

The new report directory is `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5215/round8`. RAW-INDEX.json SHA256 is `a792b34a612aa979bdb004020e8ca3f96ea80fe127a045f41310873ce7751f1e`; it binds nine command records and their 27 files, explicitly distinguishing the three prior round7 commands from six new round8 commands. REPORT.json SHA256 is `e6c0fd527ed55d48be6234df2a614a1a506e322f01e6ac92f2911c5ba195d0b0`. FINAL-TEXT.md is this exact complete response. STATIC-READINESS.json and ARTIFACT-MANIFEST.json preserve the remaining integrity and provenance details. Original raw captures and the prior refusal remain under the adjacent round7 directory.

Sole runtime ownership was released immediately at `2026-10-16T17:30:34+00:00` / `2026-10-16T23:00:34+05:30`, after the final owned subprocess completed. No owned process, session, background resource or cleanup obligation survives. No unrelated process inspection followed release.

No component source construction/correction, production/canon mutation, hidden case/storage access, provider/network call, spend, installation, Docker, host-setting change, publication or real-use action occurred. Production origin/collector/custody, prompt-response binding, complete consumer/composer/rich-confusion and list-floor mappings, trusted contracts integration, signing/release and real-host qualification remain unresolved. Generic public list-primitive tests do not qualify their unmapped production floors.

Recorded stop: the planned public component sequence is complete, with both baseline causal REDs preserved and final55 green. Root may use this bounded component evidence for its next adjudication. No concealed, paid, production or broader prototype firing is armed by this report.
