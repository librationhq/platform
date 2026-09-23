# Independent actual-state engine review — APPROVE, bounded subject

15 September 2026. Reviewer-one; T0/off-cliff, exchange-only. I authored none of this engine candidate. **I approve the four-target actual-state delta for its stated preparation scope.** I found no material new defect after source/protocol review, independent exact reconstruction and12 real PostgreSQL tests. This is not a formal door, full terminal-workflow acceptance, enacted safeguard, deployment approval or claim that every model action has a complete performer.

## Exact subject

| Artifact | Independently measured SHA-256 |
|---|---|
| README.md | `67fe85fdc8211ae0cf4ca28c00c96c8b1bf75a16632a5022a49b58a084b52a0b` |
| own-delta.patch | `8c22fc3be403db07394469a4c5dd85daf6c3d4e7fcf12ddc42b9aa3a80dfba77` |
| Cumulative candidate.patch | `c4462c1c07093cafbb37168a7429b30b2032e0804751b1aa72b5e1c05b609adb` |
| source-manifest.json | `c7cfbd5115b9b2b1df9042c5fda0e3bdf32c8698800ce8b8645b243df53a79a8` |
| verification.json | `58eb5e624bb884abd33f3fe0f1666e8495c7a8d7edaccecf6dd5d51dc9a7c21d` |
| route/apply.py | `e6f1e2d9ad3b8c63d9bf1e5401399b1dfa5283e74cd01e66da8d6b2272d92ac5` |
| Reused terminal_holds.py | `f2f9c8b2afce08f984c1525cf26a880169f85fdbfaa9b0d35f3582601d7945df` |
| Unchanged statespec/model.py | `73ac43e65480e19d0a848cf74c8483bc8e898ef5aa2248a8a0592e4f17108742` |

I read the full README, plan, own delta, engine, model action/refinement contract, parent helper and committed-hold migration, the actual ratification/assignment/poll/verification lock and engine-call paths, and reviewed Dispatch's parent-lock-before-reauthorization path. All38 cumulative candidate targets, declared dependencies and finite migration bootstrap inputs matched their hashes. Both the four-target delta and38-target cumulative patch reconstructed every final target independently at zero fuzz and without offsets. The source and copied runtime hashes were checked again after testing. The triage AST excluding docstrings is unchanged; test_route's two helper-call changes supply a complete CardState without deleting their assertions.

I also independently derived direct `commit_action` calls from the inventory's13 named runtime files. The same nine names remain: operator_ratify, routing_success, routing_exception, manual_route, early_not_campus, resolve_ack, resolve_start, resolve_work_done and resolve_verified. This is a finite source inventory, not a whole-repository or dynamic-import census. Cumulative dependencies are identity-checked integration inputs, not a fresh blanket approval of every preceding implementation.

## Protocol assessment

The engine starts its own transaction even with autocommit enabled. Nested calls use the caller's savepoint and do not commit the enclosing action. Tenant and READ COMMITTED checks precede evaluation. The parent NO KEY UPDATE gate is acquired before the tuple is read again in a fresh statement, so a waiter evaluates the committed winner's scalar state rather than its prior expectation. Expected base/resolve values constrain acceptance only; they do not provide substitute model axes or select an effect-writing mode.

Signed sparse audience indexes are mapped through a dictionary to dense tuple positions. Allocation follows actual child count, not the largest stored index. Every visible notice is represented and an unmatched audience refuses the whole action. Plain child reads avoid the parent-then-child lock inversion. Under the frozen committed-hold protocol, child transactions cannot commit past the retained parent gate while those reads occur. A child's uncommitted edits remain invisible, while this transaction's own edits are visible. This conclusion assumes the declared tenant visibility and guard protocol; arbitrary privileged/RLS/schema changes that bypass it were not qualified.

The allowlist rejects workflows whose surrounding effects this engine does not implement. For the admitted actions, the model guard and effect operate on the loaded state; a changed non-scalar field refuses before any write. The stored base/resolve predicates are reasserted in SQL. Unaffected axes and the existing `implicated_refs=None` preservation convention survive. Routing success/manual routing intentionally open the axes declared by their model effects; preserving every axis unconditionally would also be wrong.

INTERNAL actions still stage nothing and reject a literal override. Other admitted actions stage a declared refinement member. Multi-literal selection still belongs to the real ratification caller under its outer lock. Neither membership nor a raw engine call proves that a particular claim literal, actor or payload has the required surrounding meaning. Events here are staged, not folded, sealed or exported. These distinctions are accurately narrowed in the candidate's new contract.

Assignment acknowledgment, foreign poll and verification already take their parent lock before calling this engine. Ratification does the same before reading supersession history. Reviewed Dispatch acquires the card before its final reauthorization; the engine introduces no later child-row wait on that path. Legacy authorization ceremonies beyond these named paths are not newly qualified here.

## Independently executed evidence

**12/12 tests passed in63.081seconds**, Python3.12.14 against the existing PostgreSQL18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. Nine cases were independently authored here:

- A waiting action observes the original tuple when the lock holder rolls back its proposed axes.
- A waiting terminal observes a holder's committed removal of the last audience obligation.
- A JSON serialization failure after the attempted scalar update rolls back that savepoint, preserves prior implicated scope and preexisting outer events, and allows the outer transaction to continue successfully.
- A successful nested action remains invisible to another connection and rolls back with its outer transaction.
- Two actual resolve-ack callers contend at the parent gate: one edge occurs and the second refuses against the updated resolve value, without inventing an INTERNAL event.
- The real manual override intentionally changes its model-owned axes while preserving overlay/stale/child state and staging the named human payload.
- A four-edge scalar resolve walk with actual extreme signed audience indexes and a live notice preserves all children and unaffected axes.
- A caught expected-state refusal leaves the outer transaction usable for the real named not-campus caller.
- A deliberately combined scalar-plus-unimplemented-overlay effect refuses without partial state or event.

