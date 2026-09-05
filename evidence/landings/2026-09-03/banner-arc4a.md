> **⟢ 2026-09-02 · ARC 4a OF THE BACK HALF LANDED — OPERATOR ATTESTATION, THE
> VERIFICATION FLOOR: A CARD REACHES `verified_resolved`.** The first act in
> this tree that moves a card past `work_done`, and the loop's first true
> ending. Merged as PR #90 (`0051dfb`) after gate GREEN, CI GREEN, and an
> independent door that returned twice: SAFE with four corrections on the
> build, SAFE on the corrected bytes. **THE RULE:**
> `packages/spine/verification.py::attest_verification`, reached through
> `POST /cards/{card_id}/attest-verification` (`console_attest_verification`,
> guarded by `require_operator` as its siblings are; the actor is the session's
> handle and nobody the body could name). One transaction, card lock FOR
> UPDATE first: the `reason_code` is validated against the six rows of kind
> `reason` in `spine.verification_params` under `verification-map/v0` — read
> as data, never a Python literal (the door inserted a seventh row and it was
> accepted; deleted one and the refusal named the five that remained); the
> card's leaf is read from its newest `claim.ratified` or `claim.reratified`
> seal in `spine.event_staging`; the leaf's `default_class` is read from
> `spine.verification_map`, and a leaf with no row (`unknown`) is refused; a
> mapped class that is not `operator_attestation` is a WEAKENING, refused
> without a typed `override_reason` and recorded with one as
> `override{old, new, actor, reason, evidence}`; then `verification.class_selected`
> is sealed and `commit_action("resolve_verified", …, expect_base="active",
> expect_resolve="work_done")` stages `verification.confirmed` from the
> model's own REFINEMENT. Evidence is sealed as typed; blank or invisible-only
> evidence is refused at the route (422) and at the store. This is the first
> reader of either map table and the first producer of any `verification.*`
> word. **THE SEATING, CAUGHT BY THE DOOR:** the maker classified the two new
> words MIXED; the door drove that nothing at runtime reads that set — what
> binds is `store/fold.py::HUMAN_ACT_LITERALS` — and that, unseated, an
> `_actor`-less staging of either word folded as `system_job`, unattributed:
> the F5 shape, for the act that ends a card's work, whose only producer is a
> human. Both words are now seated HUMAN on `claim.ratified`'s precedent
> (HUMAN until a machine producer exists); the door drove the seating side by
> side with that precedent — an unattributed staging quarantined by name, an
> explicit `system_job` actor folded faithfully — and D-058's machine halves
> (a ride-back promoted to a sample; a sample confirmed on the completion
> floor) are arcs 4b/4c, which re-seat with their producer and evidence. The
> maker's MIXED reasoning is struck-and-amended in place, not erased. **THE
> FIRST ENDING, DRIVEN:** through the real route, a card at
> `('active','work_done')` becomes `('active','verified_resolved',…)` with
> protect untouched; chain `claim.ratified, verification.class_selected,
> verification.confirmed`; both words folded as the named human. Readers of
> `verified_resolved` downstream, per the door: `statespec/explore.py`'s
> invariant I3; `model.py`'s `resolve_pending_proof` guard (no producer);
> `closed_unverified`'s guard reads `work_done`, so a verified card can no
> longer take that exit; the queue views select the axis for display only;
> `web/src/console/lexicon.ts` maps both words to null, so the ledger renders
> them RAW until his sentence. **REACH:** the route is the act's only caller;
> `require_operator` admits any witnessed operator of the campus — there is no
> per-seat authorization on this router, a second seat attests in its own
> name, and 401 is what a non-operator gets; a blank actor is impossible
> through the route (0092's handle CHECK admits printable ASCII only), so the
> store's blank-actor guard witnesses non-route callers only. **THE TUPLE
> GUARD, A CHECK THAT COULD NOT FAIL:** its mutant survived the maker's nine
> witnesses — `commit_action`'s CAS refused in the same sentence shape and the
> transaction rolled the staged seal back; the door drove that deleting the
> guard yields the wrong sentence and register (an unratified off-tuple card
> would be told it has no ratified class), so it stays, now with the one leg
> that makes it a check. **DISCLOSED AS UNENFORCED, AT THE SITE (five):**
> §5.4's words, verified verbatim by the door — "the floor, never the default
> where a person can be asked" — cannot be enforced until the ride-back send
> exists (arc 4b, waiting on F-009), and no reachability check was invented;
> the two-evidence-legs rule for safety-adjacent or contractor-maintained
> assets is marked by nothing in the map (`verification_map` is
> `(release_id, leaf, default_class)`; the `floor` rows are sample completion
> floors) and rests on the operator; floor-1 scrutiny for a weakening reuses
> §5.2's override shape (named human, typed reason, old and new recorded) and
> claims nothing more; a card with no ratification seal is refused with its
> own sentence; an in-flight notice does not block the edge (confirmed against
> §5.9; witnessed). **F-010 OPENED (FORKS.md, below F-009):** the door drove a
> machine-routed card — no `claim.*` seal; the live path `worker.py` organ 1 →
> `walk.understand_and_route` — to `('active','work_done','impact_assessing')`
> and found it has NO lawful exit: attestation refuses it, `ratify` refuses it
> at `active` (§5.9 admits `('triage_review','triaged')`), and neither
> `understand.pipeline_completed` nor `route.resolved` carries the leaf, which
> lives only in `ai_runs`. The maker's hedge, verbatim: "Since D-137's
> two-phase landing very nearly every production card is operator-ratified, so
> the residue is narrow; it is the founder's to widen, not this act's to guess
> past by reading `ai_runs`." — the door could not re-derive "very nearly
> every"; no production ratio exists in the repo. The build takes neither
> option; his. **THE DOOR'S FIGURES, per its report:** `spine.verification_map`
> for the taxonomy release, by `default_class`: 18 `affected_sample`, 6
> `operator_attestation`, 12 `reporter_ride_back` over 36 rows against 37
> leaves (only `unknown` unmapped); the app's resolved console route table 40
> at the tree against 39 at HEAD; an 18-scenario legacy probe of the door's
> own design with 0 write diffs and 0 message diffs off the arc's path;
> concurrency driven (two operators on one card — one wins, one refused, one
> pair of seals, no deadlock; attestation racing `record_poll` both ways);
> seven suites, 169 tests, OK as the runner printed them. **RESIDUES,
> DOCKETED:** the store accepts a TAB inside evidence where the route refuses
> it (the siblings' shared plain-line edge); an `override_reason` offered on a
> floor-class leaf is refused with a 409 — the maker's invention, harmless
> with a clear sentence, a trap for a client that always sends the field —
> noted for the 4b console arc; `lexicon.ts` needs his two sentences;
> `tests/test_console_holds.py::tearDownClass` never calls `stop_db`
> (pre-existing; both agents reaped only their own container);
> `workorder/store.py::close_work_order`'s docstring still narrows its admitted
> states to `status_synced` (the 3b records door's observation; the code
> admits `("linked", "status_synced")`); `db_util.py::stop_db` never reads
> `docker rm -f -v`'s exit status (3b). **WHAT I GOT WRONG:** the 3b banner
> rendered that tuple as `("linked","status_synced")`, a space dropped inside
> a span presented as the code's own; my 3b window script's read-back label
> said expect +4 −2 for an edit whose true shape was +3/−1; my 4a brief did
> not anticipate the fold seating — the door did; and my read-back of the 4a
> landing message refused a sound message because its verdict sentence had
> wrapped across a line — the LINE-WRAP class, again. Process claims no door
> can re-derive (the door returned twice; the maker's one resume) are mine.
> **NEXT: ARCS 4b/4c/4d — the ride-back, the sample, the 72h window —
> WAIT ON F-009 AND THE SEATING ACT; THE MACHINE PATH'S ENDING WAITS ON
> F-010.** The ⟢ arc-3b banner below stands; this supersedes it as the pointer.
