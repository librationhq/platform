Saved verbatim by Codex at 2026-10-17T03:28:16+0530; original body SHA256 63430a8750e20ea019030ad3138ce41e1d1d00251891e7fca6cbd2a0adb928ab; this header is outside that body.

5264 verdict: REFUSE the exact 5261 specification/unsigned packet as the basis for the next independent verifier implementation. Two P1 arithmetic gaps permit contradictions derivable entirely from exposed counters; one P2 policy vector does not isolate its named failure. These need a narrow contract/vector supplement and independent recheck. No concealed-policy choice is required.

T2, off-cliff; fresh independent, report-only STATIC review. I made none of 5261, the adopted design or the prototype. Root remains sole runtime executor at STOP. W denotes /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16. Only new W/5264 outputs were written. This complete response equals saved FINAL-TEXT.md.

F1 — P1: use the executed safety union in the repetition upper bound.

RECIPIENT-CONTRACT.md §4, line59 permits safety executions X up to (R-1)*S+I, where S is planned safety size and I is executed-in-all size. That bound is valid but insufficient when the executed-any union U is smaller than S. The necessary bound is X <= (R-1)*U+I: each of the U-I executed nonintersection cases occurs in at most R-1 runs, while each intersection case occurs R times.

Exact unsigned artifacts safety-control.json and safety-impossible.json retain e1's authenticated profile/planned fields. Both have R=3, D=S=2, one executed passing positive case per run, three total executions, global distinct=1, safety executed_any=1, no complete run and no complete/passing zero-tag run. Primary/language/share/tag/pair counters consistently describe that partial execution. The control has executed_all=1 and is realizable by executing the same positive case in every run. The mutant changes ONLY executed_all from1 to0.

The mutant satisfies the stated lower bound 1+2*0<=3 and stated upper bound 3<=2*2+0, every per-run safety execution bound, the global-union bounds and the remaining stated stratum conditions. But its necessary upper bound is 3<=2*1+0, which is false. Three executions drawn from a union of one case require that case in all three runs. This is an exposed arithmetic contradiction, not an attempt to infer a private roster.

Minimal cure: add X <= (R-1)*U+I and the necessary per-run safety-count <=U constraints to the contract; retain the weaker planned-roster bound if useful. Add the exact partial control/mutant as causal unsigned vectors. No membership disclosure or new algorithm helper is needed.

F2 — P1: connect pair and grading margins to the exposed executed population.

RECIPIENT-CONTRACT.md §4, lines55–59 constrains pair margins relative to required obligations and to each other, but never to the number of executed cases. zero-execution-control.json is an otherwise ordinary incomplete e1 terminal with every execution, grade, share and safety execution counter zero; required pair count stays1 in each run. pair-impossible.json changes ONLY slot1's six pair execution/pass marginals from0 to1. All specified pair Fréchet, monotonic-intersection and passed<=executed checks hold. It claims a fully executed and passed distinct ordered pair while that run executed zero cases.

There is a second omission in the same population linkage: tag-impossible.json changes ONLY e1 slot1 TEST-adjudicated executed/passed from2 to1, leaving failed=0. That tag's planned count and the run's planned/executed counts are all2. Grade passed+failed=executed and every stated upper bound hold; all safety/zero-tag rules remain unchanged. Nevertheless a tag containing the entire two-case plan cannot lose one member when the entire run executed. Frozen contracts.py computes grading membership intersected with the one common executed set; basis.py requires pair endpoints to be different planned cases. Both contradictions follow from those meanings without exposing identities.

Minimal cure: require each grading row's missing planned members to fit in the run's unexecuted members: tag_planned-tag_executed <= run_planned-run_executed. Add necessary ordered-pair population bounds, including both_executed <= min(required,E_r*(E_r-1)) and positive/near-miss executed margins <= min(required,E_r*(D_r-1)); passed marginals already cannot exceed their executed margins. At minimum zero execution must force every pair execution/pass margin zero. Preserve legal pair sharing; do not substitute required<=near_miss_case_count or disjoint-pair rules. Freeze causal controls/mutants for these exposed boundaries before implementation.

These two findings would change whether an unsigned receipt earns public_arithmetic_verified=1 and, after a genuine signature, whether current authorization can succeed. I did not execute a validator and do not claim observed implementation acceptance. The evidence is that the explicit normative inequalities leave these contradictions admissible. The limited private-identity assurance disclaimer does not remove arithmetic relations already forced by the public counts.

F3 — P2: isolate the clock-rollback vector.

VECTORS.json's clock-rollback context expects clock_rollback, but clock-rollback-expected.json sets now=2000000080 while both selected trust and snapshot have as_of=2000000090. It therefore violates as_of<=now as well as persisted greatest_verification_utc=2000000110, and also precedes profile release. The contract gives no within-stage precedence selecting clock_rollback over stale_snapshot. This is not a causal witness for the clock high-water check alone.

