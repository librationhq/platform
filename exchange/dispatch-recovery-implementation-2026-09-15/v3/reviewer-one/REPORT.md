# Independent dispatch v3 review ONE — REFUSED / P1

2026-09-15. Report-only, T0/off-cliff. I authored none of this four-source dispatch delta. This is a bounded technical review, not a door identity, authority/enactment decision, complete dispatch qualification, or reapproval of inherited sources.

## Finding: a Python-accepted UUID still aborts independent recovery

**P1.** `files/packages/spine/notify/send.py:901–908` validates and canonicalizes the artifact's `snapshot_id`, but passes only the notice identity to `verify_hold_epoch`. The inherited checker re-reads the original artifact text (`exchange/dispatch-recovery-implementation-2026-09-15/files/packages/spine/notify/dispatch.py:543–555`) and sends that raw text to a PostgreSQL UUID parameter at lines625–629. The canonical local value in `_drive_queued` is not used until the later snapshot read.

A stored `snapshot_id` of `urn:uuid:<existing snapshot UUID>` therefore passes `uuid.UUID(...)` and the unchanged artifact hash, but causes `psycopg.errors.InvalidTextRepresentation` in the hold checker. This is stored-record input, not an injected hash-engine exception. The new record-local boundary does not contain it.

The actual PostgreSQL probe `urn_probe.py`, method `test_urn_snapshot_does_not_abort_unrelated_queued_and_receipt_recovery`, used normal fictional drafting plus the maker's existing hand-minted historical approval fixture. It inserted the artifact with its actual computed hash and a real same-tenant snapshot. It did not disable a constraint, rewrite an immutable approval, mock the failing database statement, or call an external adapter.

`pg-urn01/results.json` and `tests.txt` show:

- Public `resume_send` raises `InvalidTextRepresentation`, not `ApprovalRecordRefused`.
- Two `_dispatch` calls each raise the same database error. The debt helper is called **zero** times.
- A later independent valid delivery remains `queued`; the fake adapter receives **zero** calls.
- Another independent dispatch already has its exact sealed receipt, yet its outbox remains `executed` through both calls.
- Direct `_reconcile_dispatch_receipt` then reports `proof: sealed`, `handoff: acknowledged`, and changes that outbox to `acknowledged`. The independent receipt was consumable.
- The offending record remains unchanged. The test fails its intended no-worker-abort assertion: **1 failure, 0 errors, 0 skips** in15.552s.

This is the same loss of independent progress the bounded v3 cure is intended to remove. In the full worker, organ-level exception isolation can preserve other organs; this witness establishes that the dispatch organ's later queue/receipt/debt work is interrupted, not that the entire heartbeat process necessarily exits.

A narrow successor should make the validated snapshot identity and the identity actually passed to PostgreSQL agree, or explicitly refuse an unsupported stored spelling before the first such SQL statement. Preserve the original artifact bytes and historical hash; do not normalize the signed artifact itself, skip the current epoch, or convert arbitrary database/engine exceptions into record-local refusals. Apply an explicit policy to accepted legacy UUID spellings instead of silently imposing a canonical-text-only rule. The initial-send path also has an earlier raw UUID SQL consumer; its existing limitations must remain stated and any wider change separately measured.

## Checks that passed

`pg01` ran **12 methods, all passing**, 0 errors/skips, in48.537s: seven independent methods plus two exact maintained malformed-record methods and three selected compatibility methods. These are not a rerun of all25 maker-selected methods.

- Ordinary `loadTestsFromModule` finds exactly5 tests in `test_dispatch_record_isolation` and25 in `test_dispatch_recovery`, with no imported-class duplication or duplicate IDs.
- The independent encoder comparison covers63 JSON value/field combinations without changing the legacy encoding. This asserts compatibility, not business validity of those shapes. Correction-origin negative/bool/text-index shapes refuse; injected TypeError/AttributeError from the hash engine propagate unchanged.
- Public resume refuses an ordinary invalid UUID before entering the epoch checker, leaves the record unchanged and the connection idle. Different-tenant, open-transaction, and repeatable-read calls retain non-record refusals.
- A real campus freeze blocks valid public resume; a lawful lift allows one send. Ordinary KeyError/TypeError from the hash function are not relabeled as stored-record refusals.
- Actual initial send observes hash → public epoch check → fake adapter, with one resulting delivery and durable dispatch staging. Its earlier claim/preparation/fanout behavior is not changed by v3 and is not established as free of all malformed-record effects by this control.
- The exact missing-link method confirms two successful worker calls, independent receipt acknowledgment, two debt calls, zero extra adapter calls, and unchanged offending record. The five maintained other-shape cases retain their later-neighbor progress checks.
- Selected compatibility retains actual database-fault propagation, public connection refusal before claim, and preparation-exception rollback before durable release.

These passing controls are preserved independently of the later counterexample. There was no failing fixture setup or corrected probe in either run.

## Source and evidence binding

Verified before and after the probes:

- README `8da2c561cdd43b64836d91441cbd8b27d2ec80b405f9300a78467c5f3cd34ffd`.
- Source manifest `1ac241aeb7e1f1386e4e3918cb5fbb77a1f53e25e12660288ab3dd93e17c91a8`.
- Maker evidence `bf0bd02c93c635b4755b8af510c13e49797a18c6091b2b5ddc3cbb7c075856e5`; every named evidence digest verified.
- Own four-source patch `cd091aa18bdee87a138bc333849cbe90db92d96726f2c2351008684c15f817fb`.
- Cumulative62-source patch `deb62ecf6e2296fe10d3a97f68b1eb4a6c9202429605ddc24603330f2a3eb71c`.
- `compose.py` `37fe1af3c688b50fcd453bbc11f27af8855da561653739cbcb622a086c454f32`.
- `send.py` `67c9bb05f1752bf7b838da0dc38020afc846ff5bc0d37be3705a26fb3bda6f8a`.

`verify.py` independently reversed the exact parent patch to its measured originals and reconstructed both final patches with no offsets/fuzz. All62 source bytes match,58 Python files compile, and the legacy hash function's AST is unchanged. `source-verification.json` records the complete finite bindings and patch outputs. Each PG run records287 hashed runtime/dependency inputs with no changes. Candidate Python sources take precedence over historical aliases; the aliases provide only their recorded original fallback inputs. These are historical128-migration component tests, not qualification of the successor numbering, P0 installation, narrow-owner migration, RDS, pooler, or full oracle.

## Diagnostic classification and limits

The three new diagnostics—“An approval artifact is missing required hash inputs.”, “An approval artifact has invalid text hash inputs.”, and “The approved snapshot identity is not a UUID.”—describe technical prerequisites at their actual raise sites. They neither repeat supplied content nor create an operator action, policy, consequence, person-data projection, event literal, or historical proof. I classify them as routine factual internal diagnostics within the selected D10 category. This classification is independent of, and does not cure, the P1 runtime refusal. There is no new user-facing action copy here, no founder attribution, and no enactment approval.

Existing strict wire/event P0 remains unresolved. No complete dispatch, AC2, AC10, physical-delivery, seal, or full recovery claim is accepted. No other current v3 review was read. I made no maker-source fix.

Both runs used Python3.12.14 and the assigned worker4319/loopback9820 with the exact existing image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, no pull,1GiB/2CPU/256PID limits. All owned fixture lifetimes ended with label-checked container/volume removal; worker4319 is absent. Only this reviewer directory was written. **Explicit stop:** review frozen; return the defect to the maker for a separately versioned cure and independent recheck.
