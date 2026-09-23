# Dispatch parent selection

T0/off-cliff, source-only. **Preserve v4 send plus root dispatch as the proposed ownership successor's parents, subject to the compose compatibility check below. Do not use the liveness send snapshot as the whole-file baseline.** No implementation, target import, execution or composite application occurred. This supplements, without rewriting, `ENTRY-DESIGN.md` SHA `83b145ade666410e7169fec2b3bb6805d8f7f7870eb6fd03a1b7eba973d11057`.

The worker-draft-owner binding selected the liveness worker's `_dispatch` span; it did not select every module imported by that span. A narrow filename inventory of the dispatch packet root/v4, then its explicit metadata and source delta, identifies v4 as the latest retained reviewed proposal in this inspected packet. That conclusion rests on its exact manifest, parent binding and completed review records, not the directory number. It is not an assertion that v4 is enacted, is the current runtime selection, or has complete dependency approval.

## Evidence and retained fixes

`v4/source-manifest.json` selects `v4/files/packages/spine/notify/send.py` SHA `2260bb08875daa8e54531d55a812f5ff1e34f3260894677e94ee0b1cc21cc69d`, root `files/packages/spine/notify/dispatch.py` SHA `e5a3f61d7ce0159a352c805cf11941c29ca69174693a2910e86380e07287daea`, and v3 compose (below). Root dispatch is byte-identical to the liveness dispatch. V4 send differs from liveness send `50cbaf4b73c191bb7c5fe87fd2b4a786bfc4cfc7d67fce7411d90155d4892430` in these runtime behaviors:

- `_drive_queued` checks the idle connection contract, distinguishes explicit stored-approval prerequisite failures as `ApprovalRecordRefused`, and catches only compose's typed `InvalidApprovalArtifact` around hashing. It validates snapshot spelling with a parameterized PostgreSQL UUID parse in an isolated read transaction, converts only that block's `InvalidTextRepresentation` after rollback, then checks the current epoch. The signed artifact/hash are not rewritten; later database/engine errors retain their distinct paths.
- `resume_send` and `release_deferred` use that shared record/hash/parser-before-epoch ordering. Deferred recovery catches the typed record refusal, reports it without inventing an epoch-refusal event or mutating the bad record, and continues unrelated notices. Engine errors are not blanket record-local refusals.
- `_activate` locks the notice NO KEY UPDATE before a separate fresh query for sending rows. This preserves the later row-wait/snapshot cure; copying the older one-statement activation would lose it.

Static comparison found exactly four changed function ASTs: `_drive_queued`, `_activate`, `resume_send`, `release_deferred`, plus the exception/import changes. Source text for `run_send`, `_begin_delivery`, `_move`, `_reconcile_dispatch_receipt`, `reconcile_dispatch_receipts`, `continue_dispatching` and `dispatch_recovery_debt` is identical between the two send subjects.

Both retained v4 reviews explicitly approve its narrow PostgreSQL parser cure and retain the separate strict wire/event P0 refusal. Reviewer ONE reports nine passing methods; reviewer TWO reports six, including exact prior counterexamples and bounded parser/exception controls. These are their recorded executions, not a new run or full evidence re-audit here. Reviewer ONE's appended clarification discloses authorship of the earlier URN regression method while retaining independence from the runtime cure. V4 README/manifest/evidence still say independent rechecks are pending: those frozen maker statements precede the later review reports and must not erase them. Conversely, the later approvals do not qualify all inherited sources, initial malformed-artifact consumers, current migrations/roles, real providers, full AC-2/AC-10 or landing.

## Ownership seam and next finite check

The prior conditional ownership finding survives: root dispatch's unchanged `dispatch_preparation` uses ordinary `conn.transaction()`; when composed with the current selected source-fenced `locked_notice`, it lacks the registered tenant owner. V4's unchanged `run_send` still has the exact preparation block followed by `_drive_queued` outside it. The explicit fresh preparation connection design remains applicable, and should change only that connection/ownership boundary while preserving every later send behavior above.

There is a concrete dependency still to resolve before copying any candidate. V4 selects `exchange/dispatch-recovery-implementation-2026-09-15/v3/files/packages/spine/notify/compose.py` SHA `37fe1af3c688b50fcd453bbc11f27af8855da561653739cbcb622a086c454f32`; send imports its `InvalidApprovalArtifact` and relies on its `artifact_hash` validation semantics. The current source-fenced case-access compose is separately bound as `d04e4b0d17c20ebdb2db4bf19b9d0274ba2c39fe5615183711d322dc75cf4fc6`. Equality or compatibility is not established by those distinct selections. The next read should compare only their actual exception/hash/header delta, then propose a narrow preservation of both prerequisite validation and existing source-entry hooks if necessary. That check remains pending; no missing symbol or semantic equivalence is asserted without reading it. Do not import/copy v4's full 62-file historical composite, including its unrelated historical runtime/SQL selections.

## Metadata custody

All paths below are relative to `exchange/dispatch-recovery-implementation-2026-09-15/`; digests were measured in this investigation. No unrelated manifest targets were opened or rehashed.

| Read metadata | SHA-256 |
| --- | --- |
| README.md | d7231e2ac640ac8864a633fcc053fc700326b723230b68fe172a0bd3e7d8a21b |
| v4/README.md | ee2b498c9563b84858a5e960297e73e3f7563a87080d959ee317063c7b1179e1 |
| v4/parent-binding.json | 17578f31e288ff9aa98e4fd23cb3ddba3a50915a9aeaa5630623654906b1d732 |
| v4/source-manifest.json | 5a5d2e1365e1b2bcec88c78819bc1bacdbde43c0f92d7b4e1d08b92283138f34 |
| v4/evidence.json | 81fe35344a02ea8d617695fab5d29e791a9282bb834744e8e7a413ff62e42b7d |
| v4/verification.json | ad6821e6f399e8a434725201a8830627bf08a952ef00cf3bd2df371eedca9510 |
| v4/reviewer-one/REPORT.md | 8069090df792d5b0ec1211aa927f997c8c2756cb2808ccb81a988ae0e5ce1d79 |
| v4/reviewer-one/AUTHORSHIP-CLARIFICATION.md | e1af4a634866712e1f34513048319e434ffa30af62db25b797040bd7a204e827 |
| v4/reviewer-two/REPORT.md | b4bfa53a0e6f0ecf93af4c081150e3c1cb4db9c2e6ff6dccaa03d72daaddf0bc |

## Appended concrete import finding

After the initial note (SHA `bc4257e45edbe864f30684cb61d98e9e9fa2bff9ee839070e0fb6adb2d01f0a6`), root authorized a finite symbol check of the currently selected case-access compose. I independently rehashed `case-authority/security/case-access/candidate01/files/packages/spine/notify/compose.py` to the exact `d04e4b0d17c20ebdb2db4bf19b9d0274ba2c39fe5615183711d322dc75cf4fc6` and searched only the named symbols. It defines `artifact_hash` at line 322, imports `enter_security_admission` at 76 and calls it at 449, but contains no `InvalidApprovalArtifact` symbol. V4 send's explicit import therefore has a concrete compatibility gap with this selected compose, not merely unverified behavioral equivalence. No target import was attempted.

The next finite firing is to read the v3-selected exception/hash/header delta and this exact compose's corresponding spans, preserving the v3/v4 artifact-validation contract together with the existing source-fence entry. A separately reviewed narrow compose successor is needed before this pair can be composed; replacing either frozen file wholesale or reverting send to liveness would discard an existing fix. Implementation remains held. The earlier paragraph's unverified-symbol status is superseded by this appended check; broader semantic and runtime closure remain pending.
