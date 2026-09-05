> **⟢ 2026-09-02 · ARC 3b OF THE BACK HALF LANDED — A LATE ACKNOWLEDGMENT ON
> THEIR CLOSE IS WALKED TO `work_done`, KEYED ON THE SEAL.** The residue arc 3's
> door found: when their record closed the work order BEFORE the owner
> acknowledged, `record_poll` correctly left the card at `owner_assigned`, and the
> owner's later acknowledgment fired `resolve_ack` and nothing more — the card sat
> at `acknowledged` under a closed projection forever. Merged as PR #88
> (`177c234`) after gate GREEN, CI GREEN, and an independent door that returned
> twice: once on the build, once on the two edits it prescribed. **THE RULE:**
> `assign/store.py::acknowledge` reads the card's latest work-order row and, when
> it is `closed`, the most recent `workorder.closed` seal for that order; it walks
> `resolve_start` then `resolve_work_done` in the ack's own transaction, under the
> FOR UPDATE card lock already held, ONLY when that seal's actor is
> `workorder.record_poll` — their record. Our own `close_work_order` seals the
> actor `workorder.close` and leaves a row-identical `('closed', false)`; it walks
> nothing, and a twin test exists solely to guard that — **F-008 stays untaken.**
> An abandoned release walks nothing: the door drove six ways that an abandoned
> order can never carry a `record_poll` seal (0042's CHECK, `NOT abandoned OR
> their_ref IS NULL`, refuses a forged `their_ref`; `record_poll` refuses an
> uncrossed row). The maker's own sabotage and the door's own mutations, on both
> the first bytes and the landed ones, made the own-close twin FAIL — the guard
> works. **NOT MINE:** the brief I wrote mandated an `abandoned = false`
> predicate; the door proved it redundant and it was deleted before landing —
> prefer deletion; the seal actor is the single discriminator. **WHY THE SEAL IS
> READ FROM `event_staging`, NOT `spine.events`:** `_seal` stages there; the fold
> is a later act that marks `folded` and never deletes (the runtime role cannot
> even `DELETE` or `TRUNCATE` it, driven under `SET ROLE spine_app`); the door
> drove the race — an ack that beats the fold walks, and so does one after it —
> where a `spine.events` read would have silently missed the seal. **REACH, SAID
> PLAINLY:** the own-act acknowledgment route exists (`console_api`, `POST
> …/assignments/{id}/acknowledge`, through the alias `acknowledge_assignment` —
> one door's grep missed the alias and reported zero callers; corrected here);
> the walk is fed only when the latest work order was closed by `record_poll`,
> which has zero production callers until Phase 2's tracker. **DOCKETED, P3 (the
> door):** the latest-row read orders by `created_at`, which is transaction
> start; a non-autocommit caller inside a long-open transaction could order a
> closed sibling above a live one — no production caller has that shape today;
> `ORDER BY (state <> 'closed') DESC, created_at DESC` cures it in one clause
> when a caller appears. **THE ORPHAN CONTAINERS HAVE A CANDIDATE CAUSE, IN THE
> HARNESS (the maker observed, the door read precisely, I re-read):**
> `packages/spine/tests/db_util.py::stop_db` is a bare `_run(*_RM, CONTAINER)`
> whose `docker rm -f -v` exit status is never read — `_run` returns the
> completed process without `check`, and `db_util.py:64`'s returncode test is
> `start_db`'s, on `docker run` — so a failed removal returns normally from
> `tearDownClass` and leaves the container AND its anonymous volume (the `-v`
> that file added was itself the cure for a measured volume leak, per its own
> comment): a guard whose silence and success are indistinguishable. Candidate,
> not cause: consistent with the roster of `spine-intake-test-pg-*` containers up
> for hours, but this campaign also killed agents outright — the session cap, a
> process exit — and a killed process never reaches `tearDownClass` at all; which
> cause made which orphan is not measured. Test infra, outside this arc's law; a
> one-line loud-failure check is docketed. **ALSO IN THIS LANDING:** the F-009
> inventory clause moved from the file's tail into Batch 2 beside F-007 and F-008
> (my window script's filing error); one driven sentence added to F-009 option
> (B) — `sms_inbound` already treats a bare `YES` as a START synonym, so the
> natural affirmative reply is pre-empted by consent handling; and the arc-3
> banner's "admitted from `status_synced`" for `close_work_order` corrected: the
> code admits from `("linked","status_synced")`. The door's figures (seven
> interleavings, sixteen legacy scenarios) are the door's, per its report.
> **NEXT: ARC 4a — OPERATOR ATTESTATION, the verification FLOOR and the loop's
> first true ending (work_done → verified_resolved).** The ⟢ arc-3 banner below
> stands; this supersedes it as the pointer.
