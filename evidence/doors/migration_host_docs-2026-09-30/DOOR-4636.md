*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# DOOR 4636 — independent migration-host documentation review

**SAFE** for the bounded documentation change at `c94da15509e55c16388408bbdad90bb8a08a98c1`, against `ac26388c7d8173a6d0942dbbfb351a58ace913b3`. This is source-to-document review and local structural verification only. It is not approval of a migration, deployment, real host, production role, image build, oracle or CI outcome. No blocking documentation finding. Advisory and could-not-verify items follow. The review process deviations are disclosed below and must travel with this report.

Checker: delegated Codex agent `/root/door_4636`, report-only, built none of the change, spawned no agents. The brief requests GPT-6 Astra high; this context does not expose a served-model/effort attestation or token/monetary totals, so those are unavailable rather than inferred. Tier **T0, off-cliff, PRACTICE documentation**; no source, canon, sealed file, gate, ledger, role, credential or deployment edit. The only authored file is this report outside the worktree.

Reviewed worktree: `~/.codex/worktrees/percard-sort-door/Libration AI Platform`. The maker report was read as a claim after independently reading the patch and implementation. The prepared target was clean at arrival and at final measurement. All git commands used for the actual review name the target with absolute `git -C`.

## Verdict and capability disposition

The documentation alternative in `exchange/CAPABILITY_LEDGER.md:208` is accurately satisfied by the dated appendix: the host must bring the matching shell runner, sibling Python helper, SQL corpus, compatible tools, connection/authentication, writable temporary storage and explicit release word. The appendix neither places these files in the image nor grants a release authority. It distinguishes initial capture from final verification and warns that earlier migrations can already have committed when a later one fails.

The ledger row is:

```
| G-J4-a | journey | U2d: ship `infra/migrate.py` in the image, or state the host prerequisite (door 4447 A2) | — |  | n/a | evidence/doors/u2-landing-floor-2026-09-24/DOOR-4447.md | RED |
```

**Recommendation:** on the reviewed landing, preserve the existing 4447 evidence and append `infra/README.md` and this report's eventual tracked path to the evidence cell. Keep RED, the dash mechanism and the empty witness for this immediate delta. Explain that the documentary alternative is now stated while the ledger representation and host-runtime verification remain unresolved. Do not describe RED as proof the appendix is absent after it lands.

Reason: the ledger's mechanism grammar (`:60`) admits an importable symbol, served route, organ or migration; its witness grammar (`:61`) admits a named test. GREEN requires the mechanism, an E* or carve-out witness and tracked green-run evidence (`:67–73`). AMBER also requires a mechanism and witness, except the specifically pinned unsettled rows (`:74–80`). The state law (`:86–101`) does not make a human source-to-document review a test. This is a mismatch between the row's expressly permitted documentation alternative and its generic state representation, not authority to amend the founder's promise or the checker. A future representation correction should be separately reviewed; no ornamental README-string test should be manufactured to colour this row green.

The existing `test_migration_release.py` is relevant implementation evidence but does not fill that particular gap. Its header (`:1–7`) describes real PostgreSQL regression coverage through a psql proxy. The fixture supplies its own Python executable and proxy (`:120–125`); its named tests cover bootstrap/repeat, pending suffix, failures and gates (`:264–521`). Door 4447 recorded that module run. None of those observations verifies an independently provisioned release host or makes this documentation append an E* host-prerequisite witness. No new runtime run occurred here. No existing permitted witness found in this bounded reading justifies a G-J4-a GREEN promotion.

## Complete source-to-document mapping

Line references are at the exact reviewed head. `README` below means `infra/README.md`; `shell` means `infra/migrate.sh`; `helper` means `infra/migrate.py`. Both runner files and Dockerfile are unchanged by this commit.