The other three are selected unchanged existing caller controls: assignment acknowledgment advances its axis; foreign close recorded before acknowledgment walks both catch-up edges; and real attestation reaches verified_resolved. Their exact IDs are in result.json. I did not repeat or claim independent execution of the maker's40-case selection. Engine-only resolve_verified in one probe demonstrates scalar/refinement behavior; the separate real attestation case exercises the surrounding verification caller. Neither is credited as terminal proof finalization.

The first sandbox attempt failed at Docker preflight before any test or worker creation; pg-first.txt preserves it. The authorized owned run used worker4302 on127.0.0.1:9803, preflighted absence/port/image identity, `--pull=never`,1GiB/2CPU/256PIDs, and an exact ownership label. Cleanup checked that label before removing only its container/volume; the capture confirms worker4302 absent afterward. The unchanged Starlette/httpx warning is retained. No dependency installation occurred.

## D10 diagnostic classification

I accept the following exact new/shortened templates as routine diagnostics of existing implementation limits or refusal predicates in this engine, under the selected D10 boundary. This classification is specific to these branches and this source hash; it does not enact the initial authority amendment, approve arbitrary diagnostics for every surface, or amend action policy. Interpolations below denote existing diagnostic values, not new recipient content or person-data access.

| Exact template | Behavioral basis |
|---|---|
| `{action_name!r} has no implemented performer in this engine` | The name is outside the explicit nine-action implementation set. This does not say the model forbids the action. |
| `the statespec forbids {action_name!r} from {before.base.value!r} (resolve {before.resolve.value!r}, protect {before.protect.value!r}, overlay {before.overlay.value!r}, obligations_met={obligations_met(before)}, live_notice={live_notice(before)}, stale_pending={before.stale_pending})` | The model guard returned false for the actual loaded state. The words describe a model refusal, not a claim of physical safety or completed work. |
| `The model effect did not produce a CardState` | The explicit result-type check failed. |
| `{action_name!r} changes unimplemented axes {unsupported!r}; the effect must be applied whole by its performer` | Non-base/resolve/protect fields changed in the proposed effect; nothing is partially applied. |
| `No card is readable in this campus for this action` | The matching readable parent lookup failed; no rival existence is distinguished. |
| `A notice audience is not readable on this card; the complete state cannot be evaluated` | A visible notice's index is absent from the actual audience projection. |
| `{action_name!r} is INTERNAL and stages no literal` | A caller supplied a literal for an INTERNAL action. |
| `{literal!r} is not in REFINEMENT[{action_name!r}]` | The literal is not a declared member for that admitted action. |
| `{action_name!r} expected the card in {expected!r} and found {found!r}: something else has moved it` | The post-lock expectation check failed. Existing named callers derive their expectation from a previous state read; the inherited causal wording describes that caller contract, not a general proof of who changed the row. |
| `The actual card state changed before its effect was applied` | The defensive loaded-base/resolve UPDATE did not affect exactly one row. Under the declared stable parent/visibility protocol another ordinary writer cannot cause this; the message is not evidence establishing an actor or cause outside that protocol. |

The old `_literal` and routing prose that says “seals” is preserved history outside this delta; the new public engine contract correctly distinguishes staging. This review does not reinterpret old wording as evidence that proof finalization now exists. No outward/safety instructions, approval consequences, data purposes, thresholds or new founder attribution are introduced.

## Limits retained, and stop

The existing early_not_campus entry now sees real holds, but its complete reporter/transfer/proof-finalization duties remain unfinished. Correction origins and ended-audience anchors, merge-survivor mapping, stale-task/flag reconciliation, other terminal performers and authorized handling of legacy violations remain coupled work. The guard and this engine slice must not be deployed or accepted as a complete terminal workflow on these results alone. Raw direct engine use is not a substitute for a human/worker performer's authority and evidence contract.

The original3-method red baseline and the maker's initial nullable-fixture assertion failure remain preserved in the parent packet. I inspected their disclosed interpretation; they are not passed off as independently rerun observations. No new runtime test failure arose in my qualified run.

All review writes are under this assigned reviewer-one directory. No actual product/canon/Git change, full oracle, protected scanner, protected/parked read, provider/network purchase, real-person data or root browser fixture was used. The allowed local Docker socket and loopback database were the only services exercised. Independent code/protocol approval ends here; reserved enactment and the second independent review remain separate.

Reproduce from the repository root with the existing Python executable:

```sh
python3 exchange/terminal-hold-invariants-2026-09-15/state-candidate/reviewer-one/prepare.py
/private/tmp/libration-r6-py312-olh27u7l/bin/python -B exchange/terminal-hold-invariants-2026-09-15/state-candidate/reviewer-one/run.py
```

Principal evidence: probes.py `72ecb444071ce6d96dffdb5cb286db27f8e4cd00c875803752b1b275db4f6d2f`; pg-owned.txt `44ab56a5497b539bbd553879a68bb26f377c1d0caf9c7130dfb7dc4009eeb4a7`; result.json `3e7ff756b734a2a6f4f2d56b90deba4675b245598bb0802d954e3aa6012a6e28`. evidence-manifest.json binds all owned scripts, captures, reconstruction checks and this final report.

**APPROVE — bounded actual-state engine preparation; no formal door or deployment authority.**
