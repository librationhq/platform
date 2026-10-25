# Verbatim private report carry 6181

Source: /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/6181/FINAL.md
Source bytes: 15831
SHA256: 4e4795c79a0b2e7518fe36df2508022ace40572f4c389943430f43e1120cae23
Body unchanged. Bounded report only; no new execution or acceptance authority.

---

# 6181 independent static validation-cost investigation

T2 OFF-CLIFF PRIVATE STATIC; report only. Investigation complete. No implementation, execution, permission, original-actual acceptance or program admission is issued. Exact6154 Node replacement remains FAILED/SPENT, dependent JavaScript HELD_UNATTEMPTED, whole goal ACTIVE/UNFINISHED; prior6130/5964/5941/6013 holds remain unchanged.

The exact source contains substantial repeated prior-program validation. This is a supported engineering cause candidate for the freshness failure, not a measured attribution of elapsed time. The smallest coherent prospective correction is an explicit, bounded validation DAG shared within each required validation boundary, with fresh full content checks at mutation-sensitive boundaries. A general process-lifetime/path-only cache is not justified.

## Input and method boundary

BRIEF SHA256 `c5faae9b616df7fee8a337372cbbf566176301601974c49b31d502277482c17b` and ADMITTED-SOURCE SHA256 `b89a5f4e2b3dc2bdace41604b0b5537442267414b7110a4847b51e982cc73207` matched the dispatch. All134 exact admitted bodies, total1,165,109bytes, matched their listed byte counts and SHA256. This establishes input identity, not semantic acceptance or source/runtime attestation. See INPUT-CHECKS.json.

Analysis used exact body reads, JSON decoding, nonexecuting Python AST inspection and arithmetic. No target import/eval/compile/discovery/test/profile/runtime/process inspection, native log access, transitive referenced-body access, SQL/DB/network/provider/session helper, candidate/lifetime/store mutation, cleanup or retry occurred. Own6181 reports are the only writes. No children were spawned. No memory or protected/vault content was read.

Semantically examined source: capture_js.py, staged_records.py, js_evidence_bridge.py, read_payload.py; binding metadata; COMMAND-PLAN, CANDIDATE-STATE and RECORD-REQUIREMENTS; saved6175 nested-command events/failed root-read packet. Other admitted bodies were identity checked, not all semantically reviewed. Initial `REGISTRATION.md` administrative filename assumption returned ENOENT; root supplied the exact existing `REGISTRATION.json`, read without scanning. No target retry or clock reset. Its original registration is01:02:38.958118UTC, mandatory stop01:27:38.958118UTC and hard stop01:32:38.958118UTC on2026-10-24.

## Saved timing facts and limits

Saved6175 PHASE-B-ORIGINALS/NESTED-COMMAND-{1..5}.json preserve native event durations6.485566416,8.306551209,11.308222083,17.839359667,19.463982917seconds for claim, quiet, finish-quiet, load and failed finish-load. Saved tool wall times are respectively6.485583916,8.306571834,11.308246833,17.839380375,19.464001417seconds. These are distinct retained measurements; this investigation did not measure a new run or authenticate native originals.

The saved load terminal ended at epoch1792803412.9085069. Failed finish-load native event began at1792803414.966 and ended at1792803434.431: load age about2.057493210seconds at its start and21.522493124seconds at its terminal. The strict guard's exact sampled `now` was not recorded. The preserved failure is `load freshness/order refusal`; source places that guard in preflight(finite), after validation, and before finite selection/publication. The record says finite request/child, finite cell/selection and COMPLETE marker absent. These remain saved evidence claims pending the separate actual review, not an admission here.

No per-validator wall/CPU/I/O counters exist in these admitted records. Native durations include interpreter startup, JSON/filesystem/hash/module work, publication/fsync, scheduling and other overhead. They cannot establish how many seconds authority validation alone consumed. The near-terminal guard failure is consistent with validation consuming the remaining freshness budget; the exact causal allocation and proposed improvement remain unmeasured.

## Source call graph and structural counts

References below are to exact6153/candidate source lines, not transitive target reads.

