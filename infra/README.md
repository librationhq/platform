# THE GATE A RUNWAY — REVIEWED TEXT, NOT AN ACT

**Every file in this directory is REVIEWED TEXT awaiting his §II items + his
go word (DEPLOY_RUNBOOK §IV-A; the D-116 banner in `fix_plan.md`, Q4). It is
STRUCTURALLY UN-APPLIABLE — a door instructed to `tofu apply` it MUST fail,
and that failure is the passing result.**

Spec: `1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md` (vault
`abdadc5`). The founder-facing walkthrough is `GATE_A_REVIEW_SHEET.md` at the
repo root; this README is the tree's own law.

## Why apply cannot happen, by construction

**THE HEADLINE IS LAYER 1 ALONE: `gate.tf` makes `apply` fail on every
machine, with every credential, before any provider call.** A door drove it —
`-var`, `TF_VAR_`, tfvars, `null`, `-target`, `destroy`, `import`,
`refresh-only`, and invocation as a child module all die at the same
validation, and no `-skip-validation` flag exists in Terraform or OpenTofu.

Five layers follow; removing any one leaves at least one refusal standing.
**But they are not five refusals — a door measured the difference and it is
recorded here rather than smoothed over: 1, 4 and 5 REFUSE; 2 and 3 are
defence-in-depth facts.** "No state backend" does not block an apply at all —
no backend means LOCAL state, Terraform's own default; it blocks *remembering*
(`versions.tf`'s own text says so). "No credentials" is true of this repo and
its CI, and does not stop a hand with an ambient `AWS_PROFILE`. Layer 1 is
what stops that hand.

1. **`gate.tf` — the deliberate gate.** `var.gate_a_go` has no default and a
   validation NO value passes (`var != var` is false for every string). CI's
   `-input=false` dies at "No value for required variable"; any supplied
   value dies at the validation. `tofu validate` is untouched (validate binds
   no values), so the spec §B syntax witness stays meaningful. The gate opens
   ONLY by deleting the validation block in the §IV-A act itself — a visible
   diff, never a flag.
2. **No credentials.** Spec §B, whole: "No provider credentials exist in the
   repo or CI (OIDC role unset ⇒ plans only)". No keys, no profile, no
   assume_role in text; CI has `id-token` federation only, and the role it
   would federate INTO is minted by the apply that cannot happen yet.
3. **No state backend.** No `backend` block exists (`versions.tf`); where
   state lives is decided beside his §II items, before §IV-A step 1.
4. **His numbers are absent by design.** `object_lock_retention_days` has no
   default (his word — WORM is a one-way door); plans stop and ask.
5. **Impossible-shaped placeholders.** The image tag
   (`…:GATE-A-REVIEW-TEXT-NO-SUCH-IMAGE`) names an artifact that cannot
   exist (immutable-tag repo, sha-tagged pushes); the WORM bucket default
   (`GATE-A-REVIEW-TEXT-NOT-A-BUCKET`) is AWS-invalid on its face (uppercase).
   Nothing plausible-shaped exists to be applied by accident. No account id,
   no literal ARN, no email, no phone number appears anywhere in this tree —
   every ARN is a resource reference that only a real apply could resolve.

The deploy workflow (`.github/workflows/deploy-gate-a.yml`) is inert the same
way: `workflow_dispatch` only — no push trigger exists — and every acting job
no-ops loudly until his hand seats `GATE_A_OIDC_ROLE_ARN`, which only a real
§IV-A apply can mint.

## The order of operations (spec §B: stated verbatim)

The §IV-A order, from `DEPLOY_RUNBOOK.md` §IV-A, verbatim:

> ### IV-A · Gate A: the fictional-data staging deploy, in order
>
> Precondition: §0 ruled or conservatively satisfied · §II items 1–4 done ·
> §III artifacts built, door-reviewed, and the founder's go given.
>
> 1. **`tofu apply` the runway.** Resources exist; spend begins. Verify the
>    plan output was reviewed text — no console-made resource anywhere.
> 2. **Seat the secrets** (§II.3) in Secrets Manager; confirm the services see
>    them as env at task start; confirm nothing secret is in the image, the
>    repo, or the task definition.
> 3. **Apply migrations 0001→0100** to RDS via the migration step,
>    `ON_ERROR_STOP`. Verify: `spine.schema_migrations` carries 100 reconciled
>    rows · `pgcrypto` extension present · FORCE-RLS posture spot-checked (53
>    tables) · the app role is NOT the table owner (RLS with FORCE binds even
>    the owner, but the app must connect as the lesser role regardless).
> 4. **Start the API** (App Runner). Health: the health seam answers; `GET
>    /api/intake/safety-posture` returns 200 (remember its design: **fail
>    toward open** — during a provider outage it elevates the 911 line; a 200
>    with the line elevated is honest, not "green"); the console loads from the
>    static mount.
> 5. **Start the heartbeat worker** (Fargate). Verify `spine.tenants.
>    last_beat_at` advances within ~2 beats (`BEAT_SECONDS = 30`); stop the
>    task once and watch it exit SIGTERM-clean between organs, then resume.
> 6. **The intake worker:** start it, or record its deferral with the reason
>    (council: deferrable at fictional-pilot volume; `TICK_SECONDS = 5` when
>    live).
> 7. **TLS + ingress.** The custom domain terminates TLS (managed cert green);
>    the two webhook routes answer POSTs; **2b/2c signature validation is
>    confirmed before any real provider is pointed at them**; the member page
>    `GET /n/{token}` renders its server-side HTML over `SPINE_PAGE_BASE_URL` —
>    TLS-fast and JS-free (E15.3: it lands on a dying phone).
> 8. **Backups proven, not believed.** Automated backups + PITR confirmed on —
>    then **run the first Gate-4 drill immediately** (§III.6): restore, verify
>    `verify_export` green offline against the pinned CA, destroy, date it.
>    **The deploy is not done until drill #1 is dated.**
> 9. **The monitoring floor** (sized to §8.4's honest pilot promise —
>    business-hours human, automated degradation, a status page; never a
>    pretended NOC): one external uptime check on the posture read · **one
>    staleness alarm on `last_beat_at`** (alarm when the beat is many multiples
>    of 30 s stale — the whole heartbeat monitor, zero new code, A38) · a
>    CloudWatch 5xx/health alarm · all → the ntfy P0 channel · a free status
>    page. **Page on harm-risk, never on CPU** (ARCHITECTURE §8.1 · E13.2).
> 10. **The export egress check.** An operator-gated
>     `GET /api/console/cards/{card_id}/export` bundle downloads and verifies
>     offline. The record proves itself in production for the first time.

(Beside step 7: before real use, every item of `WIRE_GATE_CHECKLIST.md` §4, its done bar, must hold.)
(Beside step 1: before the service answers on a host reachable from outside, items 4a, 4c and 4d of `WIRE_GATE_CHECKLIST.md` must be closed, or the host must be reachable only from a private network.)
(Beside step 1: the first deployment needs TWO applies. This text also creates
the registry that must hold the first image, and a service that already exists
ignores an image seated later. So, once the gate is open as `gate.tf` says:
(a) `tofu apply -exclude=aws_apprunner_service.api -exclude=aws_ecs_service.heartbeat`
(OpenTofu 1.9 or later) makes everything but the two services and what names them.
(b) Build the image from main for `linux/amd64`, tag it with its commit, and push it
with the applying hand's own login. `deploy-gate-a.yml` cannot push this first one:
its role's policy names both services, so that policy is made only after them.
(c) Seat that tag in `apprunner.tf` and `fargate.tf`, under review.
(d) Do steps 2 and 3: the services read their secrets when they start.
(e) A whole `tofu apply` then creates both services: that is the start in steps 4
and 5. Later images go through the workflow, whose migrate job still waits for a
ruled path. This order was checked against the text and a model, never against
a real account.)
(Step 3's "0001→0100 / 100 rows" is the runbook being stale on its own terms
— the spec says so — and `infra/migrate.sh` therefore MEASURES the directory:
111 files at build-measure, 2026-08-23, and the true count on the day it
runs.)

In short: **his §II items → this text reviewed → his go word → apply.** No
word, no byte.

## Gate B is a SEPARATE gate — already ruled

The two-gate reading is RULED, not read: DEPLOY_RUNBOOK §0's RULED note
(2026-08-20; council 5 ruling 3, vault `937dbb7`), whole on the witness
question:

> **Gate A — the fictional-data staging deploy — needs no outside witness;
> Gate B — the real-data cutover — vests E16.7(3).**

Nothing this directory builds touches Gate B: the real-data cutover waits on
the named external witness being seated and the founder's explicit
per-crossing go (§IV-C).

## What is deliberately NOT here

- **Secret values** — five runtime secret NAMES (`local.spine_env_secrets`)
  plus the separate migration-owner secret NAME (`SPINE_MIGRATE_DATABASE_URL`,
  never exposed to runtimes) exist in `secrets.tf`; every value is his hand
  (§II.3). No `aws_secretsmanager_secret_version` may ever be added.
- **GitHub OIDC subject customization** — `infra/iam.tf` binds the deploy
  role's `token.actions.githubusercontent.com:sub` trust condition to
  `repo`, `ref` (`refs/heads/main`), `job_workflow_ref`
  (`deploy-gate-a.yml@refs/heads/main`), and `event_name`
  (`workflow_dispatch`) because AWS STS only evaluates standard OIDC claims
  (`sub`, `aud`, `oaud`, `amr`). Before the first `deploy-gate-a.yml`
  dispatch at §IV-A, run the one-time repository OIDC subject template API
  call documented in `infra/iam.tf`.
- **The TSA names** — his §II.5. Q7 rules the COUNT (two, independent
  roots); the candidate pair is PROPOSED in `GATE_A_REVIEW_SHEET.md` for his
  ratification and wired into NOTHING.
- **The Object-Lock retention number** — his word; the variable has no
  default.
- **The Gate-4 drill module** (runbook §III.6) — the spec's §A list (runbook
  §III's own list "exactly", items 1–5) does not include it at Gate A
  scaffold time; it is named OPEN in the review sheet rather than built
  unordered.
- **The intake worker's task definition** — §IV-A step 6 makes its start (or
  recorded deferral) a deploy-hour decision; the shape is one more block of
  `fargate.tf` at that hour.
