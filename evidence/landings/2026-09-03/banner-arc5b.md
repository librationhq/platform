> **⟢ 2026-09-02 · ARC 5b OF THE BACK HALF LANDED — A DECLARATION REVOKED
> DURING A HOLD NOW WITHHOLDS AT RELEASE; THE ROSTER-MOVED CORNER HAS ITS
> WITNESS.** Arc 5's door found it as its finding F-1: the mint in
> `notify/send.py::run_send` derived the withdrawn set from the notice's
> signed traces — their `reason_refs` joined through the guarded mirror to
> `spine.declared_dependencies` twice, every signed person and those whose
> declaration is not revoked — and minted a revoked member's row
> `endpoint_suppressed`/`declaration_revoked`; the drive called the consent
> helper with no withdrawn set, so a member who revoked during a quiet-hours
> hold was sent the message at release. Canon's own words in
> `criteria/people.py`: A REVOKED DECLARATION DOES NOT NOTIFY (E10.6). Merged
> as PR #94 (`1452382`) after gate GREEN, CI GREEN, and one independent door
> that returned SAFE. **THE RULE:** the derivation moved verbatim, its law
> block with it, into `_signed_audience`, which returns the signed people, the
> live members and the withdrawn; `run_send` calls it and keeps the count belt
> it always had; `_drive_queued` reads the signed snapshot's
> `inclusion_traces` by primary key from the artifact's `snapshot_id`
> (refusing a notice whose artifact names no row, with the mint's own
> sentence), calls the same helper, and passes the withdrawn set to
> `_consent_why`, so a revoked member's held row moves `queued →
> endpoint_suppressed` with `declaration_revoked` as its detail and
> `delivery.endpoint_suppressed` sealed in the same transaction, never
> reaching the adapter, counted as `withheld`, and opening no last-inch task —
> `restore_reach.py` is untouched, and `declaration_revoked` sits in its ended
> set, not its surviving one. The two release and resume comments that said a
> withdrawal is not re-derived are struck and amended in place. **THE CLASS
> QUESTION, DRIVEN BOTH WAYS:** a revocation is honored regardless of the
> notice's class, at the mint and at the drive, by the order of the branches
> in `_consent_why` — the withdrawn branch precedes the override branch. The
> maker's mutant that made the withdrawn branch respect the override made the
> drive send on an urgent notice while the mint still withheld under the wrong
> word (`no_endpoint`, because the mint never looks up a withdrawn member's
> contact); the door's own mutant that swapped the first two branches reddened
> only the mint. Branch order alone protects the drive, and the urgent-resume
> witness guards it. **THE CORNER:** the roster-moved case arc 5's door found
> load-bearing and unwitnessed — a held row minted to a number the roster
> later moved away from, a STOP heard on that old number — now has its
> witness; the mutant that makes the drive ask the live address sends to the
> stopped number and fails it alone while arc 5's seven witnesses stay green.
> A row whose live contact vanished with no successor still sends to the
> frozen address, as HEAD did: F-011 untaken. **THE DOOR'S DRIVES, per its
> report:** on HEAD the maker's seven witnesses fail five ways by the adapter
> receiving the revoked member's number; on the final bytes 486 tests across
> thirty modules pass as the runner printed them — twenty direct importers of
> `send.py` by the door's definition (seventeen test modules, the new one
> among them, and three production modules; aliased imports caught) plus
> second-order neighbours; six maker mutants re-driven on the final test names
> and two of the door's own; a mutant that adds `declaration_revoked` to the
> last-inch survival set opens a task for the person who left, so the absence
> is the survival set's doing; the drive reads the same sealed traces the mint
> read — the snapshot store is insert-only (0006), the approval pointer is
> sealed after approval (0106), and both reason stores refuse deletion (0051,
> 0054/0055), so the two sets can differ only by a revocation; a seal failure
> rolls the row move back; a beat and a manual resume on the same due rows,
> three runs, produce one send, one withhold seal and no deadlock, the resume
> winning each time — the door hedges that the other winner was not exercised
> and expects symmetry from the shared CAS; consenting scenarios are
> byte-identical to HEAD except the statement counts. **THE DOOR'S FINDINGS,
> its own:** the drive's revocation window is the STOP window's twin but
> loop-long — the same class, a longer duration; a residue named, not cured (a
> not-exists leg on the sending CAS would be the cure if ever wanted); the new
> no-snapshot refusal is unwitnessed in the maker's module, the door's probe
> covering it; pre-existing and docketed: any of the driver's five refusals —
> four before this arc — escapes the sweep, reaches the beat's organ as an
> error, and because the sweep orders oldest-due first the broken notice heads
> every later sweep, stranding the campus's held rows until fixed by hand;
> three statements now run per drive call with nothing due (the door measured
> a fully-held mint at 43 statements on HEAD and 46 here), an optional
> one-line guard; the primary-key lookup's ordering after the artifact
> refusals is honest; a count belt at the drive would catch nothing the stores
> do not already refuse. **REACH, PLAINER THAN ARC 5 SAID:** the release path
> has zero production executions until an adapter is passed to the worker's
> beat (arc 5), and the door verified, by the route table and the worker's
> organs, that NO writer of a declaration or of its revocation exists in
> production — the E10.6 surface has readers only; `fix_plan.md` records the
> affected-person path as a future lawful door, noted and not built (C2-3, per
> the door), and nothing in FORKS.md or the inventory names the revocation
> act. A canon promise with no writer: on his desk. The maker's own counts —
> 342 tests, 22 importers — the door could not re-derive under any definition;
> the maker had hedged the first as a count it computed. **THE KILLED-GATE
> PATTERN, MEASURED AS FAR AS IT CAN BE:** this arc's own code gate was the
> first code gate killed at step 4, verifying, with nothing landed (the files
> left staged, no branch, no PR); its retry landed clean. Before it, three of
> the six ledger gates #83 to #93 had been killed the same way on their first
> run — #85's, #87's and #93's — every retry clean, and none of the six code
> gates #82 to #92. Measured by each capture file's birth and last write: a
> killed capture's last write is the web build's finish line, 28 to 31 s in —
> the next line a successful run prints is the oracle's own header — and its
> death is not timestamped; the ARC 5 ledger's killed run was born 526 s
> before its retry, my turn's latency included; the thirteen successful gates
> #81 to #93 lived 528 to 575 s and this arc's retry 606 s, past the shell
> tool's documented 600 s maximum: the ceiling candidate is contradicted, not
> confirmed; the cause is not measured. **ALSO IN THIS LANDING:** F-011's four
> migration credits read 0070/0073; the #93 records door read the migrations —
> 0070 added the address column and guards only the state edges, 0071 first
> refused an endpoint rewrite, 0072 enumerated the whole tuple, 0073
> generalized it — and all four are struck and amended to 0071–0073. That door
> said the span occurred twice; the file holds four, and the window's own
> assertion refused until the count was mine. **WHAT I GOT WRONG:** the ARC 5
> banner says 297 tests across the 23 modules that import `send.py`, relaying
> the arc-5 door's defined count — sixteen importers plus seven named
> neighbours — as if it were the importers; the migration credit I wrote into
> F-011 was off by one; my first F-011 edit re-matched the text inside its own
> insertion (a sentinel pass cured it); I asserted a door's count of my own
> spans; the killed gate's retry guards were first written against the
> worktree diff, which a staged tree would have failed. Process claims no door
> can re-derive — doored once; the maker's regression waited for its own end
> mark — are mine. **NEXT: HOLD.** Every remaining arc waits on him: F-009 and
> the seating act (4b/4c/4d), F-010, F-011, the ambiguity sweep's number and
> the L6 widening (D-15), the dead-letter's ceiling and page target (D-16),
> F-007, F-008, the SMS adapter, and the E10.6 declaration and revocation
> writers. The ⟢ arc-5 banner below stands; this supersedes it as the pointer.
