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

- **Secret values** — five NAMES exist in `secrets.tf`; every value is his
  hand (§II.3). No `aws_secretsmanager_secret_version` may ever be added.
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
