# Independent pipeline persistence outcome

2026-09-19 · T0/off-cliff · `runtime_preflight_review` · saved-evidence and
static hash audit only; no rerun, target imports or database/Docker calls.

**The completed run supports a pass for the exact seven fictional pipeline
persistence methods. No material inconsistency found.** Root observed session
57848 complete with exit 0; I independently checked the saved records against
the frozen readiness instrument.

| Evidence under `run01/` | SHA-256 |
| --- | --- |
| `parent-results.json` | `39d5c491e17c866c1974441e4007e027851cdb80c4214fe69e9f6dbefa188885` |
| `child-results.json` | `7b58bcb0e3b3752a2f7abdd9cae846acea9266fa2497b94a577195b0547969b4` |
| `tests.txt` | `749a336a787712dff6040467bce2cd4ce702ad076a6588ab6eb39bfe58938490` |

All seven exact identities ran in their expected sorted order: 7 tests in
1.517 seconds, zero failures, errors, skips, expected failures or unexpected
successes. Parent elapsed time was 20.886 seconds; child elapsed time was
2.449 seconds. Both pass records have matching scope, runtime and extraction
metadata. The parent output hashes match the actual child record, tests and
empty child terminal. Reviewed runner `f25e50af…`, selection `e8fcd51a…` and
runtime manifest `8160b388…` still match. The prerequisite is the actual fresh
preflight parent `4f8eaad8…`, with its bound passing child and correct helper/
manifest identities; the older psycopg-only outcome was not substituted.

All 133 applied SQL records match the frozen ordered 132-source schema prefix
plus unchanged pipeline fixture. I rehashed each source. All 133 recorded psql
commands succeeded against the owned container with `-X` and `ON_ERROR_STOP=1`.
The execution evidence therefore supports the suite's specific assertions:
start CAS and early return; deadline/terminal atomic pairs; real invalid-U1
abstention with run/staging actor linkage; four distinct deferred commit
refusals and complete observed rollback; source-entry ordering; callback,
legacy lease and fresh-checkout lifetime; and the bounded best-effort landing.
The fixture's prerequisite failures cannot satisfy the asserted `PZ101`–
`PZ104` results. No substituted parser or model validator supplied these passes.

I rehashed all 345 observed files with zero differences and checked all 380
module origins against selected sources, runtime and trusted stdlib. All nine
selected origins/hashes match, including the real empty initializers, actual
contracts/runs and extracted pipeline source identity. The 12 native images
before subjects are preserved unchanged afterward; the sole thirteenth image
is the exact selected Pydantic core. All 13 current image-file hashes match.
There is no reported input/startup/runtime drift or cache creation.

Both inspections match container ID
`4fdff323f135bcc96abc0d3cdc98a7cb16183288dd3f35f1f172cf2b2947bb6a`,
label `1e67b1f1602b47828e9da01675c7b832`, bound image and loopback port 9846.
Three initial readiness probes returned no response; the fourth accepted
connections before SQL began. The child was reaped with exit 0, identity-checked
`rm -f -v` succeeded, and the final exact-name query was empty. No interruption
was recorded before the explicit finalization cutoff.

This is finite persistence-helper evidence. It does not qualify a full pipeline
or worker, substantive model quality, JSON decoding, provider/prompt behavior,
spend/deadline timing, lease loss or multiworker correctness, post-pipeline
routing, protected storage, fold/chain/TSA proof, current migration sequence,
deployment least privilege, real use or platform completion. A failure after a
successful commit is not claimed to undo it. No landing approval follows.