- capture_js.py122–138 verify_sources hashes40 source entries plus43 input entries, checks adoption/register, Node identity and authority. The manifest declares680,538source bytes and688,985input bytes; those inputs were not transitively opened by this investigation.
- staged_records.py436–461 authority hashes5 HISTORY plus175 SUCCESSOR_HISTORY entries:180 distinct paths/1,872,141expected bytes per completed call. It additionally hashes three permission originals/review, CONTRACT, PERMISSION-AUTHENTICATION and ROOT-AUTHORITY:186file_id hashes/1,940,994expected bytes total. Additional JSON reads and in-memory submitted-input hashing are outside those totals.
- capture_js.py140–162 prior_admission validates every earlier program's three completed packets/root reads, then its two_phase_actuals and admission. A completed packet reconstructs its selection, which reconstructs claim_record and staged selection_b.
- capture_js.py198–277 validate_packet calls authority, completed_prior_evidence and select; completed_prior_evidence repeats prior_admission and all earlier stages. select→conditional_selection→claim_record→triplet_selection→selection_b repeats staged admissions. These dependencies decrease stage or obligation index, so they terminate, but repeatedly visit the same evidence DAG.
- staged_records.py463–553 selection_a calls authority and prior_admission; admission_a calls selection_a plus authority and original checks; selection_b calls admission_a, selection_a and authority. two_phase_actuals606–621 calls selection_b plus admission_a and complete staged payload originals. Its full provenance checks cannot be replaced by an unverified admission digest.
- js_evidence_bridge.py finish independently calls validate_packet, then complete_previous on that same stage, then preflight for the next stage. The second call redoes the packet validator rather than only checking the just-published conditional-read. preflight samples current time after all this expansion.

Let P_o count authority validations expanded by one prior_admission at obligation index o, with route=0, Node=1, JS=2. Authority counts are not elapsed times:

`selection_a=1+P_o; admission_a=2+P_o; selection_b=4+2P_o; claim_record=5+2P_o`.

`V_s=6+3P_o+sum(V_t for earlier t)` for validate_packet/complete_previous, so quiet/load/finite counts are `(6+3P_o)*(1,2,4)`.

`two_phase_actuals=6+3P_o`. Thus `P_0=0`, `P_o=sum(48+24P_j for j<o)`, giving P_1=48 and P_2=1,248. Equivalently P_o=25P_(o-1)+48. This is exponential amplification if the same pattern were extended to more programs; the actual closed source has exactly three. Within a three-stage program, earlier-stage checks multiply1/2/4.

| Validation/operation | Route | Node | JS, prospective |
|---|---:|---:|---:|
| prior_admission |0|48|1,248|
| validate quiet packet |6|150|3,750|
| validate load packet |12|300|7,500|
| validate finite packet |24|600|15,000|
| claim bridge, complete |15|399|9,999|
| quiet wrapper, complete |18|498|12,498|
| finish-quiet, complete |29|701|17,501|
| load wrapper, complete |42|1,098|27,498|
| finish-load prefix through freshness guard |48|1,200|30,000|
| finish-load, if complete |53|1,301|32,501|
| finite wrapper, if complete |90|2,298|57,498|
| finish-finite, if complete |54|1,302|32,502|

These are successful-prefix static function expansions, assuming required predicates succeed until the specified stop. They exclude interpreter/import internals and many other reads/hashes. They do not assert observed function counters or safety of any cache. See STATIC-COST.json for formulas.

For the specific Node finish-load path before the recorded guard: verify_sources1 +claim_record101 +validate_packet(load)300 +complete_previous(load)300 +preflight(finite)498 =1,200 authority calls. This includes24 complete traversals of prior route admission,168 prior-route packet validations and7 current-Node packet validations. The historical loops alone imply216,000 file-hash occurrences and2,246,569,200expected bytes; all186file_id identities inside authority imply223,200hash occurrences/2,329,192,800expected bytes. These are source-derived counts conditional on that exact reached path, not a filesystem trace or measured disk traffic. OS caching does not remove function/open/hash work and does not prove its duration.

## First engineering recommendation: bounded validation DAG

Prospective scope: capture_js.py, staged_records.py and js_evidence_bridge.py, plus corresponding fictional tests/matrices, exact source binding/adoption and permission artifacts. Keep the same serial operations, closed request inventory, immutable original evidence, sole5504 child custody, external manual Phase A/B choices and actual review. No new runner or process-control path.

Make semantic validation explicit and topological. One context validates source/adoption/authority/history, required prior-program actuals, earlier completed packets, staged originals and selection joins once per required boundary. Pass validated values to dependent checks instead of rebuilding earlier admissions through claim_record→selection_b→selection_a. A finish can publish the expected conditional-read from the fully validated packet, then check the exclusively published conditional-read against that value without recursively running validate_packet again. Reuse must cover the full authenticated dependency closure, not just a caller's digest or a successful Boolean.

