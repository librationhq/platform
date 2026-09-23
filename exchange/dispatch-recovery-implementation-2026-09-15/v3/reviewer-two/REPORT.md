# Independent dispatch recovery v3 review TWO — refusal

T0/off-cliff. I authored none of the four candidate sources. This is a finite exchange-only review, not an enactment door. I did not read the other current v3 review. The exact missing-`link_rule` defect is cured, but the submitted recovery delta remains **REFUSED** because an accepted Python UUID spelling still aborts the real worker before independent recovery.

## P2 — UUID validation does not cover the following PostgreSQL query

`send.py:902–908` computes a canonical local `snapshot_id`, then calls `verify_hold_epoch`. That helper rereads the original approval JSON and passes its unmodified snapshot string to PostgreSQL at `dispatch.py:625–629`. Python accepts `urn:uuid:<UUID>`; this PostgreSQL query rejects it with SQLSTATE `22P02`. The normalized variable only reaches the later inclusion-trace lookup.

The independently authored, isolated `pg04` method uses an ordinary INSERT of a stored approval derived from a real fictional draft/snapshot. It changes the snapshot spelling before insertion and computes the actual candidate hash; it does not mutate an immutable approval, disable a guard, replace the epoch checker, or inject a database exception. The exact stored artifact and digest are in [pg04/results.json](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/dispatch-recovery-implementation-2026-09-15/v3/reviewer-two/pg04/results.json>).

Measured on two actual `_dispatch` calls:

- Both throw `InvalidTextRepresentation / 22P02` at the epoch check, naming `urn:uuid:4e5b5d01-3e18-4362-a5aa-cbeefdfab77c`. The canonical UUID names an existing snapshot and the stored hash matches.
- An independent, actually folded receipt remains `executed` on both beats. A later eligible delivery remains `queued`. Recovery-debt inspection runs zero times; no adapter is called by these worker attempts.
- Direct exact receipt reconciliation subsequently acknowledges that receipt. Direct healthy-notice resume accepts its one delivery. These duties were independently consumable.
- The malformed record remains unchanged, with zero additional staging records. The new type-specific refusal never handles this case.

This demonstrates recovery poisoning by an ordinarily persistable legacy-style record, not an infrastructure outage. It does **not** establish that the current normal approval producer or every initial-send path accepts this spelling. That distinction does not remove the queued-recovery counterexample this packet is intended to handle. The trace is `_dispatch → release_deferred → _drive_queued → verify_hold_epoch → _verify_hold_epoch → raw UUID parameter`.

A successor must prevent incompatible stored UUID text from reaching this cast while retaining all epoch checks and the signed artifact's original hash bytes. Using the validated UUID consistently, or a precise data-specific refusal before this query, can address the cause. Do not broadly convert database errors into record refusals; the independent real SQL-fault control correctly remains visible. Uppercase ordinary UUID text already passes both parsers and must not be accidentally rejected by a blanket canonical-text requirement.

## Actual checks and preserved fixture errors

| Capture | Result | Meaning |
|---|---:|---|
| `pg01` | 8 pass, 2 failures, 0 errors | Eight controls passed. The last two observations were contaminated by my processable uppercase/no-adapter legacy fixture; they are not evidence against the missing-link cure or for the URN finding. |
| `pg02` | 1 pass | Exact prior missing-link method, independently replayed alone and unchanged. Both beats acknowledge the healthy receipt, inspect debt, make zero new calls, and preserve the refused record. |
| `pg03` | 1 error | Reviewer recovery-control error: with two NULL due clocks, the healthy notice could run first and already be active; attempting to resume it correctly refused. No complete URN observation was saved by that method. |
| `pg04` | 1 failure, 0 errors | Discriminating URN witness above. Explicit oldest-due ordering and state-aware independent recovery controls remove the prior fixture assumptions. |

These are four captures, not one green suite. There are nine distinct passing methods and one independently established failing method after separating the contaminated/error observations. No maker total is counted as my execution.

The `pg01` contamination is preserved in `pg01-fixture-note.md`: the uppercase probe borrowed a malformed-record fixture builder which left expiry NULL. Its own no-adapter read passed, but a later worker sent that now-processable fixture and hit the existing `expiry_in_flight` activation constraint. This is not used as a second qualified product finding. `pg03-fixture-note.md` records the separate ordering/control error. `probes.py` is unchanged after those captures; `probes02.py` is the explicit successor. The original missing-link method retains its exact predecessor AST and passes in isolation. The first static script also had a reviewer filename error, assigning the supplied `evidence.json` digest to `verification.json`; `verify-first.py` and its note preserve that pre-runtime failure.