- **`tofu apply`, any AWS account touch, Gate B, §22** — spec §D, whole:
  "`tofu apply` · any AWS account touch · secrets values · Gate B · the TSA
  choice (his §II.5) · the Object-Lock retention value (his) · §22."

## Witnesses (spec §B/§C) — status at build

- `tofu validate` / `tofu plan`-against-empty / `tofu fmt -check`: **UNRUN —
  named, never faked (the spec's own branch).** No `tofu` (nor `terraform`)
  binary exists on the build machine — measured 2026-08-23 — and this maker
  installs nothing. Expected behavior when the landing hand runs them:
  `fmt`/`validate` green; `plan` REFUSED at the gate — the refusal is the
  witness.
- `docker build` / migrate-fixture / seam witnesses (spec §C): **UNRUN here**
  — the test lock is held by another door this arc; the Dockerfile and both
  app seams were MEASURED as already built and already witnessed by the
  existing suite (`packages/spine/tests/test_health_seam.py`).

## 2026-09-28 — Existing migration-host prerequisites (G-J4-a / U2d)

The current runner executes on an **independently provisioned, authorized
release host**. The app image ships neither `infra/` nor `db/migrations/`
(`Dockerfile`); it does not supply this release step. This note documents the
existing host requirements identified by door 4447 A2. The separate
image-packaging choice remains open. Gate A and Gate B above still govern;
this note grants no deploy or real-data cutover permission.

Before an authorized release act, the host needs:

- **Matching release artifacts:** readable `infra/migrate.sh`, its sibling
  `infra/migrate.py`, `db/__init__.py`, `db/bootstrap.py`, its canonical
  `db/bootstrap/pre0046_ri_always_v1.sql`, and the complete
  `db/migrations/*.sql` corpus from the
  same reviewed release. Preserve that directory layout, or point
  `MIGRATIONS_DIR` at that release's corpus. The helper captures the files
  before connecting and refuses an empty corpus, invalid names, duplicate or
  missing versions, and unsupported SQL envelopes.

  Optionally, build the release as one bundle with
  `python3 infra/release_bundle.py build`. A built release bundle must be run
  via its own `infra/migrate.sh`, with `MIGRATIONS_DIR` unset (or set to that
  bundle's own `db/migrations`) and `RELEASE_BUNDLE=<version>@<manifest sha256>`
  set. That runner refuses before connecting a bundle whose manifest digest or
  version differs from the named one, whose tree holds an unlisted, missing or
  linked path, whose listed files or migrations differ from the manifest, or
  whose `MIGRATIONS_DIR` is not its own corpus. Pointing the repository's or
  another bundle's `infra/migrate.sh` at a built release bundle's corpus via
  `MIGRATIONS_DIR` is refused before `psql` connects (whether `RELEASE_BUNDLE`
  is set or unset), directing the operator to run that bundle's own
  `infra/migrate.sh` with `RELEASE_BUNDLE` set. Take the manifest digest from a
  rebuild at the reviewed commit, with that commit's own
  `infra/release_bundle.py` and the same `--version`, never from the bundle
  being checked. The runner's check of its own files, `infra/migrate.sh` and
  `infra/migrate.py`, detects an accidental change, not a deliberate one:
  whoever can write the bundle's runner controls the run. So check
  independently that both runner files match the rebuild, that nobody can
  write to the bundle during the run, and that the bundle lines appear in
  the output (an older runner ignores `RELEASE_BUNDLE` without a word).
  After a `migrate: REFUSED:` line from the bundle check nothing was
  applied: remove the path it names, or rebuild, and run again. Unbundled runs
  without `RELEASE_BUNDLE` and with no manifest at the runner root or around
  `MIGRATIONS_DIR` are unchanged.
- **Tools and local access:** `bash`, `python3` and PostgreSQL `psql` on PATH.
  Python must support the checked-in helper's future annotations, dataclasses,
  type annotations and f-strings; the helper uses only the standard library.
  Use a compatible Unix-like host with writable temporary-file storage for
  its captured SQL stream. Merely finding a `python3` executable does not
  establish compatibility.
- **Authorized database access:** network reachability and required connection
  settings for the intended database, plus the existing schema-owner DSN in
  `SPINE_MIGRATE_DATABASE_URL`. This is deliberately separate from the app's
  lesser-role `SPINE_DATABASE_URL`; do not substitute the app DSN. Arrange
  authentication without a prompt through the authorized secret mechanism;
  do not put secret values in this document or release logs. The runner uses
  `psql -w` (never prompt for a password) and `-X` (ignore psqlrc), so required
  connection/authentication settings cannot depend on a prompt or psqlrc.
  `infra/migrate.py` validates the DSN and passes only supported libpq `PG*`
  environment variables to `psql` (`host`, `hostaddr`, `port`, `dbname`,
  `user`, `password`, `passfile`, `require_auth`, `channel_binding`, `service`,
  `options`, `application_name`, `ssl*`, `gss*`, `krbsrvname`, `requirepeer`,
  `connect_timeout`, `client_encoding`, `target_session_attrs`,
  `load_balance_hosts`), never placing credentials in `psql` `argv`. Libpq
  parameters with no `PG*` environment variable (for example TCP keepalive
  options such as `keepalives*` or `tcp_user_timeout`) are intentionally
  refused rather than silently dropped. Before `execvp`, all ambient `PG*`
  variables are scrubbed fail-closed except strictly TLS-strengthening ambient
  settings (`PGSSLMODE` in `{require, verify-ca, verify-full}`, valid non-empty
  `PGSSLROOTCERT`, `PGCHANNELBINDING=require`, comma-separated `PGREQUIREAUTH`
  whose methods are all in `{scram-sha-256, gss, sspi}`, and
  `PGSSLMINPROTOCOLVERSION` in `{TLSv1.2, TLSv1.3}`) when omitted from the DSN;
  malformed or unrecognized ambient values on those five TLS variables fail
  closed before connecting.
- **The explicit release gate:** only for the authorized act, the runner
  requires `RUN_GATED_MIGRATE=I-AM-THE-GATED-RELEASE-STEP`. It is a separate
  release step, never an app or worker boot step; the word does not replace
  the Gate A/B approvals.

**Read the result, not a historical count.** Success requires exit status 0
and the `migrate: verified N captured migrations; previously applied M` line,
the last line of an unbundled run: N is the captured corpus size, M the
previously applied prefix. A bundled run's success ends with one more line
after it, `migrate: bundle <V> manifest <sha> matches the verified ledger`.
The initial `migrate: captured N migration files before connecting` line alone is
not success, and neither is a bundled run's
`migrate: bundle … checked before connecting; nothing applied yet` line.
The runner reconciles versions and hashes in `spine.schema_migrations`,
applies only the pending suffix, and uses
`ON_ERROR_STOP=1`. The shell refuses a missing gate word or owner DSN with
exit 2; missing tools and caught helper errors exit 1; once psql takes over,
its status propagates. Treat any nonzero status as failure. Earlier migrations
can already be committed when a later one fails. Derive counts from the
release corpus and verified ledger, never from the historical runbook numbers
quoted above. This documentation review does not verify a real release host,
owner-role permissions, or RDS operation.

**2026-11-25 — Migration 0127.** The `NOT APPLIED` header is from the
September 2026 PR89 draft. For the target database, check the
`spine.schema_migrations` row for `version = '0127'`. Compare its
`file_sha256` with the SHA-256 of
`db/migrations/0127_governed_emergency_handoff.sql` in the matching release.
A matching ledger entry records application on that database.

F-B1 bootstrap provenance: pending0046 runs one separately identified bridge
under the existing release lock before the original migration bytes. It requires
an actual PostgreSQL superuser to enable internal constraint triggers; table
ownership/managed-database owner status alone is insufficient, and the runner
never grants elevation. A checked notice is not commit evidence. Only the
post-COMMIT BOOTSTRAP_COMMITTED receipt records an acknowledged operation;
missing acknowledgement requires a fresh exact-prefix/state reread, not an
inferred rollback. A verified prefix already at0046 or later never replays or
backfills that historical receipt. Prefix45 retry may honestly record zero new
targets. Original45 ledger content is checked separately across0046, and pending
0047 refuses a broader unproved backlog. Bridge-local path/UTC/date settings
restore at commit; current database name is observed. This finite comparison
is not full upgraded equivalence, restore evidence or a production act. The
release remains gated and has no Python wall-clock timeout; existing fixture
120s and apply-harness60s child bounds are separate contracts.

## 2026-12-29 — A release waits briefly (DRAFT wording)

A migration that changes a table waits for the transactions that are open on
it, and whoever comes later waits behind the migration. So the runner's session
waits at most 3 seconds for any one lock (a migration that changes several
tables asks for several), and the server ends it when it is silent for 10
seconds inside a migration. Work has no limit: an index is built to its end, and
whoever writes that table waits meanwhile.

A release that stops with `lock timeout` changed nothing by the migration that
waited, and the same command may be run again. The runner does not try again by
itself: each try can hold people up for those seconds once more, so a person
decides when. If it stops twice, look which session has been open longest:

    SELECT pid, application_name, state, xact_start FROM pg_stat_activity
    WHERE xact_start IS NOT NULL ORDER BY xact_start;

Another limit is named in the address (`?options=-c%20lock_timeout%3D5s`) and
stands. Nothing else reaches the session: a migration file that sets one is
refused, and `PGOPTIONS` around the runner is dropped.

**An undo by hand** (`DROP INDEX`, a function put back) asks for the table too:
begin that session with `SET lock_timeout = '3s';` and run it as one
transaction.

**After a dump is read back in**, run `vacuumdb --analyze-only` on that database
before its campus's worker starts: unless it was asked to, a dump leaves out the
statistics the server plans with.