This is a proposal, not a cache-safety finding. Define and prove the validation epoch before implementing reuse. At each required mutation-sensitive boundary, freshly read/hash the exact unique dependency bytes and validate path/alias/partial rules; parse and compare those same captured buffers. Reused semantic proof must be keyed by complete content identities, source/policy/B/A/obligation and boundary, with no cross-invocation or cross-boundary reuse by default. A size/mtime/inode match alone is insufficient. Held buffers are not a global filesystem lock. Required rechecks and a final content fence must catch mutation since prior validation; using a held buffer must not silently substitute for a contract requiring the current pathname's bytes.

Preserve separate boundaries before trusted module loading, before exclusive claim/selection, after newly published actual/conditional-read evidence, immediately before final child entry, and after child custody returns. Source/native/authority checks, STOP/occupancy/one-use checks and raw finalization remain at the required boundaries. Rebuild/invalidate after publication or any mutation; no stale proof may authorize a new operation. The existing trusted Python hash-then-import seam must remain disclosed, not renamed same-buffer attestation. Current-time quiet/load validation stays strict at next selection and final entry; never memoize `now`, reset terminal times or reapply ENTRY freshness to completed-packet identity validation. An early expiry check may fail faster but cannot replace either final freshness check.

Tradeoff: this directly removes combinatorial traversal with little operative schema expansion, but the context/fence invalidation contract is security-relevant and requires adversarial review. An incomplete invalidation scheme is worse than slow correct validation.

## Second engineering recommendation: explicit flattened admission closure

If a scoped DAG cannot be kept understandable, a broader revision can make each bounded prior admission carry a complete, versioned closure of exact source, authority/history, original-evidence and review identities. A topological verifier rechecks every closure leaf at the required boundaries and verifies the full joins once; it does not recursively reconstruct the admission through program selections. Root's genuine actual-read and independent judgment remain required and distinct from mechanical closure checks.

Tradeoff: this makes dependencies auditable and avoids repeated semantic expansion across separate tools, but introduces a new evidence schema, closure completeness obligations, policy-version binding and admission trust surface. It needs broader source/authority qualification. A persisted receipt or content-addressed cache alone is not sufficient: current leaf content and mutation-sensitive facts must still be freshly established. No admission may erase originals/history, treat a local signature as human authority, or grant another attempt. Prefer the first approach unless this broader schema materially simplifies the proof.

## Causal verification and prospective qualification required

1. Independently inspect the exact proposed source and invalidation contract, including ordinary and bypass review, before source adoption. Original requirements remain: source/history/authority, exact actual origin and complete enclosing/nested originals, root read plus distinct independent actual judgment, session/owner continuity, one-use/STOP/occupancy and sole5504 custody.
2. Under a separately authorized fictional qualification, instrument deterministic read/hash and validator counters per operation/boundary. Demonstrate expected current multiplicities and bounded unique-node traversal after the change. Attribute CPU/wall/I/O with explicit instrumentation rather than interpreting total tool time. No target execution is authorized by this report.
3. Causally inject changed source/adoption/register/permission, each history class, prior packet/raw/transcript/selection, staged A/B originals/review/admission, claim/STOP/partial/alias, session/owner and late publication at every boundary. Replacements with same size or restored timestamps, changes during a read and changes after a semantic proof must refuse at the required fence. Missing/extra/truncated/unknown originals and externally unreviewed records must still refuse. Test that context cannot cross boundary/B/A/obligation/policy or survive mutation. No second cleanup/reap/signal owner may appear.
4. Use explicit fictional clock controls for just-below/equal/above180seconds quiet,20seconds load, order/nonfinite failures and final-entry expiry after an earlier passing check. Preserve load<=8,30second cooperative child budget and35second observed soft wrapper limit, unchanged poll/approval/inventory limits and no hard-preemption claim. Mutations and expiry must prevent selection/child entry; no stale proof may make them pass.
5. Future controlled timing must separate source/history validation, packet/staged validation, file/hash/template/module work, publication, tool latency and scheduling. Verify both finish-load-to-selection and subsequent finite wrapper-to-final-entry budgets; fixing finish-load alone does not establish final entry freshness or future fit. Repeated independent authorized fictional observations can establish variability/headroom, never a general20second guarantee.
6. A changed source revision needs its exact new source qualification and exact founder permission before live use. Root must resolve which new source-bound attempt is permissible and ask a concrete question naming the new scope/requests/custody/limits/consumption. Existing spent Node attempt cannot be retried, recut, relabeled or reset. Dependent JS's stopped, unattempted state does not grant changed-source carry-forward. Do not infer a new lifetime/namespace or new authority from this report. Preserve all failed records; no automatic next program. Full live original review remains separately owed after any future authorized execution.

No proposed correction is implemented or qualified. The recommendation is engineering judgment within this static investigation only. Explicit STOP; root owns disposition, any source preparation/review and any exact new-permission question.