Passing controls include my prior real delivery-entry/activation lock-wait schedule; current revoked-token refusal at both public recovery entrances with exactly one release-refusal staging event; a maintained token-revocation-during-real-row-wait case; maintained body-missing/healthy-neighbor recovery and unrelated engine/actual `DivisionByZero` propagation; uppercase UUID lookup without an adapter; and 19 independently varied comparisons with the exact predecessor hash functions, including historical NULL/extra-key behavior. TypeError and RuntimeError hashing-engine identity controls also pass. Four of the ten selected methods are explicitly reused maintained cases, not my authorship; fixture helpers are borrowed and disclosed in the probe source.

All runs used Python3.12.14, the pinned local PG18 image, historical128 migrations, worker4317/loopback9818, 1GiB/2CPU/256PIDs, no image pull and fictional fake adapters. Each run verifies 288 inputs unchanged and label-checks removal of its sole owned fixture. Candidate source selection wins over historical aliases. No service remains owned by this review.

## Source, test, and diagnostic assessment

Both patches reconstruct exact bytes in my own copies in reverse and forward directions with zero fuzz/offset: four-target delta and cumulative62. All62 current source bindings match,58 are unchanged parent targets, and all four owned Python files compile. Only `_drive_queued`, `resume_send`, and `release_deferred` change among send functions; the old legacy hash encoder is identical. The one maintained-test change selects its notice by ID rather than relying on batch order; its fault and unchanged-record assertions remain. The other38 class methods/helpers are unchanged. I checked all49 explicitly named maker evidence-file bindings; that verifies custody, not the maker's verdict.

Under the selected D10 boundary, the three newly introduced diagnostics are routine technical validation copy, attributable to the maker/review, not founder-authored words:

| Exact text | Behavioral basis and classification |
|---|---|
| `An approval artifact is missing required hash inputs.` | Tests existence of the13 fields the unchanged encoder accesses. Routine; states absence without inventing a policy or an outcome. |
| `An approval artifact has invalid text hash inputs.` | Requires strings for the four values the existing encoder directly encodes. Routine; no supplied values are exposed. |
| `The approved snapshot identity is not a UUID.` | True for the caught Python UUID parse failure. Routine for that branch; it does not establish PostgreSQL compatibility, as this finding proves. It must not be reused to describe a valid but unsupported UUID spelling without revision. |

`An approval artifact must be an object.`, `The correction artifact format or origin is unavailable.`, and `The correction artifact origin is not in its canonical typed form.` are exact inherited messages whose exception subtype changes. Their predicates retain the existing object/version/canonical-origin requirements; routine diagnostic classification still fits. The pure `artifact_origin` validation messages forwarded by the new narrow wrapper (`A correction artifact requires its exact origin and target anchor.`, `A correction source identity must be a UUID.`, `A correction source index must be a signed SQL integer.`) describe existing checks, expose no supplied values, and likewise remain routine. The notice-ID prefix and existing `record_refused` response classify the failed record, not delivery or human attention. This review does not enact D10 or ratify any inherited consequential prose.

## Frozen subject and limits

- Manifest: `1ac241aeb7e1f1386e4e3918cb5fbb77a1f53e25e12660288ab3dd93e17c91a8`.
- Own delta: `cd091aa18bdee87a138bc333849cbe90db92d96726f2c2351008684c15f817fb`.
- Cumulative62: `deb62ecf6e2296fe10d3a97f68b1eb4a6c9202429605ddc24603330f2a3eb71c`.
- compose: `37fe1af3c688b50fcd453bbc11f27af8855da561653739cbcb622a086c454f32`.
- send: `67c9bb05f1752bf7b838da0dc38020afc846ff5bc0d37be3705a26fb3bda6f8a`.
- New isolation tests: `25647b59398783000a4dc7aa9ce5292f8a2e3d4ed6e5b9f6ad0a9290bbda3b06`.
- Recovery tests: `252fad65964b40a947b8e8cac68bac3ce192fbc0c63d6a7d663e99f70a84ac41`.
- Controlling independent probe: `probes02.py`, `5bc3089e3771acec95f1564542dda1b3eb4dacf576d05c0a43a01f87572ea9a7`.
- Controlling capture: `pg04/results.json`, `751a2ed58973f17e4953ec617a6011957c4c80d04bf54b4c0fc64b2932d3a169`.

The original v2 refusal report remains unchanged (`99585f9d0a65d3ca068ada378254c77f43f2f8d5a11e5550064b93487aa20a02`). The separate strict post-entry wire/event P0 remains controlling for full dispatch: its prior three actual failures are preserved; `run_send`, `_begin_delivery`, and `_move` retain their exact ASTs from that failed subject. I did not rerun those unchanged failures or approve all62 inherited targets. Current migration numbering, complete poison remediation/paging, ambiguity reconciliation, all initial artifact consumers, real providers, full AC-2/AC-10, full oracle, and landing remain unqualified.

NOT SAFE TO LAND
