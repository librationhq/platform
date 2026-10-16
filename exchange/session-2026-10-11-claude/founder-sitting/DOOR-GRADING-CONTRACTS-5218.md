Saved verbatim from independent reviewer5218; 2026-10-16 21:49:54 IST.

Independent static review complete. Full report: [5218/REPORT.md](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5218/REPORT.md), SHA256 `1e3772411c65592b316f538232000ea33c2b3bed0e9883f1a35d775688a2a041`.

T2, off-cliff; report-only. I built none of the component.

**Disposition:** one supported P2 fail-closed defect; no P0/P1 or unsafe arithmetic pass established. The current pinned 824-case fixture and authored tests are suitable for root’s separately authorized serial execution. This is not functional qualification or a clean verdict for the entire loader-supported range. All 28 tests remain UNRUN by this reviewer.

**5218-F1 — P2: loader-approved tiny diagnostic basis cannot produce an honest receipt.**

Anchors: `grading/basis.py:81–83,99–125`; `grading/contracts.py:169–173,302–308`.

The basis loader accepts positive `counter_bound` values including 1 or 2 and permits one-slot diagnostics. Receipt validation fixes `safety_repetition.required_runs` at 3, then validates that constant using the same case-count bound. Consequently, an accepted diagnostic basis with bound 2 necessarily rejects every truthful receipt.

Falsifiable counterexample:

- Start from the public fixture; change scope to `diagnostic_tranche`.
- Retain TEST-0000 and TEST-0001, both safety members, in one full slot.
- Retain their valid positive/near-miss pair and all approved vocabularies/pins.
- Set `counter_bound` to 2 and independently approve/pin the resulting public bytes.
- Supply an exact complete two-case witness and aggregate receipt.

Every loader condition permits this structure. Its honest receipt must report `required_runs: 3`, `planned_runs: 1`; `_row(..., bound=2)` rejects the fixed 3. This conclusion is static and UNRUN. It prevents honest diagnostic reporting, cannot create an unsafe green, and does not affect the supplied bound-10000 fixture.

Minimal cure: validate protocol constants/run counts against their own bounds, or explicitly refuse insufficient bounds during preflight. Preserve the approved bound and avoid introducing a case-count acceptance floor. Specify the bound-2 regression and bound-3 comparison before implementation.

The static review otherwise supports the bounded implementation:

- Closed request/receipt/refusal schemas, recursive duplicate-key rejection, strict UTF-8, exact integer types, explicit transport limits, fixed pending/rejection shapes and canonical receipt bytes.
- External digest/pin checks and recursively immutable loader-produced basis snapshots; no normal mutable reference escaped that loader.
- Exact reconciliation from a separately trusted witness: planned versus observed membership, union-distinct cases, summed executions, disjoint primaries, overlapping tags, complete language maps, independent shares, same-obligation pair identities and individual safety repetitions.
- Integer/Fraction threshold arithmetic, required-language coverage without a Spanish minimum, preserved planned denominators on incomplete execution, and platform acceptance fixed at `not_assessed`.

The pinned basis is external policy authority; its provenance is not authenticated here. The in-process witness is separately trusted measurement. Synthetic all-pass controls do not establish production provenance or scorer qualification.

Independent static fixture accounting found:

- 824 unique sequential TEST identities.
- Primary counts 728 TEST-U + 96 TEST-C.
- Languages 734 en + 30 ar + 30 zh-Hans + 30 es.
- 206 adversarial and 412 near-miss cases.
- 824 adjudicated memberships plus four overlapping safety memberships.
- 824 union-distinct cases and 832 executions: 824 + 4 + 4.
- Matching planned/executed/passed identity lists, 24 matching synthetic controls, and already-canonical stored receipt bytes.

These are public fixture-data calculations, not product behavior or test passes.

Observed component HEAD was `9b0584bf54419ab1b3fc8c73a56b1b465cb5b6b6`, parent `257b89019b36755f4ba1c8caa809b742af89e222`. The root tests-first commit contains eight paths and no implementation module. Later tests were added and disclosed; no existing test deletion or weakening appeared. The receipt’s only fixture modification removes its trailing newline.

All registered proposal/maker hashes and all eleven artifact hashes/byte lengths matched. MAIN HEAD was `f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4`.

Observed pins:

```text
Card e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a
Vision 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21
```

An initial Card extraction omitted the leading boundary newline; corrected marker-exclusive extraction matched. This was a measurement error, not source drift.

Actual checks were static local text/Git reads, stdlib hashes/JSON/AST inspection and fixture summaries. `git diff --check` returned no output. Component status remained only the parent’s pre-existing `?? AUTHORIZATION.md`. All approved component files were reviewed; repetitive fixture rosters were read completely through structural JSON inspection rather than relying on truncated terminal output.

For the later sole executor, preserve the snapshot and failures; run the authored suite, then add F1, exact transport boundaries, nested duplicate/Unicode cases, Boolean/float mutations across UInt families, exact/one-below numeric floors, and a pair-only failure with otherwise perfect safety to isolate pair enforcement.

No project import, helper, test, network, provider, Docker, process fixture, installation, signing, host change, commit, publication or subagent ran. Only the review report was authored.

Production observation/scoring, actual floor/expansion mapping, landed language authority, authorization authenticity, signatures, runner/broker, accounting/ledger, release persistence/polling and independent verification remain unassessed. Guest isolation, custody and provider trust remain UNQUALIFIED. Neither concealed reuse policy is selected.

Recorded stop: returned to root with F1 and the unrun qualification plan. Root owns the separately authorized execution interval. No concealed, paid or operational firing is armed.