| Added claim | Source and judgment |
|---|---|
| README 163–168: independently provisioned authorized release host; image lacks `infra/` and `db/migrations/`; separate packaging decision stays open | Dockerfile's runtime COPY set is `packages/` at 89 and console output at 96; its migration exclusion and open packaging discussion are 104–113, with API CMD at 123. Shell 14–18 defines a separate gated release act. Door 4447 A2 at 199 identifies the missing host helper and tools. In context this is a prerequisite, not a claim a host has been provisioned or exercised. Supported by source inspection, no built-image inspection. |
| README 167–168: Gate A/B continue to govern and note grants no deployment/cutover permission | Original README 3–6, 61–64, 112–126. Exact byte-prefix check proves preservation of every earlier byte, including these conditions and the historical excerpt. Appendix explicitly preserves them. |
| README 172–175: readable matching runner, sibling helper and complete corpus; preserve layout or set `MIGRATIONS_DIR` | Shell 38 computes the default corpus at its parent `db/migrations`; shell 60 invokes the sibling `migrate.py`. Helper `capture`, 135–147, reads each SQL file. Matching reviewed artifacts is an operator prerequisite; the code does not authenticate release provenance. `MIGRATIONS_DIR` redirects the corpus only, not the sibling helper. The appendix names the helper as sibling, so it does not imply otherwise. |
| README 175–177: capture before connecting, empty corpus/name/duplicate/gap/envelope refusals | Helper 135–144 validates the captured `*.sql` set, including contiguity from 0001; 147–164 reads once, checks the SQL envelope and hashes those bytes; 39–131 is the restricted lexer. Main 255–267 captures and composes before exec of psql. Missing versions here means a detected hole in that captured set, not knowledge of a reviewed release's missing final files; completeness remains the operator prerequisite. Supported. |
| README 178: bash, python3 and PostgreSQL psql on PATH | Shell shebang 1 requires bash via env, 55 checks psql, 59 checks python3, 60 executes Python. Helper 267 execs psql. Supported host requirements; see advisory A2 for precision of exit-status wording. |
| README 179–183: compatible Python features, stdlib-only helper, Unix-like host and writable temporary storage | Helper imports 12–20, dataclass 30–36, annotations/f-strings at 134–164 and 184–186; all imports are Python standard library. TemporaryFile/write/seek/dup2/execvp at 264–267 requires usable temporary storage and compatible process/file-descriptor behavior. No numerical interpreter floor is invented; this review tested no interpreter matrix. Supported as prerequisite rather than verification. |
| README 184–187: intended connection settings/reachability and schema-owner DSN distinct from app DSN | Shell 24–34 explicitly separates owner DDL role from lesser NOBYPASSRLS application role; 48–53 checks the owner-variable presence. Helper 253–254 reads that variable and 267 gives it to psql. Network/authenticated database access is an operational prerequisite, not a role-validation mechanism: nonempty DSN does not prove owner status. The appendix's final caveat makes that limitation explicit. |
| README 188–191: authorized noninteractive authentication; no secret values in documentation/logs; `-w` and `-X` prevent prompt/psqlrc reliance | Helper 267 contains both flags; door 4447 63 and A2 at 199 records their meanings. Shell 32–34 leaves where the secret lives open. The no-secret statement is an operator instruction, not a guarantee that errors/argv cannot disclose connection information; this report makes no such guarantee. Supported. |
| README 192–195: exact gate word, separate release step, never app/worker boot and no replacement for approvals | Shell 14–18 and 40–46; helper 251–252 repeats the word check; original README permission conditions cited above. Dockerfile CMD is API only. No changed boot/service integration exists in this sole-file diff. Supported. |
| README 197–200: require zero exit and final verified-N/previously-applied-M line; initial capture insufficient | Helper `script` 185 derives N, 214–220 derives/stores the already-applied prefix M, 240–245 performs final verification then emits the quoted line. Main 260 announces capture before temp-file/psql work at 264–267. Exit-status propagation makes the two-part success instruction appropriate. Supported, not a measured success run. |
| README 201–203: reconcile versions/hashes, pending suffix only and ON_ERROR_STOP | Helper `verify_sql` 168–181 compares cardinality and symmetric EXCEPT on version/hash; 207–219 validates existing prefix; 222–239 wraps only pending migrations; 267 passes `ON_ERROR_STOP=1`. Supported. |
| README 203–205: shell missing gate/DSN is exit 2; missing tools/caught helper errors exit 1; psql status propagates | Shell 41–53 explicitly exits 2 and 55/59 explicitly exits 1 for absent psql/python3. Helper 271–276 catches ValueError/OSError/UnicodeError and exits 1; shell exec at 60 and helper execvp at 267 preserve psql status. This is the named controlled failure behavior, not a universal status promise for absent bash, failure before the shell checks, uncaught exception, signal or missing helper. See A2. |
| README 205–206: nonzero is failure; earlier migrations can be committed when a later one fails | Helper 149–150 requires each input's BEGIN/COMMIT; 226–239 retains each individual transaction and final COMMIT. There is no encompassing transaction over the release. Earlier commits can persist. Correct and necessary; no whole-release atomicity claim. |
| README 206–209: use release corpus/verified ledger counts; retain real-host/owner/RDS limitation | Helper 135, 185, 214–244 derives current counts. Original README 107–110 already labels historical runbook counts stale. Door 4447 208–215 retains limitations, including production posture at 212. The appendix does not lift any of them. Supported. |

