# Private save - independent5216 round4 final text verbatim below.

Independent reviewer 5216, round four — T2, off-cliff, static-only.

Clear this focused correction for qualified execution. R3-1 is closed on the reviewed source. I established no new material defect within the seven-minute interval-order recheck. This is source-only clearance, not AC5 acceptance, test success or integration approval.

Identity

The registered brief matched SHA256 d0c0f6b1c8cd27d0c16eb47399cc4e3a89c5d989a7ecedc995da361b91918905. Report, manifest, focused patch, instrument, tests and fixture matched every supplied pin. The reviewed instrument is 835df4c59db61a17ef80d1dcf21d766c9913ef3263d7cc84eaae3259d8e1b85e; tests are 2a0706d6c01bbc0cb814120c995cf7b82d4b64beb05e96c081046fccdd4102da. The fixture remains b4b704484903aee7b0ce60fc6a82993af33da4776cc8cc04cdac9c0e6f86ff41 and compares byte-identical to round three.

R3-1 disposition

In candidate/evals/ac5_campaign.py, _ownership260's comparator around lines 845–864 now uses interval extremes rather than nominal timestamp direction. A read is earlier only when its upper bound is strictly below the selected lower bound. A later read requires strict separation in the opposite direction. Equal, touching and overlapping conflicting intervals emit "setup peer conflicting state order unproved". This covers the exact equal-time witness and reversed nominal ordering with overlapping uncertainty without inventing sequence from IDs or ledger position.

A proved later read before Q still invalidates the older selection; a proved later interval intersecting Q remains unmeasured. A later read wholly after Q does not rewrite the earlier observation. Equal/overlapping equivalent readbacks support the same observed ranking facts without requiring an invented order. The compared fields are precisely the priority/rank/card-birth/degradation/refusal facts joined to that peer frame. Selected owner/source/provider and refusal-cause checks remain separate and intact.

The exact source diff changes only this comparator. Actual-consumer accounting, snapshot and call identity checks, routed-health chronology, global inversion rejection, actual-DAG/U5 checks and unconditional NOT_READY remain unchanged by this cut. No regression in the previously reviewed fixes was established here.

Tests and causal qualification

I read all six added tests and their focused helper. Four negatives assert the specific new ambiguity reason for equal timestamps, reversed overlap, forward overlap and an exact binary-fraction touching boundary. The forward-overlap test also rejects the old nominal-time supersession explanation. Two positives retain lawful disjoint uncertain transitions and equal equivalent readbacks.

The new mutations use round-three-compatible helpers and the unchanged _ownership260 signature. The focused ownership tests intentionally exclude final population/orphan grading, so an unrelated RED cannot supply their detector assertion. The equal-time full-run witness retains the original counterexample. These are source predictions only; none ran in this review.

A byte comparison confirmed the entire previous test/helper region through line 918 is unchanged, preserving all forty prior pure test bodies and helpers as well as inherited tests. Six added tests bring the authored pure total to forty-six. All remain UNRUN here.

The next assigned runtime hand should run the four new negative assertions against exact round three, retain their specific failing assertions, then run all six against exact round four. Keep the two lawful positives distinct from causal reds and run the full forty-six-test pure class on the final reviewed source. Preserve failures and source/config identities. A helper/API incompatibility or generic RED must not be counted as the intended detector's red.

Limits and recorded stop

I read the report and manifest whole, focused patch whole, complete touched function, six new tests/helper and exact source differences. This was not a whole-product or whole-population semantic review. No project imports, helpers, tests, runtime, Docker, network, implementation edits, commits, publication or subagents were used. The only authored file is this requested durable report; previous reports remain preserved.

All260 executable semantic bindings and real protocol/admission/health/completion producers, native/usage integration, genuine full-raw/actionable operator Q and paging, calibrated receipt/commit clocks, whole-app resources/network/cadence and recovery/supplementary witnesses remain unfinished. No synthetic result proves timing, a complete counted run or three-run acceptance. NOT_READY remains mandatory and unconditional.

Current scope correction: root owns the sole runtime grant, presently unused. Maker references to 5215 are historical statements and grant no execution authority here.

Recorded stop: focused static recheck complete; qualified execution is the next separate assignment. No acceptance signature.
