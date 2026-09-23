# Founder rulings followed through — 2026-09-15

T0/off-cliff. The founder directly instructed the migration rename, amendments
to three unpublished commits, and symmetric non-checker merge authority in
this session. Root read the full execution note at
`/Users/deepankerseth/Work/libration-campaign/execution/NOTE-FROM-CLAUDE-CODE-2026-09-15.md`.
The separate rulings draft was read from existing commit1409613, not from any
parked package. Its text still requires its own enactment before a landing
cites it; this follow-through rests on the founder's direct instruction.

## Completed changes

- Renamed the untracked review-opening migration from0124 to0125 and changed
  its schema_migrations self-record to0125. SQL otherwise remains identical.
- Updated the live approval-review test's ledger-version assertion to0125.
  The first progress message called this a comment; inspection established
  it is an executable assertion, and the next update corrected that account.
- Searched all modified and untracked, non-ignored files with literal `rg`
  for0124 before the amendments and again after the rename. The two inventories
  retain paths, line numbers and occurrence counts, without copying matched
  content. Afterward no match remains in live db/packages/web work. Matches
  remain in historical evidence, frozen candidates, their replayers and this
  explicit correction record. Those bytes were not silently rewritten.
- Added contiguous final-paragraph Landing-Basis, Co-Authored-By and
  Codex-Session trailers to each of the three unpublished commits. Each names
  its existing retrievable red-first capture and explicitly makes no green
  landing claim. `git interpret-trailers --parse` returns exactly those three
  trailers for every replacement commit.

| Original commit | Replacement |
| --- | --- |
| fb89a80f618befdc7589ac3b96b7b7b25a513595 | 48b3956fae84e7c89f5afac22817042895790402 |
| 33c8c225c982054a55cc72dbd7b52fdd0af746ae | 1d99dc4a50eca461079f31da2d79ea96437dd55c |
| 8cdf05de0c1f59aa5f3cbb9bbba02f378873e233 | 7b2f5f7a5f1c230373f133936f296d798b8226d1 |

Every corresponding tree is identical; original author identity/date is
preserved, and the staged-index entries are unchanged. All previously dirty
files are unchanged except the exact version assertion above. The migration
remains untracked and the existing implementation remains unstaged. Old
history is retained at local ref
`refs/codex/backups/approval-review-regression-pre-trailers-20260915`.
No remote-tracking ref contained the old head; no remote network verification
was performed, and the founder explicitly stated these commits were unpushed.
No push, PR, merge or rebase occurred.

The initial snapshot attempt used git write-tree and was denied by the
filesystem sandbox before an index lock could be created. It was replaced by
a read-only index-entry fingerprint. The later narrowly scoped Git metadata
escalation was allowed and the amendment completed. There was no automatic
approval-review rejection.

## Verification and required order

The two actual stdlib migration tests are captured in
`migration-number-check.txt`: the self-record test passes; the gapless test
fails because the local sequence ends123,125. This is the expected, still-red
dependency on P0's124. It is not a green oracle, permission to skip a migration,
or permission to advance P0. Its owner lands P0 first. Root will rebase once
at PR time after the campaign's relevant main changes, as directed.

The exact message inputs, old/new trees, source preservation baseline and
recovery mapping are retained here. The script amended metadata through
commit-tree and a compare-and-swap update of only the current branch, keeping
the index and worktree out of the rewrite.

## Later candidates and continuing work

The frozen exchange packets retain their original numbering and their original
verdicts. They are historical verification inputs, not a second allocation of
P0's124. The intended successor numbering is:

| Candidate | Historical number | Successor allocation |
| --- | --- | --- |
| Review opening | 0124 | 0125, live file renamed |
| Actual switch episode | 0125 | 0126 |
| Committed-card holds | 0126 | 0127 |
| Correction snapshot origin | 0127 | 0128 |
| Fold outcome/source association | 0128 | 0129 |
| Correction operation input | 0129 | 0130 |
| Report-origin foundation, not yet written | 0130 reserved | 0131 reserved |

Successors must update their actual filenames, ledger versions, dependency
maps and assertions, then earn fresh integration evidence with P0's landed
floor. They do not inherit a migration-application verdict merely by renaming.
No frozen report/patch/hash is edited in place. All three active maker lanes
completed or stopped their fixtures before the live rename; no database
runtime is left active. Their completed evidence is preserved.

Non-checker PRs may be merged by this hand under the founder's stated bar:
oracle/tests green, declared retrievable basis, no actual judging refusal,
and two approving reviewers who built none of the change. Checker/safeguard
changes remain his merge. No extra door-identity prerequisite is inferred
against this direct ruling. Other reserved acts, Q11/Q12, Q13 and the four
parked packages remain outside this action. Doctrine's HOLD was not advanced.

Next work remains armed: prepare coherent numbering successors, review the
completed dispatch recovery packet without disguising its strict wire-fence
failures, and continue correction access/provenance and durable issuance.
Independent engineering remains possible; the migration landing dependency
is not a reason to stop the full buildout.