## Blocking findings

None for this bounded documentation append. No code behavior or permission change is present.

## Advisory findings

**A1 — Ledger representation debt is real.** The doc alternative is met, but the existing mechanism/witness grammar does not represent its completion. The narrow recommended evidence-only update must explicitly name that debt and keep the original 4447 record. Calling this row GREEN on this report would overstate the evidence. This is the engineering collision presented to the hand, not a ruling that changes the promised capability.

**A2 — Exit-status sentence should be read as the explicit checked cases.** README 178 lists bash, python3 and psql; 204 then says “missing tools ... exit 1.” Source only explicitly guarantees 1 for the shell's psql/python3 checks (shell 55/59) and caught helper errors (helper 271–276). Missing bash is handled by the invoking environment, outside those branches; missing helper or early shell failure is also outside that stated mapping. Optional precision: say “the shell's missing-psql/python3 checks and caught helper errors exit 1.” This is nonblocking because a provisioned compatible bash host is already a prerequisite and the controlling operator instruction is “Treat any nonzero status as failure.” No runtime experiment was performed to invent a status for other cases.

**A3 — Tool compatibility remains an operator prerequisite.** The appendix deliberately gives no tested Python/psql baseline. It accurately names Python features and compatible host requirements, but this review has not demonstrated that any chosen release-host package set works. Helper 220–245 emits psql meta-commands, including conditional commands, so merely possessing an arbitrary old psql is not demonstrated compatibility. This does not obstruct a truthful prerequisite note; later provisioning should supply its own runtime evidence.

Advisory count definition: A1, A2 and A3 above, three named advisory findings. No advisory is a new execution result.

## Could not verify — preserve the original hedge

Door 4447's production-posture limitation at 212 remains, verbatim:

> The runner under the production posture: a non-superuser owner, RDS, a schema named after the role in `search_path`, or non-default server settings. Only default PG18 as `postgres` was exercised.

Its other could-not-verify items at 210–215 also remain in the untouched report: the then-new tracked-tree register on that door's changed base; full oracle, land and boot; the historical shell not executed; the walled R3 base not opened; extra maker modules not repeated. This new documentation review does not retroactively resolve those historical limits. Its deterministic added-line check is only the output below for this exact documentation diff.

For this review specifically: no migration runner, database connection, fixture, container, image build, deployment, production permission check, authentication check, RDS run, full oracle or CI run. No supported Python/psql-version matrix, completeness/provenance of a separately distributed release, or actual host provisioning is verified. The runtime behavior column above is source comparison and inherited evidence, not fresh execution. All image statements concern the checked-in Dockerfile, not inspection of a published digest.

## Exact identities and local checks

Pins read in target tree, actual output:

```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  ~/.codex/worktrees/percard-sort-door/Libration AI Platform/1_Vision.md
```

Commands: `rg '^CARD_SHA256' <target>/3_Engineering.md` and `shasum -a 256 <target>/1_Vision.md`. Card and E2 read; THE LAWS acknowledged. Doctrine read for sealed/read walls, independent checker, immutable history, exact binding, counts, hedges, exit status and absolute paths. Ledger row and full state/law sections read. Original README, complete helper/shell, Dockerfile and complete door 4447 read.

The structural measurement used Python stdlib only to call `git -C <target> show/rev-parse/diff/status`, compare README bytes with `bytes.startswith`, compare worktree to head, and hash that README. It neither imports nor executes the migration helper. Actual output at its checkpoint:

