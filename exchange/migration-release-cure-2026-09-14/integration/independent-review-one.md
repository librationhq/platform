# Independent review one — maintained migration candidate v1

14 September 2026. `/root/migration_cure_review_one`, independent of the maker.
T0/off-cliff, report-only review and fictional local verification of a proposed
release-integrity change. This report preserves the prior v1/v2/v3 reports;
the later demonstrated v3 failure supersedes their bounded approvals.

**The exact three-file integration candidate is refused.** Its v4 product
correction closes the recorded encoded-control failure, and the new ordinary
test module supplies meaningful maintained regression coverage. A concrete
container-lifecycle defect prevents approval of the combined candidate.

| Exact reviewed artifact | SHA-256 |
|---|---|
| `candidate.patch` | `e339425e7b555bebf832712a09673f3a14f335f30e09ad08555785843eda25cf` |
| `infra/migrate.py` | `c6d60cbd27f1cf0803e63234be7561b003f0279c1453e0520859fe65331946af` |
| `infra/migrate.sh` | `01d00029c2839aeb7c1e87181fec0895511e0026730ff3a54b75f33f70e18f9c` |
| `packages/spine/tests/test_migration_release.py` | `f4df02c407d20eab9b08bb768e160a943af7c5b9397c17c6d20ae05f54aeba14` |

I independently reconstructed the patch against the actual old wrapper in an
owned finite temporary directory. Its only three targets matched these bytes.
`review-one-integrity.json` records this and verifies the preserved expected-red
and final-green capture hashes. I read the v4 finding/cure, complete product
candidate and maintained module, relevant ordinary discovery/cancellation code,
`db_util.py`, and infrastructure/toolchain context. No candidate, historical SQL,
ordinary source, canon, index or ref was edited.

The P2 integration defect is at the maintained module's lines 108–109 and 128:
it gives its PostgreSQL container a new `spine-release-test-<uuid>` identity and
relies on unittest class cleanup. The real `statespec_shards._die()` handles
ordinary SIGTERM/SIGINT by SIGKILLing each worker process group, then calls
`sweep()` (`evals/statespec_shards.py:402–415`). That sweep addresses only
`spine-intake-test-pg-<worker>` (`:396–399`). SIGKILL bypasses class cleanup and
the UUID survivor is outside both the existing sweep and subsequent workers'
stable-name reset. This is a regression in supported cancellation behavior,
not merely the already documented outer-runner SIGKILL limitation.

Reader two's independently executed witness confirms the consequence. Its
owned child exited -9 while Docker still reported its exact UUID PostgreSQL
container running. The unchanged sweep function, executed with a capture-only
subprocess binding, generated only the legacy worker name. Reader two then
verified ownership, removed the exact survivor and verified absence. I read
that report in full and independently corroborated the causal source path;
I did not perform its cancellation experiment. Evidence and cleanup are in
`independent-review-two.md`, `review-two-verification.json` and
`review-two-scratch-cleanup.json`. The reader-two report digest is
`7497693e521497fccec751b4db29a6cdce9916450ada415ae6eb388dfc3642fe`.
Repeated cancellations could accumulate running containers. The narrow remedy
is to join the existing worker identity/reset lifecycle while preserving
bounded networkless operation and precise ownership. No broader sweep power,
new oracle row or safeguard change is needed.

The v4 product correction itself is proportionate to its declared dialect.
The recorded direct `U&"set\005fconfig"` call changes string parsing without
spelling `set_config` plainly to v3's lexer, allowing an internal COMMIT and
leaving an effect with an empty ledger after a later error. V4 refuses the
unsupported `U&` token form followed by a quote before connection. It does not
claim to decode this syntax. Ordinary UTF-8 strings, comments and quoted
identifiers remain supported, as do reviewed routine bodies within the stated
trust boundary. V3 remains refused; prior approvals do not undo that evidence.

The maintained tests use the real runner and real container psql. Named proxy
faults change source after capture, inject a final SQL error, or pause psql at
transaction boundaries; they do not invent SQL outcomes. Assertions inspect
stored effects, ledger hashes and unchanged timestamps. The 18 methods cover
bootstrap/repeat, pending once, prefix/history corruption, ambiguous legacy
state, rollback/retry, lock continuity, client death on each side of commit,
captured bytes, required final verification, explicit gate/owner inputs,
lexical/settings refusals and supported Unicode/quoting. The previous missing
maintained-test-placement obligation is addressed at candidate level: I called
the existing discovery implementation on the finite overlay and it admitted
`test_migration_release`; its AST contains 18 test methods. The cleanup defect
still prevents declaring the resulting integration ready.

I independently ran five unchanged maintained methods on Python 3.14.3/macOS
and PostgreSQL 18.6/Linux ARM64: encoded-control refusal, parser-default/UTF-8
binding, valid Unicode/quoted values and hashes, advisory-lock contention, and
client death before/after bootstrap and pending commits. **All five passed in
18.365 seconds.** The exact owned container
`spine-release-test-f188fab7403e49b088489935a8db5ab5` was cleaned, and my finite
overlay removed. `review-one-run.py` copied only the manifest's three candidate
files, existing `db_util.py`, and 124 explicitly enumerated current SQL files;
it checked each input hash before copying. The current 124 includes unlanded
0124; this review grants no approval of that migration's feature.

Own execution capture: `review-one-tests.txt`, SHA-256
`eecb40471957fb8cc8a7ab58b7cbeb8d02044a424c5bccc26e4541027048cb40`.
Command/runtime/discovery binding: `review-one-verification.json`, SHA-256
`423ca3e294ab4820474ee1136f30bef0c7a8ccafad6bb13ab620e5c3ff573617`.
Patch/evidence integrity record: `review-one-integrity.json`, SHA-256
`0087c1bfec44721113d52c3ac14a54893a00b0b10e8ad8d86bf8734405cbe2f6`.

I also checked root's completed `v4-tests.txt` capture: all 18 methods passed
in 33.906 seconds on Python 3.12.14/macOS, with SHA-256
`8ed562a1c884fbfd7811ee35317c75c308a7ded2326d648e0ca4a95647d16aa1`.
That is supporting root-run evidence, not my full rerun. Its corrected-harness
v3 counterpart has exactly the encoded-control test failing; the test module
is byte-identical between those runs, although Python versions differ. My
independent v4 encoded-control execution uses the v3 capture's Python 3.14.3.

The module uses standard Python facilities, discovered Bash/Docker, the
interpreter running unittest, and the existing `db_util.IMAGE`. It requires
that image already be available and fails rather than skips when dependencies
are missing. Image provisioning and cold-host behavior remain environmental
qualification work. The PostgreSQL server ran in the owned networkless,
resource-bounded container without host ports or mounts.

This ordinary review did not expand into hostile-owner SQL research or the
comprehensive adversarial pass. The runner still trusts reviewed migration
routine bodies and the schema owner; it serializes cooperating release runners.
This evidence is not full oracle/CI, Linux Python-host or actual release-host
qualification, RDS/role/transport qualification, server-crash or backup/PITR
evidence, deployment, enactment, a formal door review or founder activation.
No protected/vault/parked package, external service or secret was accessed.
All reserved acts and HOLD boundaries remain unchanged.

**NOT SAFE TO LAND**
