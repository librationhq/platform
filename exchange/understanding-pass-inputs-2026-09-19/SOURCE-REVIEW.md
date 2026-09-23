# Captured understanding inputs — independent source/test review

T0/off-cliff review of prospective T2 code. I made neither candidate nor tests. I read both complete candidates, both patches, all eight test bodies and helpers, both SQL fixtures, README and preparation; I used source reads, hashes and stdlib AST only. No target import, SQL, provider, runtime or Git action occurred.

**Conclusion:** the finite eight-test packet is suitable as source-reviewed baseline material, subject to separate instrument readiness. One integration defect remains: controlled taxonomy unavailability does not use the capture API's typed refusal. Correct that narrow boundary before relying on it for retained-pass start handling. No runtime pass, current-action authority or landing approval is established here.

## Exact basis

| Artifact | SHA-256 |
|---|---|
| `candidate01/prompts.py` | `db96aa06944b1a3ec19d7688f47fe428d2503a7d0d0eef8717ee8429c9ed5822` |
| `candidate01/taxonomy.py` | `51f671e87dab13c2aa76560e7027c5409aeb8845721a8d6cd136a7b053dd8859` |
| `tests/test_pass_inputs.py` | `3d1caf9566366b9f86612158978059a4bcfbe9a1084f90408da2fa2e9993ab56` |
| `tests/PREPARATION.json` | `2ab201985083f415c5c178f0396ddb6c12e1c87c034fc3a3ce1f0c199f598fe5` |
| `tests/pre-version-fixture.sql` | `02da8bc439545d6462de9a11f9a8059c3128de0b8b0db5ffb3b90ff53120a80b` |
| `tests/fixture.sql` | `d82dbd8afbf9a37840a08d3869414e9d153f11e228d2e76e10258f507106f1e7` |

I independently rehashed all 164 manifest/reference occurrences, covering 157 distinct paths, without discrepancy. Materialization is the unchanged first 131 F010 SQL entries, the disclosed pre-version fixture, the existing case-access schema, then the new grants fixture: 134 entries, ordered digest `3b3f8fcb149227e8924259044b45d60c7e1597e5976de4ff0566c04ddeb15ca9`. The ten whole modules include three genuinely empty package files. The eight actual test names equal the declared inventory; the file has 67 assertion calls including helpers.

## Finding F1 — taxonomy failure bypasses the declared unavailable type

`candidate01/prompts.py:999` calls `load_release` directly. That loader raises plain `ValueError` for an absent/wrong-kind release, an empty release or a leaf-count overflow (`candidate01/taxonomy.py:77–100`). Other controlled incompleteness in capture raises `PassInputsUnavailable`. A caller catching the latter to record an unavailable new attempt will miss these legitimate input failures; broadening that caller to every `ValueError` would also misclassify unrelated defects. The current bounds test calls the loader directly and therefore cannot expose this mismatch.

Translate only the expected `ValueError` from this bounded loader call into the existing generic `PassInputsUnavailable`; preserve database exceptions as database exceptions. Keep the original loader contract for its legacy callers. Add actual capture-level missing/empty/overflow cases, and a real database-failure check if the successor claims exception discrimination. This is an ordinary interface correction, not a new policy choice.

## What the source establishes

The actual typed-owner check precedes admission; admission takes the source fence's UPDATE lock before card SHARE and subsequent source reads. The selected fence covers reports, receipts, report ancestry, cards, DEKs and tenant graph writers. The snapshot records the actual ordered reports, immutable birth origins, observed relationships, optional linked receipts and live version witnesses. It refuses incomplete origin/relationship/version evidence and a shredded associated DEK. Receipt linkage, when present, must match both report and original card. A direct report's null receipt remains null: these fixtures do not fabricate issued receipts or prove the positive receipt path.

`source_refs` is derived from the same report tuple that rendering consumes, in `(received_at, report_id)` order. Nested frozen, slotted objects contain immutable values, and their default repr does not expose words. Capture persists no new raw copy or digest. Constructors validate structure, not issuance: manufacturing a structurally valid object or possessing its random capture ID grants no authority. Report shield level and an empty DEK inventory are observations, not clearance or a complete copied-source assessment.

The cumulative version list is checked at line 993 and again by `CapturedInputs`: reports + receipts + DEKs cannot be accepted above 512, even when each individual query is below its cap. Ancestor cards have a separate 512 cap; relationships and graph/taxonomy slices have their disclosed 4096 caps. Over-limit reads fetch at most cap+1 and refuse, not truncate. The present tests exercise 513 reports, not a mixed inventory crossing 512; a successor should demonstrate an accepted exact-boundary mixed inventory and the next refused item before claiming that boundary runtime-qualified.

Whole-card and ai-run revisions are deliberately absent from the input vector, so the pass's own ordinary progress does not invalidate its report basis. Dynamic membership, ancestry, DEK availability, source changes and graph/taxonomy slices still require later current-basis comparison. Taxonomy is global: capture's tenant lock does not serialize additions. Its one bounded leaf query supplies historical input only; it does not implement the separately discussed release-parent/current-read protocol.

Static comparison confirms all ten recorded original constant-expression byte hashes, including the complete ratified texts, remain equal. Seven existing prompt functions are byte-identical; only `prompts_for` delegates its existing assembly to the shared renderer. The taxonomy default call preserves the original read behavior; only the optional bounded mode adds ordering/limit checks. Pure rendering has no connection and preserves the eight-step assembly and prior-claim withholding behavior. Runtime byte equality remains an assertion to execute, not a result of this review.

## Test meaning and limits

The eight methods exercise actual SQL capture and ordinary-role guards; frozen rendering across report edits/moves and graph/taxonomy additions; real `record_step` plus card progress; structural immutability/owner and forbidden-upgrade refusals; genuinely pre-witness legacy rows and later shredding; report overflow; and a real source-writer contention schedule. That schedule requires `pg_blocking_pids`, a Lock wait and the actual admission query before committing the writer, then demands the committed words and newer version. Time alone is not its ordering witness. The temporary render observer composes/restores the previous profile and refuses real read functions without replacing the subject. Thread cancellation, joins and bounded SQL timeouts are explicit.

The legacy fixture is inserted after origin/fence installation and before source-version installation, with no deleted witness or disabled trigger. Fixture grants are local rehearsal provisioning, not issued production authority. None of these tests executes a provider, worker/pipeline orchestration, retained pass publication, route, HTTP admission, fold or current shield clearance. No real-data or parked-package authority follows. Separate runtime qualification must report actual method outcomes, ordinary roles, contention observations, selected origins and cleanup; the declared inventory alone proves none of them.