```
checkpoint_utc: 2026-09-27T22:10:59.770304+00:00
commit c94da15509e55c16388408bbdad90bb8a08a98c1
tree df4f9e2b92d7ff64c2840fe01e14a6f51d1a515e
parent ac26388c7d8173a6d0942dbbfb351a58ace913b3
author Codex <[an address-shaped token the person-data guard refuses, redacted]>
committer Codex <[an address-shaped token the person-data guard refuses, redacted]>
author-date 2026-09-28T03:36:06+05:30
committer-date 2026-09-28T03:36:06+05:30
local_main: cc207fd5e66645188f922f54b4ccd6929262b01d
local_origin_main: ac26388c7d8173a6d0942dbbfb351a58ace913b3
numstat: 50	0	infra/README.md
ac26388c7d8173a6d0942dbbfb351a58ace913b3 README bytes=9228 exact_prefix=True
main README bytes=9228 exact_prefix=True
origin/main README bytes=9228 exact_prefix=True
head_matches_worktree: True
README_sha256: af3a315c676e62e68b48b427027eeb3001ebc323ce30a7e7db9616fed1c60cc4
source_changes: ''
status_porcelain: ''
diff_check_exit: 0 stdout: '' stderr: ''
```

Definitions: numstat is the exact base-to-head addition/deletion count; README byte size is the full pre-append file at each named local ref; prefix compares those bytes against the reviewed worktree file. Local `main` is older than the source base; its README is nevertheless identical. `origin/main` here is the locally stored remote-tracking ref, not an assertion of current remote state. `source_changes` is `git diff --name-only <base> <head> -- infra/migrate.sh infra/migrate.py Dockerfile`, empty. Status includes all untracked files. `diff_check_exit` is the return code of the full exact-range `git diff --check`; output is empty.

Deterministic checker run directly, with no pipe:

```
PYTHONDONTWRITEBYTECODE=1 python3 '~/.codex/worktrees/percard-sort-door/Libration AI Platform/evals/check_landing.py' --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head c94da15509e55c16388408bbdad90bb8a08a98c1
```

Actual exit 0 and complete output:

```
check_landing: base ac26388c7d81  head c94da15509e5  1 commit(s)  1 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · c94da15 declares: unattended · rulings 89 99 100 · maker preparation; independent review
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 50 added line(s) in 1 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

The deterministic check is a local structural result, not the oracle. Its standing append-only checks do not include README; the independent README byte-prefix comparison supplies that proof for this append.

Final target measurement before report writing:

```
$ date -u '+%Y-%m-%dT%H:%M:%SZ'
2026-09-27T22:11:31Z
$ git -C '<target>' status --porcelain=v1 --untracked-files=all
[no output]
$ git -C '<target>' rev-parse HEAD
c94da15509e55c16388408bbdad90bb8a08a98c1
```

## Review-process deviations and accounting

1. Initial repository orientation mistakenly used the older primary checkout's `tools/session.py status`, following START_HERE before inspecting that instrument's effects against this narrower brief. It attempted gh authentication/remote state checks and a fetch. It reported unauthenticated gh and `git fetch origin` exit 255, `cannot open '.git/FETCH_HEAD': Operation not permitted`. This was outside the brief's no-external-calls boundary even though no successful remote read or mutation is evidenced. The result was not used as the target-review basis. The parent was notified. All subsequent checks for this review were explicit local operations on the prepared target.
2. A broad `rg` over `exchange/` and `evidence/` to locate the capability used a generic `!**/private/**` exclusion instead of excluding the specifically named founder/sealed lanes and forbidden filename patterns. It therefore did not correctly enforce the never-open boundary; I cannot certify that search avoided those paths. Its oversized output was truncated. No restricted content was used or reproduced in findings. Searches were narrowed to exact identified files thereafter, and the parent was notified. This report must not be relayed as claiming perfect read-boundary compliance.

No source or git mutation was made by this door; no agents were spawned. The worktree clean status and source commit remained measured as above. The generic instrument's failed fetch is the disclosed exception to a pure local-only process, not concealed as a successful check. No auto-review permission rejection occurred on the report write.

Clocks shown above are actual system observations. Initial start was not captured; no elapsed-duration claim is made. Cost, token totals and served-model confirmation are unavailable in this agent context. The requested model/effort is not substituted for an observed value.

Next act belongs to the parent: adjudicate this bounded SAFE and the disclosed process deviations, preserve the advisories/runtime hedges, and perform the separately authorized landing/ledger-record steps. This checker stops after reporting; no subsequent action or monitoring is armed here.

Process-disclosure clarification, from already available command/result metadata only: the visible excerpts of the broad search result do not show a returned match path under a forbidden lane. The result was truncated (the tool reported 234,890 original tokens), and the command itself did not exclude the named lanes, so the visible excerpt cannot establish the complete set of read or matched paths. I have not reopened or searched any private lane to investigate this. The could-not-certify wording above stands; no walls-verified claim is made.
