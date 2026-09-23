# Candidate04 source follow-up

T0/off-cliff, independent source review; no execution. Candidate03's earlier limited approval remains historical: the subsequently identified cross-appeal staging-reuse defect was not covered by that approval. It does not establish candidate03 as a complete replay solution.

I read the complete candidate04 (`8b137ab2dd40ee37f40aa696a022feba2d9eb05cf480d2961f83e2f50b17a2cb`) and its exact diff from candidate03. The only change is a tenant-wide lookup for prior use of the selected staging UUID by another appeal, refusing before the existing per-appeal replay check or inserts.

**The reported A-to-B reuse path is cured by source reasoning.** `_source` first checks the currently selected staging payload and holds its SHARE lock. Under the required owned READ COMMITTED transaction, a payload update that moves the source to B must wait for A's use to commit; B's subsequent prior-use query can then see A's revision and refuse. Two readers cannot simultaneously validate one unchanged payload as two different appeal IDs. Same-appeal answer/correction pairs remain legitimate uses of one source. This relies on the documented trusted writer/transaction composition, not a new SQL uniqueness or authorization claim.

No further source issue was found in this delta. Candidate04 receives bounded Python source approval; source03's JSONB concern-comparison cure and the earlier debt, origin, savepoint and structural-authority limits remain intact. SQL v4 was not yet available during this review, so its index change and the eventual complete runtime binding remain pending.

I also read the full draft `run_db.py`, SHA-256 `90381137fa16f821864f7138d52d06a26c1fd963191fb39eaaddad412dffac67`, and compared it with the reviewed member-action runner. It changes the fixture/test/role scope and worker to 4336/localhost:9837, removes unused session environment entries, and retains the same guarded drift, recorded cancellation, process-group reaping and labelled cleanup mechanics. Its manifest hash is still a placeholder; final SQL, imports, tests and manifest must be reviewed before execution approval. No runtime result is claimed here.
