> **⟢ 2026-09-02 · ARC 5 OF THE BACK HALF LANDED — A STOP RECORDED DURING A HOLD
> NOW STOPS THE SEND AT RELEASE.** The record's D-24 (F-22), door-upheld in the
> blind investigation: `notify/send.py::run_send` read each contact's opt-out
> and the live endpoint suppressions only in the dispatch transaction, so a row
> minted `queued` under quiet hours and later driven by `release_deferred` (or
> `resume_send`) through the shared driver `_drive_queued` was sent to a member
> who had texted STOP during the hold — release re-verified only the hold
> epoch, and its own comment said suppression was not re-derived there. Merged
> as PR #92 (`c7f4178`) after gate GREEN, CI GREEN, and one independent
> door that returned SAFE. Canon's legal floor — §5.6a's words, verified
> verbatim by the door: "opt-out honored ≤10 business days by automation" —
> was not breached; the code's own promise in `run_send` (Q-37: the STOP we
> heard still stops the send) was. **THE RULE:** the consent decision is
> extracted from `run_send` into one helper, `_consent_why`, and both the
> mint and `_drive_queued` call it — the member belief by member and channel,
> the live endpoint suppression for exactly the endpoints in play, the
> emergency override read off the notice row (0086), the harm-correction veto,
> the four-way why; at the drive the suppression is checked against the
> address the bytes would go to, the row's own. A row whose endpoint has since
> stopped moves `queued → endpoint_suppressed` through the edge 0089's
> `delivery_moves_are_lawful` already admits, by a CAS UPDATE with the why as
> its detail and `delivery.endpoint_suppressed` sealed in the same
> transaction; it never reaches the adapter; the release and resume returns
> count it as `withheld`. The emergency exception behaves at the drive as at
> the mint: an emergency's row still reaches a stopped endpoint; a
> harm-correction's row is withheld and the last-inch task opens for a named
> human; a START after the STOP lets the release send. No migration, no new
> state, no new literal; `plan_channels` untouched; the two comments that said
> suppression is not re-derived are struck and amended in place. **REACH (the
> maker's finding, re-derived by the door):** `worker.py::beat` registers the
> dispatch organ on an adapter seam whose label says no provider exists at T0;
> `organ()` returns unconfigured when that seam is None; `main` calls
> `run_forever` without an adapter; nothing outside tests passes one — so the
> release path (and `run_send` itself) has zero production executions today,
> and runs on every beat from the day an adapter is passed. `resume_send` has
> no runner. **THE DOOR'S DRIVES, per its report:** on HEAD the maker's seven
> witnesses fail five ways by the adapter receiving a number that said STOP;
> on the final bytes 297 tests across the 23 modules that import `send.py`
> pass as the runner printed them (the door's own tally script first said
> 296 — it missed a singular `Ran 1 test` line, and the door caught its own
> script as a claim); nine mutants plus a seal-drop of the door's own redden
> their witnesses, the seal-drop on the seal assertion five times; the trigger
> refuses the move from `sending` or beyond; a seal failure rolls the row move
> back; a lost CAS race is refused in `_move`'s sentence and sealed as
> `delivery.release_refused`; a beat and a manual resume on the same due rows,
> four iterations of six, produce no double send, no double seal and no
> deadlock; a legacy probe of the door's design finds every consenting outcome
> identical to HEAD except the returns gaining `withheld: 0`; the window
> between the drive's consent read and a later row's send is the mint's own —
> the maker's docstring, as the door quotes it: "a STOP that lands between
> this read and a later row's send is the same window the mint has always
> had, and the next pass that meets the row — there is none for a sent row —
> is not a cure for it". **F-011 OPENED (FORKS.md, below F-010):** the door's
> corner c4 — a row whose live contact vanished during the hold (superseded
> with no successor, no STOP) is still sent to its frozen address, as HEAD did;
> whether the roster's later word about a person's address outranks the row's
> frozen column (0070/0073, per the door) is his. **DOCKETED AS ARC 5b, the
> door's F-1 and F-3, buildable without a ruling:** a declaration revoked
> during the hold is still driven at release — `declared_dependencies.revoked_at`
> is read only in `run_send` — and the competitor to the maker's hedge that
> this is audience resolution, not consent, is the module's own words, as the
> door quotes them: "a revocation that only bound future assessments would be
> a lie to the person who performed it" (`run_send`) and "A REVOKED
> DECLARATION DOES NOT NOTIFY" (`criteria/people.py`) — the same promise one
> word over; and the roster-moved corner c1 (the row carries the old number,
> the live contact moved, the STOP came on the old one) is the load-bearing
> case for checking the row's own address and no repo witness pins it — the
> door's mutant that made the drive ask the live address instead sent to the
> stopped number while the maker's suite stayed green. **PRE-EXISTING, per the
> door:** a sweep losing a CAS race writes a release-refused detail onto rows
> still queued, and the winner then carries that text onto sent rows (F-4);
> the withhold's CAS-miss sentence copies `_move`'s verbatim (F-5);
> `tearDownClass` never calls `stop_db` in `test_send_deferral`,
> `test_consent_carveout`, `test_channel_suppressions` (the `test_console_holds`
> shape). **ALSO IN THIS LANDING:** F-010 option (A) named `walk.py` as the
> sealer of `route.resolved`; the #91 records door read that `walk.py` hands
> the leaf to `route/apply.py::route_card`, which builds and stages the seal —
> struck and amended in F-010 (A) and in the inventory clause; the fork is
> unaffected. **WHAT I GOT WRONG:** I told the maker its regression had ended
> on a harness note, in the same response as my own measurement showing the
> runner alive — the maker checked the process table, refused the premise,
> and carried my claim beside it, which was right; my sha check of the
> maker's files used a zsh word-split that never happens, so it compared two
> empty names and printed a mismatch against nothing; F-010 (A) named the
> caller as the sealer; and the 3b-window class recurred as a read-back label
> in this window's script (+54 written for a +55 edit, corrected before use).
> Process claims no door can re-derive — doored once; the maker's one resume
> that was mine to send and its regression that was still alive — are mine.
> **NEXT: ARC 5b — the revocation at the drive and the c1 witness — then HOLD;
> everything else waits on him.** The ⟢ arc-4a banner below stands; this
> supersedes it as the pointer.
