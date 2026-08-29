# GATE_A_REVIEW_SHEET.md — the runway as reviewed text, staged for his §II + go

**BUILD_AUTHORED — CANDIDATES AWAITING HIS RATIFICATION; NOTHING HERE SHIPS UNRATIFIED, AND NOTHING HERE CAN APPLY.**

*Authority: the `D-116` banner in `fix_plan.md` (THE SEVENTH COUNCIL), whose Q4
bullet reads, whole:*

> · **Q4 · Gate A — *"Review this week"*.** The scaffold (spec `abdadc5`, IaC
> as reviewed text, structurally un-appliable) gets BUILT and put in front of
> him this week. Apply stays gated on his §II + secrets + the go word.

*The spec is the founder-adjacent record:
`1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md` (vault `abdadc5`) —
"OpenTofu runway · one image · migrate step · two app seams · manual-dispatch
deploy workflow; structurally un-appliable until his §II + go." This sheet is
the walkthrough it owes your eye; `infra/README.md` is the tree's own law.*

---

## 1 · What you are reviewing, file by file

Every file below is NEW text, with **ONE exception this line used to deny**:
this arc took a single tracked edit — a **comment-only** correction in the root
`Dockerfile`, disclosed in §7. (This sentence read *"No tracked file was edited
by this arc"*; a door measured it false against `git status` once the correction
landed. It frames your whole review, so it is corrected here rather than quietly.)

