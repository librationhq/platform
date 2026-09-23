# Decision-record publication: oracle scope

14 September 2026. Independent read-only investigation by
`/root/publication_oracle_scope`. T0, off-cliff; no candidate application,
oracle execution, Git mutation, protected-content read or external operation.

The subject is `01-publication-candidate.patch`, SHA-256
`06dff002c682c648737f56b00fcc873f378b354823f1a8cea7ff41877ef5beaf`,
against `eb18e296d91b619dfa7359eb26694c789e6d84c7`. The 22 resulting
paths are enumerated and bound in `publication-verification.json`. Only
`fix_plan.md` already exists at the base; the other 21 paths are additions.

**A public-only disposable tree cannot establish the complete final-candidate
oracle result under the current no-protected-read boundary.** It can execute
the unchanged command over a reduced tree, but its filesystem-wide checks
would measure that reduced subject. Reporting such a GREEN as the complete
publication gate would overstate the evidence.

The concrete constraint is `packages/spine/tests/test_fictional_register.py`.
Its `_trees()` derives every top-level non-vendor directory; `_files()` reads
all qualifying descendants and root files (lines 235–291). The email and
telephone checks call `read_bytes()` on those files (lines 733–766), as does
the non-vacuity check (1190–1192). Its vendor exclusions do not contain the
protected lanes or sheets. Its comments expressly preserve scanning those
lanes; the narrow sealed-record address exception is not an exclusion of the
file. This module executes both in the full `test*.py` shard discovery and
again in the oracle's `pii-lint` row. It is not an optional row.

Filename-only `git ls-tree -rz` at the stated base returned 1,105 tracked
paths: 33 under `sheets/`, four under `exchange/founder-lane/`, and six under
`exchange/sealed-lane/`. No tracked path matched the additional case-insensitive
DOSSIER, `.env`, or `crucible/ANSWERS` exclusions. No content of those 43
protected files was read or hashed. All base modes were regular files:
1,096 at 100644 and nine at 100755.

Omitting the 43 files leaves an explicitly smaller PII-scan population. Empty
placeholders would be different bytes. Changing the scan, intercepting its
reads, excluding its module, or transferring the original eleven-path GREEN
to the final 22 would not supply the missing result. This is a local
verification-scope constraint, not a GitHub-login failure, Q11/Q12 answer,
cloud-cost requirement, or reason to halt unrelated engineering.

The useful preparation route remains available:

1. Derive a NUL-delimited path/mode/object inventory from the fixed base.
   Classify every path before opening a blob; retain the rejected names in a
   scope manifest. Read only explicitly accepted regular-file blobs by their
   inventoried object IDs. Do not use archive, clone, whole-tree copy, symlink
   overlays, or a shared Git object store containing protected blobs.
2. Materialize the enumerated public files in a new disposable directory
   under `exchange/`, preserving executable modes. Reconstruct the final
   22 paths from the reviewed patch; verify each path, mode, length and
   SHA-256 against the fixed candidate bindings. Keep preparation machinery
   and run captures outside that disposable subject so the recursive scan
   does not ingest its own captures or unrelated preparations.
3. Use this tree for explicitly scoped integration/preflight evidence, or
   scan the exact reconstructed 22 changed files using the unchanged PII
   predicates as a delta check. Label the exclusions and retain the full
   final-candidate oracle as owed. A public-only full-suite rehearsal is
   technically possible only with the extra fixture/runtime provisions below;
   it should not be run merely to obtain a smaller green badge.

For a future rehearsal, the conservative accepted base inventory is the
source closure; do not guess a handful of runtime modules. It includes the
eleven canonical root files checked by `evals/check_pins.py`, both door files,
`exchange/MERGED_FLOORS_PROPOSAL.md`, all five §22 executable subjects,
the full public `packages/`, `db/`, `evals/`, `tools/`, `web/`, `session/`,
`design/`, `verifier/`, `infra/`, and remaining public source/evidence paths.
The suite reads specifications, prompts, corpus fixtures, design text,
harness adapters and the public `crucible/boot.sh`, not just Python modules.
The crucible tests construct and freeze their own small fictional fixtures;
they do not authorize freezing the actual repository.

The runner command is exactly `python3 evals/run_evals.py`, from the disposable
root, without `SPINE_TESTS_ROOT` or `SPINE_SHARD_INDEX`. Those overrides would
change scope or disable real-suite lock/sweep behavior. `SPINE_SHARDS` may set
the existing partition width, but all discovered modules must run. The command
checks drift/Card, canon pins, the full sharded suite, `db/apply_harness.py`,
and the four wired covenant rows. The existing judgment-invariants and
exit-drill waivers remain visible debts. A landing also runs
`npm --prefix web test` and `npm --prefix web run build`; those two commands
are in `scripts/land.sh` and are not silently part of `run_evals.py`.

Runtime prerequisites are Python 3.12, the declared pinned packages
`psycopg[binary]==3.3.4`, `fastapi==0.141.1`, `uvicorn==0.52.0`,
`procrastinate==3.9.0`, `httpx==0.28.1`, and the existing web lockfile's
installed dependencies with Node 22 for CI parity. The suite also needs Git,
Bash, `shasum`, OpenSSL and working Docker with the existing
`pgvector/pgvector:pg18` image. Use an explicit clean environment; no provider
keys or live DSNs are needed. The in-process test socket guard allows
loopback and Unix sockets only; Docker subprocess access is separate.

The unmodified runner owns `spine-intake-test-pg-1..N` and ports
5502..5501+N under `/tmp/spine-shard-gate.lock`; the separately executed
covenant rows use worker zero (`spine-intake-test-pg`, port 5501), and
`db-apply` owns `spine-scratch-pg`. Inspect actual occupancy and coordinate
all of these before a future run: the helpers remove their named container
on startup. Do not choose a private lock while keeping shared container
identities. The image should already exist, otherwise the unchanged harness
may attempt pulls.

A bare source folder is also insufficient as a faithful test fixture.
`test_session_tool.py:654` constructs a World for the repository containing
the test and calls `counts_at()`, which requires a genuine HEAD commit.
An isolated public-only fixture would need its own disposable Git metadata
and an explicitly synthetic commit; no actual worktree/index/ref should be
borrowed, and no parent-repository discovery should be allowed. This still
does not cure the missing protected scan population or prove real ancestry.
No such fixture was created here.

The actual complete oracle therefore belongs to the later authorized final
candidate window with its real complete source subject and applicable access
boundary, or to a separately authorized equivalent full-subject verifier.
This report grants neither. Continue preparing the exact publication and
other independent implementation; keep this one qualification obligation
explicit instead of asking the founder to revisit already-settled policy.

Source fidelity was checked against the base before this conclusion:
`evals/run_evals.py`, `evals/statespec_shards.py`, `evals/check_pins.py`,
`test_fictional_register.py`, `db_util.py`, `db/apply_harness.py`,
`test_session_tool.py` and `test_crucible_boot.py` all match their base bytes.
No oracle command or narrowed trial was executed for this investigation.
