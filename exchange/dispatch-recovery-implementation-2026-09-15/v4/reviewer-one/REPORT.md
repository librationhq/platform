# Dispatch v4 independent review ONE — bounded parser cure approved

2026-09-15. T0/off-cliff, report-only. I authored none of this v4 delta. **My v3 stored-URN P1 is resolved for this exact successor.** This approval covers the parser cure and its narrow recovery/exception behavior. It does not approve full dispatch, the strict wire/event P0, initial malformed-artifact consumers, AC2/AC10, or enactment. The v3 refusal and all earlier evidence remain intact.

## Independent result

`pg01` executed **9 methods: 9 passed, 0 failures/errors/skips**, in 33.375 seconds including cleanup. There was no corrected fixture or failed preliminary run in this recheck. `tests.txt` lists the exact methods; `results.json` records their observations and 292 unchanged input hashes.

The original `urn_probe.py` is copied byte-for-byte, SHA `40e8e5291ff3b07f3eafad2ecc60ed24b4e9cd42029551f3b61d595d316202df`. Its unchanged method now observes:

- Public resume gives `ApprovalRecordRefused` with the exact unsupported-database-spelling diagnostic.
- Both worker calls succeed; the independent debt helper runs twice.
- The later valid delivery receives exactly one fake-adapter call and reaches `gateway_accepted`.
- The independent sealed receipt is acknowledged on both worker calls; no manual reconciliation is needed.
- The offending stored record remains unchanged.

Three newly authored boundary methods establish that the parse executes inside its transaction, returns to IDLE before the real epoch checker, and leaves record state unchanged. An actual `DivisionByZero` substituted at the isolated parse query propagates after rollback. The same SQLSTATE class handled by the parser—an actual `InvalidTextRepresentation` raised by a later epoch query—propagates without becoming `ApprovalRecordRefused`. An injected execution-engine `ValueError` likewise preserves its exact exception object and restores IDLE. These are deliberate fault controls, not evidence of such faults occurring naturally.

Three unchanged prior public-path methods retain valid initial hash → epoch → adapter ordering, real campus-freeze refusal followed by one lawful send after lift, different-tenant refusal, and open-transaction/repeatable-read refusal. The initial success control does not qualify malformed initial producers: their earlier raw UUID consumers remain outside this cure.

The maintained nine-spelling method passes: canonical, uppercase, unhyphenated, braced, and four-digit-group PostgreSQL spellings remain supported; URN, either unmatched brace, and doubled braces refuse. It checks unchanged hashes/records, no new staging row, and IDLE after each case. These are queued-read checks without provider or initial-mint qualification. Independent ordinary discovery finds exactly seven locally owned methods in the changed test module, with no imported TestCase duplication.

## Source and mechanism

Verified exact inputs:

- README: `ee2b498c9563b84858a5e960297e73e3f7563a87080d959ee317063c7b1179e1`.
- Manifest: `5a5d2e1365e1b2bcec88c78819bc1bacdbde43c0f92d7b4e1d08b92283138f34`.
- Maker evidence: `81fe35344a02ea8d617695fab5d29e791a9282bb834744e8e7a413ff62e42b7d`; every named digest matched.
- Two-target delta: `88bbf8a293bb76234c8e52d0732c8ea1010beb00e96ad7020a4fb260493ac31c`.
- Cumulative62 patch: `dcb1e9ea85e97c9cf9066c6a16e4baae3de22e57e42caac28df0c20277080ead`.
- `send.py`: `2260bb08875daa8e54531d55a812f5ff1e34f3260894677e94ee0b1cc21cc69d`.
- `test_dispatch_record_isolation.py`: `bb59541611aba5d15a7d76f5dfafcf40c6b2668e9862e964d5084322e9480dd3`.

`verify.py` independently reverses the exact parent patch to its measured originals and reconstructs both final patches with no fuzz/offset. All 62 resulting source hashes match and 58 Python sources compile. Only `_drive_queued` changes among send functions. Compose and the legacy encoder remain unchanged; the signed artifact is not rewritten. `replay-binding.json` binds the exact prior probe copies and confirms the manifest-description correction leaves source, patch, and parent bindings unchanged.

The initial connection contract is still enforced. The new owned transaction performs the parameterized UUID parse only; its input error is caught after transaction exit/rollback. The unchanged epoch lookup still runs for supported spellings. The narrow catch does not encompass subsequent epoch or delivery logic. This is a suitable local boundary for the reproduced failure; it is not a new handwritten UUID grammar or a general database-error swallowing rule.

## Diagnostic and retained limitations

I independently classify **“The approved snapshot identity has an unsupported database UUID spelling.”** as routine factual internal D10 validation wording. It accurately names PostgreSQL's rejection, including valid UUID identity written in unsupported URN syntax. It exposes no supplied value, person data or actor and introduces no action authority, event, consequence, or historical-proof claim. This is one independent classification, not enactment or attribution to the founder.

The maker's 27-method capture and final three-method diagnostic recheck remain separate evidence, not one final 30-method run or my own execution. No current peer review was read. I made no frozen-source, product, canon, Git, protected/parked, provider or service change.

Owned worker4319/loopback9820 used the existing pinned PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, Python3.12.14, no pull, 1GiB/2CPU/256PID limits. Both fixture lifetimes ended with label-checked container/volume removal; worker4319 is absent. Candidate sources retain precedence over historical original aliases. Historical128 component evidence does not qualify current numbering/P0 installation, deployment roles, RDS, transaction poolers, complete poison remediation/paging, full worker/API integration, provider ambiguity, or the separate comprehensive examination.

**Explicit stop:** exact parser cure approved within this boundary; return for root composition. Strict wire/event P0 and full-platform duties remain open. No formal door, landing, or complete dispatch approval is claimed.
