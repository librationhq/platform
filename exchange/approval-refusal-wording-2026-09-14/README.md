# Approval refusal wording — finite correction

T0, off-cliff exchange preparation. This is a proposed delta on the frozen
approval-integrity candidate, not a product edit, new approval policy, enacted
D10 grant or landing. Two product files are proposed; source and candidate
digests are in `source-manifest.json`.

The existing mismatch refusal infers a changed notice/audience and says
“Nothing was approved.” The mismatch can instead follow key rotation or an
actor/notice binding change. The predicate establishes only that this attempt
recorded no approval. The exact correction was already proposed in
`~/Work/libration-campaign/BUILDOUT-WORDING-DECISION-2026-09-14.md`,
“Related wording correction and complete inventory”:

> This review cannot be used for this approval. This attempt did not record an approval. Review it again before confirming.

That packet classifies it as a factual cure within existing server-detail
rendering. It is distinct from the six explicitly founder-approved frontend
candidates; this report does not invent a seventh exact-copy ratification.
The server's predicate, locks, status code, authentication and writes are
unchanged. The change precedes every approval write in this attempt.

`candidate.patch` contains the proposed sentence and strengthens existing
regressions. `prepare.py` derives that finite patch with exact replacement
checks. `run.py` loads only the candidate compose module and modified test module
in memory; all other implementation, fixture and migration bytes come from the
existing worktree. It does not apply a patch or copy protected directories.
Current unlanded migration 0124 is used by the existing approval test harness;
that is fictional candidate verification, not release-runner qualification.

The three relevant tests were first driven against unchanged compose. All three
failed on the old misleading sentence after their database assertions passed:

- Key rotation: the newly opened view is identical, and the refused attempt
  adds no approval, notice approval reference or approval event.
- Wrong notice: a valid approval on the first notice remains unchanged while a
  request using its commitment for the second notice records no approval there.
- Changed operator: the notice view remains identical; a different actor must
  obtain a fresh review.

Then all **15 tests** in the existing approval-review module passed with the
candidate, including actual PostgreSQL concurrency, event-write rollback,
private opening/export and exact-artifact approval checks. The old concurrency
assertion now matches the corrected attempt-scoped statement; the measured lock
wait and unsigned-state assertions remain. This is one focused module, not the
full oracle, browser usability, assistive-technology, deployed authentication,
or production database qualification.

Both invocations used Python 3.14, existing dependencies and a dedicated local
PostgreSQL worker, `SPINE_TEST_WORKER=4117`, bound only to
`127.0.0.1:9618`. Before use, the driver checked that the exact container identity
did not exist and that the port was available. Docker startup was constrained
to the already-local image (`--pull=never`), 1 GiB, two CPUs and 256 processes.
Only the owned container was removed, and absence was checked after both runs.
The existing FastAPI/Starlette httpx deprecation warning is retained in captures;
it did not cause a test failure. No provider call, real data or purchase occurred.

`verification.json` binds the patch, driver, generator and both raw test captures.
`git apply --check` passed against current frozen source. No source/index/ref,
canon, reserved act or parked package was changed. Prior approval reviews cover
their old bytes; this delta needs fresh independent review and integration
verification. The known D10 oracle refusal is not cleared by these tests.

Recorded stop: candidate frozen for independent review. No gate, PR, deployment
or automatic landing is armed by this report. Q11/Q12 remain deferred at their
specific dependent gates; doctrine's HOLD remains the founder's.

Independent review completed: both `independent-review-one.md` and
`independent-review-two.md` approve the exact two-file delta. Their SHA-256
values are `136d409233235a5938922a7a0a5295298ca0d567174fc58233ca1b3ad516ac24`
and `dc38d89574774471eaf4b711a85513d7618a29e7368633a3a40b8b81db6eebb0`.
Each independently reconstructed the patch, checked its manifests and verified
that the product AST changes only one string constant. Each inspected the
actual predicate, transaction, API mapping and strengthened test evidence;
neither claimed an additional PostgreSQL run. Both bounded approvals preserve
the separate full-feature integration, oracle and landing obligations above.
The patch and candidate source hashes remain unchanged.
