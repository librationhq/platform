# Orchestration lease successor — independent source delta

T0/off-cliff review, no target import or execution. I authored none of candidate02. Read with preserved candidate01 review `a87aa32e5d8a59bec94d8fadeb4c539c5e97593aad681b48bbcca1a9dcc7a820`.

**R1 is addressed in source. No new material defect found in this narrow delta.** The held-lease/conclusion/tail race and balanced lease release still need actual composed regression evidence; this is not runtime or landing approval.

| Artifact | SHA-256 |
|---|---|
| Pipeline candidate02 | `6c80bf368e17197a444962bdd56610b81c498a6519cc1cd661f56df148c2772c` |
| Walk candidate02 | `800fb6ed708e9c92e8ef010f4d12ce6ab4da5601243ea6aa8d9662182276c0f5` |
| Worker candidate02 | `2921bc16927dd5be425d4b9118dcf6d15787d157e6d08cdfc2cd72e59982bba7` |
| `BINDINGS-v2.json` | `98bf1d1ce70b7abe567924f05423c5db2a40d803aba02685d2bc488fa6f08ec6` |

I verified all exact original/candidate/patch bytes and read the complete deltas in their surrounding source. Pipeline changes only `_card_lease`'s actual try-lock-busy exception to a new `PassInProgress(ValueError)` subclass. Walk validates its persistence entry and holds the same session/card lease across the existing `run_pipeline` call and the deterministic tail, including its actual owner commit and close. The inner pipeline acquisition uses the same connection/key; its finally releases its acquisition while the outer finally retains responsibility for the surrounding interval. Existing returns and exception exits remain inside that outer owner.

Recovery now takes that same card lease before connecting/opening its short admission transaction. Thus it cannot use a still-live walk's committed conclusion while the outer lease is held. Both recovery and normal walk preserve lease→source-admission ordering. The worker catches only typed busy outcomes and moves to the next card: it does not count success, log an ordinary error or start a second pipeline after a busy recovery. Other exceptions retain their existing failure paths. The new exception remains a ValueError for existing callers expecting that superclass.

Static source inventories show only `_card_lease`, `understand_route_and_draft`, `_recover_sealed_strand_owned` and `_understand` changed, plus the new exception and required imports. All candidate01 source-identity, selected-map, sticky deadline, finalization and current-source/receipt checks remain unchanged. Recovery is still the ruled advance-only action; no automatic routing or new retry authority is added.

Required discrimination is an actual live outer lease with a committed current conclusion: another worker must defer without moving the card or calling a provider, the original owner must finish its tail, and the full lease must be released on both success and exception. A genuine released-lease stranded conclusion must still recover narrowly. Test source and the separately prepared retained helper/schema/run closure must be frozen and independently reviewed before any execution. Candidate01's historical observation/partial-map and source-quality/authority distinctions continue to bind; no universal protection for arbitrary direct private-helper calls is claimed.