Minimal cure: set that context's now to2000000109. Trust/snapshot freshness, profile release and all other current intervals then hold while now remains below the persisted high-water110. Alternatively declare exact failure precedence, but the isolated timestamp is simpler. This is a static vector correction; no failed runtime is claimed.

What is sound within the inspected scope:

The public packet keeps frozen v2 wire keys, exact request-byte hashing and the noncanonical-request exception. It closes vocabularies/types/caps, requires zero language rows, preserves overlapping tags and shared pair obligations, and keeps acceptance not_assessed. Profile/rules/provenance pins are externally authenticated inputs rather than selfhash authority. First use requires current independent expected pins/minimum generations/time; cumulative revocations and same-generation equivocation checks are explicit. Historical authenticity and current authorization are distinct. These metadata and assurance choices are PUBLIC TEST only; concealed assurance/disclosure/reuse remain founder-reserved.

All102 manifest entries matched exact byte lengths and SHA256 values. The78 indexed literal documents and12 policy contexts were inspected through full baseline objects and complete structural/byte differences. All three e1/e2/e3 preimages match domain ASCII + one NUL +32 decoded profile-digest bytes + exact canonical unsigned terminal. All eight framing binary/hex pairs agree; the five indexed framing cases have the stated changes. These are byte/arithmetical inspections, not102,78,12 or5 tests/passes. The manifest excludes itself; the forward profile/trust/expected/framing pin dependencies do not create a selfhash trust grant or cycle.

The absence of actual DER and genuine signed-positive receipt/refusal vectors is honestly deferred, not a fabricated pass or a blocker by itself. Exact TEST-key/OpenSSL qualification, valid signed baselines and causal crypto mutations remain prerequisites before runtime claims. Runner25/outer instrument and17 audit-method qualification remain root-owned UNRUN prerequisites here. Fixture observation/assertion/control registration, coordinator/store/export/signer/front door and independent verifier remain owed. Aggregate checks cannot establish private unions/pair identity/safety identity, provenance origin, independent controls, production scorer parity, real isolation/custody/provider trust, physical UTC or storage antirollback. No product/platform acceptance follows.

Read scope: full frozen MAIN door, Vision, AGENTS and Codex adapter; Card/declaration and constitution lines1–160; R311 section; complete local authorization,5203 PLAN/staged authorization,5234 design,5248 amendment and5251 report; full frozen contracts.py/basis.py; complete5261 contract/example/maker report/vector index/read-pins/deferred/provenance/manifest and every finite indexed literal/framing artifact. READ-PINS.json records measured hashes and extents. No session instrument or embedded pointer expansion occurred; no full doctrine/vault reading is claimed.

Observed pin output:

`CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"`

VISION_SHA256: `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`

MAIN tip: `9bcf98d6 codex-records-founder-rulings-2026-10-16`. THE LAWS remain binding.

Measured subject SHA256 values:

- BRIEF_5264: `9b5291cec4fd4edc6658bcf4b16f6f5b7d7626f9581e06add76a2206bef7edfc`
- RECIPIENT_CONTRACT: `01cc9825961999148d96a0a99e312a92991fd03d49401bd9aa94abc4f48e5d29`
- PUBLIC_EXAMPLE: `df3d843b76d2fdc2c7b2fa859e8739615cf97a8e9cb221d2d1231f55b4d5b737`
- VECTORS: `5926825d56586e20a81b6720d61804bca3ea1203caf0c8d6a944580ba358c985`
- MAKER_FULL_REPORT: `674c386a6cc30791952a389859402474ef4822e6bec7e1d460a8326e0f8f9f02`
- MAKER_MANIFEST: `a3ce304bc3fd8b2a285dc30899c3f3fc63c399f00e0376385b2613b9d83379e9`
- DEFERRED_RUNTIME: `98ba6820206317b302ff3b15b37d211a6a15a6f360466287429c81b353b76705`

New review artifacts: FINAL-TEXT.md, READ-PINS.json, COUNTEREXAMPLES.json, safety-control.json, safety-impossible.json, zero-execution-control.json, pair-impossible.json, tag-impossible.json and ARTIFACT-HASHES.json under W/5264 only. The artifact manifest hashes the other eight new outputs and excludes itself and the preexisting brief. Counterexamples are unsigned static documents, with no signature placeholders, new trust grant or claimed verifier result.

No target import, compilation/test/helper, SQL, cryptography/signing, runtime fixture, signal/process/resource probe, network/provider/dependency/account/spend/host change, commit/publication, protected/hidden/environment material or subdelegation occurred. Only standard-library text/JSON/hash/finite arithmetic and local finite Git metadata were used. A mistaken first authorization path and first preimage-directory lookup were corrected; neither changed any file or established a failure of the packet.

Next concrete action: root assigns a narrow append-only contract/vector cure for F1/F2 and the F3 context, then an independent checker rechecks that exact supplement. Do not begin verifier implementation against the present arithmetic rules. No founder policy reopening is needed for these counter identities.

Recorded stop: independent static review complete; exact packet refused for the stated bounded implementation handoff. No runtime, concealed access, mechanism replacement, paid fire, publication or next firing is armed by this report.