| File | What it declares | What it deliberately does not |
|---|---|---|
| `infra/README.md` | The tree's law: the five un-appliability layers, the §IV-A order **verbatim**, the two-gate ruling, what is absent by design | Nothing appliable |
| `infra/versions.tf` | OpenTofu ≥ 1.8, AWS provider ~> 6.0 (both UNVERIFIED-BY-WIRE, re-measured at first init), region from the ruled variable | **No backend block** — where state lives is decided beside your §II items |
| `infra/gate.tf` | **THE STRUCTURAL GATE**: `var.gate_a_go`, no default, a validation NO value passes (`infra/gate.tf:29`, `:37`). Plan and apply fail by construction; validate stays green | Any way to pass it. It opens only by DELETING the block in the §IV-A act — a visible diff |
| `infra/variables.tf` | us-east-2 locked to your word (§II.4/C4-2) · **`object_lock_retention_days` with NO default — your number** (`infra/variables.tf:24`) · the Q6 names · the WORM bucket default that S3 itself refuses (`:30`) | Your retention number, any real bucket name |
| `infra/network.tf` | One VPC; RDS in no-route private subnets; the heartbeat outbound-only by a zero-ingress security group. No NAT (~$32/mo refused against C4-2's ~$57–65/mo floor; upgrade path named in-file) | Any inbound path to the worker or the database |
| `infra/rds.tf` | PG18 · db.t4g.small · single-AZ · 20GB gp3 · KMS-default at-rest · backups+PITR (14d) · not publicly routable · RDS-custodied master credential · **the Q8 seam block** (`infra/rds.tf:59`) | Any assumption the master-role connection posture is permanent |
| `infra/ecr.tf` | One repo, **IMMUTABLE tags** (§IV-B: "'previous' is a fact, not a guess"), scan-on-push | — |
| `infra/apprunner.tf` | The ONE service (D-008): image from ECR with an impossible tag, env-from-Secrets-Manager BY NAME, health check on the **built** `/healthz`, VPC egress to RDS, `auto_deployments_enabled = false`, both ruled domains (`infra/apprunner.tf:93`, `:98`) | A pullable image tag; any secret value |
| `infra/fargate.tf` | The heartbeat: 0.25 vCPU / 0.5 GB / ARM64, same image, same five-name env contract, outbound-only. Intake worker deliberately absent (§IV-A step 6 makes it a deploy-hour decision) | A second image, a role-selecting build arg |
| `infra/s3_object_lock.tf` | D-006's WORM leg: Object-Lock at birth, versioned, **COMPLIANCE mode** (see §5 below), public access blocked, KMS-default SSE | Your retention number (no default exists anywhere) |
| `infra/secrets.tf` | The spec's exact five secret NAMES, 7-day recovery window, the one env-contract map | **Values. No `aws_secretsmanager_secret_version` exists and none may ever be added** |
| `infra/cloudwatch.tf` | SNS topic + the §IV-A step 9 "5xx/health" alarm · **the ntfy bridge as a stub with its TODO named** (`infra/cloudwatch.tf:17`) | Your ntfy endpoint (yours, never repo text); a fake staleness alarm on a metric nothing emits yet |
| `infra/iam.tf` | GitHub OIDC federation (RD3-2, zero long-lived keys), the deploy role scoped to exactly this runway, App Runner/ECS roles reading exactly the five named secrets | Any account id or literal ARN — every ARN is a resource reference only an apply could resolve |
| `infra/migrate.sh` | §A.3: psql-in-order, `ON_ERROR_STOP`, sha reconciliation + a full ledger-vs-files proof — the harness's discipline (`db/apply_harness.py`) without its docker. Double-gated: refuses without the explicit release-act word (`infra/migrate.sh:41`) and refuses the app's DSN by name (`:50`) | Running on boot (nothing anywhere references it); a pinned migration count (it MEASURES: 111 files today, not the runbook's stale 100) |
| `infra/.gitignore` | Keeps any future local tofu droppings (state, tfvars) out of review | — |
| `.github/workflows/deploy-gate-a.yml` | §A.5: **`workflow_dispatch` ONLY, never on push** (`deploy-gate-a.yml:29`) · every acting job dead until your hand seats `GATE_A_OIDC_ROLE_ARN` (`:50`–`:59`) — an ARN only a real §IV-A apply can mint · build→ECR (OIDC)→migrate→deploy | Any push trigger; any stored cloud key; a guessed path to the non-public database (§6, OPEN) |

## 2 · Why the door's `tofu apply` must fail — and that failure is the pass

Five independent layers (`infra/README.md` states them in full): the gate
validation no value passes · no credentials anywhere · no state backend ·
your numbers absent by design (retention has no default) · impossible-shaped
placeholders (an image tag no immutable repo will ever hold; a bucket name S3
refuses on sight). `tofu validate` stays green by design — the spec's §B
syntax witness — while `plan`/`apply` die before touching any provider.

## 3 · The DNS target, as ruled — nothing registers now

The D-116 banner, Q6, whole:

> · **Q6 · DNS — *"console.libration.ai"*** (the API beside it at
> `api.libration.ai`, per the option he selected). Nothing registers until
> Gate A applies; the target is fixed.

Seated as text only: both names front the ONE App Runner service (D-008's
single runtime serves console and API alike) —
`infra/apprunner.tf:93` (`console.libration.ai`) and `:98`
(`api.libration.ai`), from `infra/variables.tf`'s ruled defaults. DNS records
and cert validation stay your §II.1 hands; no registrar, zone, or record
exists in this text.

## 4 · The TSA candidate pair (Q7) — proposed for your ratification, wired into NOTHING

The D-116 banner, Q7, whole:

> · **Q7 · the TSA — *"Two, independent roots"*.** The built anchor
> (`store/anchor.py`) gets TWO trusted authorities. WHICH two: candidate pair
> proposed in the Gate A review sheet for his ratification — the count is
> ruled, the names are not.

**BUILD_AUTHORED CANDIDATES — training knowledge only; this maker has no
network access, so every factual line below is UNVERIFIED-BY-WIRE and the
door (or the landing hand) re-verifies endpoints, roots, and terms by wire
before your ratification is asked to rest on them.**

**THE BANNER ABOVE STANDS — but it is no longer whole-cloth true: the two
ENDPOINTS were verified by wire on 2026-08-26 and the artifacts are
committed. Exactly what that covers, and everything it does not, is set
out in *ADDED 2026-08-29* at the foot of this sheet. Read them together;
the banner still governs the `Root independence` and `Terms` columns and
every alternate below.**

| Candidate | Endpoint (RFC-3161 over HTTP) | Root independence | Terms |
|---|---|---|---|
| **DigiCert** | `http://timestamp.digicert.com` | DigiCert, Inc. operates its own audited root program (DigiCert root CAs); no dependency on the other candidate's chain | Free public timestamping service; automated beat-cadence anchoring must be checked against its published acceptable-use terms |
| **Sectigo** | `http://timestamp.sectigo.com` | Sectigo Limited (formerly Comodo CA) operates a separate audited root program (USERTrust/AAA heritage) under separate ownership — genuinely disjoint roots from DigiCert's | Free public timestamping service; historically documents per-IP rate limits — beat cadence must be verified against them |

Why this pair: two unrelated corporations, two separately-audited root
programs, both long-standing public RFC-3161 endpoints — so one authority's
compromise, outage, or terms change never silences the anchor, which is the
point of your "two, independent roots."

Alternates, if either fails wire-verification: **freeTSA.org** (community-run,
its own self-operated CA — maximal root independence, but no SLA and
community terms) · **Apple** (`http://timestamp.apple.com`, Apple's root;
terms oriented to Apple developer signing) · **Certum** (Asseco Data Systems,
its own Polish root program; paid tiers carry an SLA).

Wired into NOTHING, as ruled: the seam where your named pair will enter is
the worker's `sign` seam, whose own docstring names the law and the honest
unconfigured behavior — `packages/spine/worker.py:101`–`105`, whole:

> `sign` — the RFC-3161 TSA. `anchor.py`: *"which TSA is trusted is a
> FOUNDER/config choice, named here and never invented"*. Unconfigured ⇒
> the beat still FOLDS (the chain advances) and simply does not anchor.

No candidate name appears in any `.tf`, any workflow, or any code path.

## 5 · One named default for your eye: WORM mode = COMPLIANCE

Your ruling covers the retention WINDOW (no default — the plan cannot even be
asked for without your number). The lock MODE is set to `COMPLIANCE` in
`infra/s3_object_lock.tf` because `GOVERNANCE` is bypassable by an IAM
permission, and a WORM leg an administrator can waive is not WORM. If you
want `GOVERNANCE`, it is one word — but then the one-way door has a key
under the mat, and this sheet says so rather than letting the mode ride in
silently.

## 6 · Every seam, named with its file:line

First, the ruling the biggest seam serves — the D-116 banner, Q8, whole:

> · **Q8 · the RLS posture — *"Yes — doored arc before Gate A apply"*.** The
> app connects as a NOBYPASSRLS role; RLS becomes a real second belt; the
> 26-member retired-sentence class closes at the connection, exactly as
> D-112's lead fork proposed. The first thing that ever ships is the clean
> thing.

| Seam | Where it enters | Status |
|---|---|---|
| **The RLS app role (Q8, quoted above)** | The role's NAME enters inside the `SPINE_DATABASE_URL` secret VALUE (`infra/secrets.tf:44`–`45`), by your hand at §II.3. The code reads that env at `packages/spine/api/app.py:92`, `packages/spine/api/session.py:214`, `packages/spine/api/console_api.py:225`, `packages/spine/worker.py:1183`, `packages/spine/intake/worker.py:261`. The scaffold's own no-assumption blocks: `infra/rds.tf:59` and `infra/migrate.sh:50` (migrations refuse the app's DSN by name — owner and app roles must diverge) | Awaits the Q8 doored arc, which lands BEFORE any apply |
| **Where the migrate-DSN itself lives** (a sixth secret name, or composed at release time) | `infra/migrate.sh` header; the deploy workflow's migrate job | **OPEN — the Q8 arc's decision, not guessed here** |
| **Secrets entry points** | Five names in `infra/secrets.tf` (values: your hand, §II.3); services read them via `infra/apprunner.tf` (`runtime_environment_secrets`) and `infra/fargate.tf` (`secrets`), by reference | Names built; values never in text |
| **The deploy dispatch** | `.github/workflows/deploy-gate-a.yml:29` (`workflow_dispatch` only) · gate variable `GATE_A_OIDC_ROLE_ARN` checked in all four jobs — `:50`, `:59`, `:93`, `:108` — mintable only by the §IV-A apply, seatable only by your hand | Inert until both your acts |
| **CI's network path to the non-public RDS** (how the migrate job reaches the database) | `.github/workflows/deploy-gate-a.yml:84`–`:103` — the job REFUSES with the seam named until a shape is ruled (`GATE_A_MIGRATE_PATH`) | **OPEN — options (one-off ECS RunTask carrying `infra/migrate.sh` · SSM-tunneled runner) are your review's question** |
| **The ntfy bridge** | `infra/cloudwatch.tf:17` — TODO named; alarms land on the SNS topic, the topic has no subscriber until your endpoint | Stub, as the spec orders |
| **The `last_beat_at` staleness alarm** (§IV-A step 9, A38) | Named OPEN at the foot of `infra/cloudwatch.tf` — it reads a DB value, so it needs an emitted metric or scheduled probe that only exists once something runs | OPEN — deploy-hour work |
| **The Gate-4 drill module** (runbook §III.6) | Not built: the spec's §A list is runbook §III items 1–5 "exactly"; the drill module is §III.6 | OPEN — its own later text; §IV-A step 8 still binds ("The deploy is not done until drill #1 is dated") |

## 7 · Measured already-built — the spec's own items that needed no new text

- **§A.1 the Dockerfile**: the root `Dockerfile` already IS §III.1 — Python
  3.14 pinned, the four pins mirroring `packages/spine/pyproject.toml` (with
  its own RED-on-drift witness in `test_health_seam.py`), `web/dist` staged
  in, non-root, ONE image with three argv. MEASURED; the image itself needed
  no evolution.
  **⟢ ONE LINE THIS ARC DID MAKE STALE, and a door caught it** — the
  `Dockerfile` said the production migration step "is a separate, gated
  release act **that does not exist yet**". It exists now, as
  `infra/migrate.sh`. The comment **is corrected, in this arc**, as a dated
  EVENT — the ONE tracked edit this arc caused, comment-only (no layer, no
  COPY, no pin, no stage) — the reason below it is unchanged
  because **nothing in the image references the script** — measured
  repo-wide — and the ride-the-image decision stays OPEN, on the list in §6
  rather than taken by the correction.
- **§A.4 the health route**: `GET /healthz` exists —
  `packages/spine/api/app.py:1104`, labeled "the health seam · the PUBLIC
  half (DEPLOY_RUNBOOK §III.4)", body byte-guarded by
  `packages/spine/tests/test_health_seam.py`, shaped by your ruling of
  2026-08-14 quoted in its docstring. **Delta from the spec's PROPOSAL for
  your eye**: the spec proposed `GET /healthz/runner` returning "200 + build
  info"; the built route is `/healthz` with `{"status": "up"}` and NO build
  info — its docstring and witness refuse extra fields on a public surface
  by design. The scaffold points App Runner at the built, ruled route
  (`infra/apprunner.tf:70`). If you want the spec's shape instead, that is a
  change to a founder-ruled public surface — yours to order, not this
  build's.
- **§A.4 the StaticFiles mount**: `mount_console` exists and is mounted —
  `packages/spine/api/app.py:1178` and `:1246` — D-008's single runtime
  serving `web/dist`, degrade-honestly when dist is absent.

## 8 · What your §II + your go would later unlock — the spec's own words

The spec's header, whole:

> **NOTHING APPLIES: this arc produces TEXT + two small app seams. `tofu apply`
> is §IV-A, and it waits on his §II items and his go word — the spec's own §D
> makes un-appliability structural.**

And its §D, whole — the list that stays locked until then:

> `tofu apply` · any AWS account touch · secrets values · Gate B · the TSA
> choice (his §II.5) · the Object-Lock retention value (his) · §22.

The order, as `infra/README.md` carries it verbatim from DEPLOY_RUNBOOK
§IV-A: **your §II items → this text reviewed → your go word → apply** — and
Gate B stays its own gate (§0 RULED: "Gate A — the fictional-data staging
deploy — needs no outside witness; Gate B — the real-data cutover — vests
E16.7(3)").

## 9 · The §22 verification the spec demanded (§A.5's ⚠)

`deploy-gate-a.yml` is NOT inside §22's sealed set — verified against the
seal itself, not assumed: `evals/check_pins.py`'s `CANON_SECTION22_MANIFEST`
pins exactly five NAMED blocks (`.github/workflows/ai-code-gates.yml`,
`.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh`),
and `section22_manifest()` derives the set from the canon's own EXECUTABLE
markers — its docstring: "every block the canon declares appears in the
manifest" — never from a directory walk. The canonical-set check does NOT
count workflows globally, so the spec's STOP condition is not triggered and
the new workflow moves no seal.

## 10 · Witnesses — status, stated plainly (never faked)

- `tofu fmt -check` / `tofu validate` / `tofu plan`-against-empty: **UNRUN**
  — no tofu or terraform binary exists on the build machine (measured
  2026-08-23), and this maker installs nothing; the spec's §B names this
  exact honest branch. Expected on the landing hand's run: fmt/validate
  green, plan REFUSED at the gate — the refusal is the witness.
- `docker build` and the §C fixture witnesses: **UNRUN by this maker** — the
  test lock is held by another door this arc. The two app seams and the
  Dockerfile already carry their standing witnesses in
  `packages/spine/tests/test_health_seam.py`.
- Quotation integrity: the §IV-A block quoted in `infra/README.md` was
  diff-verified byte-identical against `DEPLOY_RUNBOOK.md` §IV-A at build.

---

## ADDED BY D-138 RULING 2 (2026-08-27): THE WIRE-TIER DECISION ROW — priced for your Gate A sitting

**The measured problem this row answers:** the serverless `kimi-k3-us`
router served hours-long silent windows on 2026-08-26 (per-call random
flakiness even at serving hours — 1 of 4 repro calls hung to a 30 s
timeout). The two-phase landing (D-137) keeps production SAFE through any
such hour; this row is about the mind being PRESENT.

**Fireworks dedicated/on-demand tier, researched 2026-08-27:**
- On-demand GPU rates (public sources, verified ranges): **H100/H200
  ≈ $6–7/hr · B200 ≈ $9–10/hr**; per-second billing; deployments can
  scale to zero on idle.
- **The K3-size caveat, stated honestly:** Kimi K3 is a very large MoE;
  whether the router's model is deployable on-demand at all — and on how
  many GPUs — needs Fireworks' own confirmation (a sales/support
  question, not a public page). A multi-GPU always-on deployment is a
  four-to-five-figure monthly line; scale-to-zero re-introduces the exact
  cold-start disease this row exists to cure.
- **The middle option inside the same tier:** a SMALLER dedicated model
  for the u1-class judgment steps (classification-shaped work measured
  answering in ~2–3 s of thinking) on one H100 — steady TTFT at ~$6–7/hr
  business-hours — while K3 stays the deep-reasoning route. A model
  change is a FORK (yours) and would ride the ratification machinery.
  **~~"(~$250–450/mo at pilot scale)"~~ — CORRECTED 2026-08-27 (your
  second-round ruling ④; the reckoning's economist caught the row failing
  its own arithmetic): business-hours coverage is ~176 h/mo (8 h × 22
  workdays), which at this row's own $6–7/hr is ≈ $1,060–1,230/mo. The
  struck figure bought only 38–69 GPU-hours (~1.7–3.1 h/workday), and any
  smaller-than-coverage footprint is scale-to-zero — the exact cold-start
  disease this row exists to cure. The serverless default is unchanged
  and the decision stays at this sitting, now on honest numbers.**

**Decision shapes for the sitting:** (1) confirm K3 dedicated
feasibility+price with Fireworks and decide on the number · (2) the
small-dedicated-u1 fork · (3) stay serverless + the eval's canary +
two-phase (today's posture, $0). Sources: fireworks.ai pricing trackers
(morphllm/spheron/costbench, July 2026 rates) — carried as ranges, never
as quotes; the vendor page at the sitting is the number of record.

---

## ADDED 2026-08-29: §4's WIRE BANNER — WHAT THE COMMITTED ARTIFACTS COVER, AND WHAT STILL STANDS UNVERIFIED

**Why this note exists.** The road walk of 2026-08-29 reported the Q7 TSA pair
as *wire-verified*. The audit of that walk
(`evals/records/door-the-road-walk-2026-08-29.md`, DOOR 5 — THE ATTRIBUTION,
finding **F-A3**) found the claim **not false but not new**: two endpoints
really do return `Status: Granted.`, and they have since **2026-08-26** — three
days before the walk, in artifacts the walk did not touch, produce, or cite as
a fresh measurement. It also claimed to close §4's banner **while never editing
this sheet**; the banner stood, word for word, when the walk ended. This note is
the honest version. **No network verification was run to write it** — every line
below is read off committed files.

Appended under the founder's 2026-08-29 written exemption for the mechanics,
seated at `evals/records/door-the-road-walk-2026-08-29.md`.

### COVERED — the two ENDPOINT cells of §4's table, and only those

| §4 cell | covering artifact | what it shows |
|---|---|---|
| DigiCert · `http://timestamp.digicert.com` | `evals/records/tsa/digicert.txt` | `Status: Granted.` — a real RFC-3161 token |
| Sectigo · `http://timestamp.sectigo.com` | `evals/records/tsa/sectigo.txt` | `Status: Granted.` — a real RFC-3161 token |

Provenance, checked this day: both files are **committed at `6ef31fe`** (*"D-129 +
D-130: the 42 applied (amber 164->122) + the proof chain touches the world"*) and
**unmodified in the working tree** (`git status` on both paths: empty). They were
independently doored — `evals/records/redoor-d130-2026-08-26.md` §3, verdict
**CONFIRM** — which byte-checked the imprints, the sizes, and the gen-times.

Also readable directly off those two captures, and therefore also covered:

- Both tokens are `sha256`, and their `Message data` imprint bytes are
  **identical** (`d8 dc ad d7 … 46 5a 29 a6`).
- Both carry the **same nonce `0xD17B5CFB0841AB36`** — so this was ONE query
  answered by TWO authorities, not two unrelated errands.
- The responders are **distinct**: different serial numbers, different Policy
  OIDs (`2.16.840.1.114412.7.1` vs `1.3.6.1.4.1.6449.2.1.1`), and Sectigo's
  token names its signer (`O=Sectigo Limited`, `CN=Sectigo Public Time Stamping
  Signer R37`) where DigiCert's `TSA:` field reads `unspecified`.
- Gen-times `Aug 25 18:35:50` / `18:35:51 2026 GMT`.

### NOT COVERED — the banner stands, unqualified, over all of this

1. **The `Root independence` column of BOTH rows.** §4 asserts Sectigo operates
   *"a separate audited root program (USERTrust/AAA heritage) under separate
   ownership — genuinely disjoint roots from DigiCert's"*. **That claim is
   recorded nowhere** — not in the captures, not in the D-130 redoor, nowhere in
   this tree. It remains what the banner says it is: training knowledge. **It
   must not be ratified as measured.** Note precisely why the covered facts do
   not reach it: two Policy OIDs and two signer identities prove two distinct
   **responders**; they say nothing about which roots sign those responders or
   whether the two chains share an ancestor anywhere. Establishing disjointness
   means walking both certificate chains to their trust anchors and comparing
   them — an act no hand has performed and no artifact records.
2. **The `Terms` column of BOTH rows.** No vendor page was read by any hand.
   *"Free public timestamping service"*, *"published acceptable-use terms"*,
   *"historically documents per-IP rate limits"* — all three are unread and
   unverified.
3. **Beat-cadence permission.** Two granted answers to a single nonce on one
   evening show the endpoints ANSWER. They do not show that a repeated automated
   anchoring cadence is permitted by either operator — which is the actual
   question §4's `Terms` column was written to ask.
4. **Every alternate** — freeTSA.org, Apple, Certum — wholly untouched by any
   wire evidence.

**Net for your sitting:** the count is ruled and the two names now have real
tokens behind their endpoints; what your ratification would still be resting on,
unverified, is the *independence* premise that is the whole reason the pair has
two members, and the *terms* that decide whether the anchor may beat at all.
