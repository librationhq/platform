# THE DEPLOY COUNCIL — the platform's first production home, measured and priced

> **LOCKED: AWS pilot-lean (2026-08-14, C4-2).** THE FOURTH COUNCIL ruled it:
> **Shape B pilot-lean IS the deploy shape** — AWS **us-east-2** · RDS PG18
> t4g.small · App Runner API · Fargate heartbeat · Secrets Manager · S3
> Object-Lock (≈ $57–65/mo; T1 = a dial to D-007's letter). The SHAPE is
> locked; **execution is not**: nothing deploys and nothing is spent until the
> founder executes the hands-list (§VIII — DNS · billing · secrets), and the
> **E16.7(3) witness note** (surfaced at C4-2, *not decided*) is his to rule
> before any real-data crossing. The ordered path, the scaffold PLAN, and the
> open rulings now live in **`DEPLOY_RUNBOOK.md`** (measured at `71045b4`;
> note: the migration count below reads 96 from `7004651` — the tip carries
> 100). Sections III–VII below stand as the priced record of the alternatives
> the lock weighed.

*2026-08-13. Convened by the founder at THE THIRD COUNCIL (C3-1b): "Research →
options brief → his lock (hosting/TLS/backups/monitoring/secrets/cost).
Nothing deploys, nothing is spent, until he locks." Nothing in this document
changes anything — it ends at your lock word. Every workload fact below is
measured from this repo at `7004651`; every price is web-verified 2026-08-13
against the provider's own pages (sources at the end, dated — re-verify any
number older than a month at lock time). Cliff/tier declared: this document is
T0 docs-work ABOUT cliff 7 (production deploys, infra) and cliff 6 (secrets);
it performs neither. All example data is fictional-register
(`ops@example.edu`, `555-01xx`).*

---

## I · THE MEASURED WORKLOAD — what must actually run

**Processes (measured at tip):**

| Piece | Measured fact | What it demands of a home |
|---|---|---|
| **API** | FastAPI + uvicorn (`packages/spine/api/app.py`); serves the console API, the session layer, `POST /webhooks/sms/inbound`, `POST /webhooks/email/events`, and the member's page `GET /n/{token}` (server-rendered HTML) | One always-on HTTPS process, publicly reachable (the webhooks and the member page cannot hide behind a VPN) |
| **The heartbeat worker** | `python3 -m packages.spine.worker` (C2-1): expire → understanding → dispatch → last inch → chain-fold, one beat, SIGTERM-clean between organs | A second always-on process, same image, same env; outbound-only |
| **The intake worker** | `python3 -m packages.spine.intake.worker` — a *sibling* process ("rate, not speed"); procrastinate is a declared dep (D-080) but the trigger is a plain sleep loop today | Deferrable at fictional-pilot volume; +1 process when real intake arrives |
| **Migrations** | 96 ordered SQL files in `db/migrations/`; the test harness applies them via docker; production needs a plain psql-in-order apply step | A gated release step (builder seam — exists nowhere yet) |
| **Static console** | `web/dist` — 320 KB Vite 8 / React 19 build; D-008's law: "served as static assets **by the platform**" (single production runtime). No `StaticFiles` mount exists yet | The deploy image ships `web/dist`; the mount is a named builder seam |

**The database (the hardest constraint in the room):**

- **PostgreSQL 18 + pgvector, non-negotiable in practice.** The entire witness
  suite runs against the pinned stack-true image `pgvector/pgvector:pg18`
  (`db/apply_harness.py:145`, D-002: "pgvector rides the spine"). D-007
  (ratified 2026-07-18) chose **RDS for PostgreSQL 18** (GA 2025-11-14,
  pgvector 0.8.2) and *excluded Supabase outright for having no PG18*.
  ARCHITECTURE §6.6 verified temporal-constraint behavior live on PG 18.4
  (RESEARCH §S11). A home whose managed Postgres tops out at PG 16/17 runs a
  database no witness has ever seen — that breaks stack-truth even before it
  breaks a feature.
- **Extensions live today:** `pgcrypto` (one `CREATE EXTENSION` in the
  migrations). `vector` is D-002's planned rider (ARCHITECTURE §6.5 semantic
  recall / U5 duplicate candidates) — the home must offer it even though no
  migration creates it yet. No `EXCLUDE` constraints exist yet; §6.6's
  bitemporal `WITHOUT OVERLAPS` law is where PG18 becomes load-bearing in
  schema, not just in pin.
- **Tenancy is FORCE-RLS** (18 migration files carry `FORCE ROW LEVEL
  SECURITY`); one tenant per process via `SPINE_TENANT_ID`. Any managed PG
  that hands us a real superuser-adjacent role and ordinary `postgres`
  semantics is fine; nothing exotic is required beyond version + extension.

**Egress (outbound):** Anthropic Messages API over streamed HTTPS
(`understand/provider.py`, host `api.anthropic.com`) — metered into the
`ai_runs` ledger under the **$200/mo spend breaker** (slate I; a ceiling
crossing abstains to a named human, never a silent stop) · an RFC-3161 TSA
(founder-named, D-014 — anchor cadence is the RPO; unconfigured ⇒ the beat
folds and honestly does not anchor) · SES/Twilio at the wire gate (2a–2d) ·
the sealed **export**: a per-card JSON bundle served from
`GET /cards/{card_id}/export`, operator-gated since C2-3, verified OFFLINE
against a CA the skeptic pins — file egress is an HTTPS response, not a bulk
pipe.

**Ingress (inbound):** the two webhook routes above. Twilio request-signature
validation (2b) and SNS message-signing verification (2c) are **app-layer**
work already assigned at the wire gate; the home owes only a stable public
HTTPS URL that Twilio and SNS can POST to. This works from any of the three
shapes — SNS delivers to any HTTPS endpoint, not only to AWS compute.

**The environment contract (measured — every var the code reads):**
`SPINE_DATABASE_URL` · `SPINE_TENANT_ID` · `SPINE_SESSION_SECRET` (the law is
in the code: never hardcoded, ephemeral-with-a-warning when unset, re-read on
every call so **rotation = re-set the env, no code change**) ·
`SPINE_PAGE_BASE_URL` (the public base the member's link carries) ·
`ANTHROPIC_API_KEY` (+ per-provider key envs via the router; a missing key =
honest `unconfigured`, never a crash) · future: Twilio creds, SES creds/role,
OIDC client id+secret (C3-1c).

**A version seam, named:** dev runs Python 3.14.3, CI installs 3.12, the
declared floor is `>=3.12`. The deploy image must pin ONE (recommendation:
3.14 — the interpreter the witnesses actually ran on), and CI should follow.
Small, pre-deploy, the builder's.

---

## II · THE COVENANT CONSTRAINTS — what binds the home before price does

| Constraint | Source | Infra consequence |
|---|---|---|
| The deploy itself is **on-cliff** (cliff 7); secrets are cliff 6 | E2.1 | Your lock opens it; the runway build is door-reviewed (wire gate 2d already says so); every credential enters by your hand |
| **Fictional data only below prod**; every T1 realness crossing needs your explicit per-crossing go | E15.1 · D-007 · C2-4/C3-1c | The first home is *production-grade infra carrying T0 data* — real operators arrive at the IdP crossing; real member data later, each on your word |
| **T1 person-data makes these covenant, not optional:** encryption at rest, access logging, tested backups, access control (SSO), retention per Data-Gov | E2.1 cliff 3 · Gate 2/4 | Buy them on day one where they cost nothing (they mostly do on shapes A/B); name the gap loudly where they don't (shape C) |
| **Gate 4 exit drill: export + rebuild, fresh within the quarter**; "an untested backup is not a backup" | E3.4 · E11.2 · D-007's own gate check | Whatever the home, a quarterly drill must restore the database somewhere disposable, replay the app, and run `verify_export` until the chain proves itself — the drill IS the anti-lock-in mechanism |
| **§8.4 on-call honesty** | ARCHITECTURE §8.4 | Pilot promise: business-hours human + automated degradation + a status page always — never a pretended NOC. The monitoring floor below is sized to that promise, not to a fantasy SRE team |
| **Page on harm-risk, never on CPU** | ARCHITECTURE §8.1 · E13.2 | The worker heartbeat is already surfaced: A38 put the last-beat timestamp on the posture read — an external checker alarming on a stale beat is the whole heartbeat monitor, zero new code |
| **Secrets law** | E9.4 · D-007 (KMS + Secrets Manager named) · `session.py` | No secret in the repo, the image, or the compose file — env-injected at deploy, rotatable without a build |
| **D-007 is standing canon: "the floor is AWS — RDS PG18 multi-AZ, OpenTofu, one US region"** | DECISIONS.md D-007 (2026-07-18) | Choosing shape A or C for the first home is a **recorded departure/fork for your word** (E15.4; evidence-vs-canon collisions are yours) — this brief prices the departure honestly rather than pretending the canon isn't there |
| The member page lands on a dying phone | E15.3 | `/n/{token}` is server-rendered HTML today — keep it TLS-fast and JS-free; all three shapes can |

---

## III · SHAPE A — THE MANAGED-EVERYTHING PaaS (exemplar: Render; Railway/Fly deltas at the end)

**Why Render is the exemplar of this class:** it is the only PaaS of the three
examined whose managed Postgres offers **PG 13–18 (18 is the default)** with
pgvector, PITR on every paid database, and HA on Pro tiers. **Fly.io Managed
Postgres pins to Postgres 16 → disqualified on the stack-truth constraint.
Railway has no PITR** (scheduled snapshot backups only: daily kept 6 days /
weekly a month / monthly three months) — it could run the *exact*
`pgvector/pgvector:pg18` image as a service, which is charming, but a
proof-bearing store with snapshot-only recovery is a weaker E11.2 posture.

**The shape:** one Render workspace, region **Ohio or Virginia** (single US
region, D-007's spirit) · API as a Web Service (the image ships `web/dist`;
TLS + certs automatic) · the heartbeat as a Background Worker (same image) ·
Render Postgres 18 flexible plan · env groups for secrets · a pre-deploy
command runs the migrations.

**Priced (monthly, 1 campus, low traffic; verified 2026-08-13):**

| Line | Lean | Honest headroom |
|---|---|---|
| API web service | Starter $7 (0.5 CPU/512 MB) | Standard $25 (1 CPU/2 GB) |
| Heartbeat worker | Starter $7 | Starter $7 |
| Intake worker (deferred until real intake) | $0 | +$7 later |
| Postgres 18 flexible (basic-1gb) + storage $0.30/GB | $19 + ~$1 | $19 + ~$1 |
| TLS, certs, DNS at Render | $0 | $0 |
| AWS residue that stays his regardless (SES sends + an S3 Object-Lock drill bucket) | ~$1 | ~$2 |
| **Total** | **≈ $35/mo** | **≈ $54/mo** |
| Optional: workspace Pro (flat, Apr-2026 pricing) → PITR window 3 d → 7 d + team/audit features | — | +$25 |

- **Single-region choice:** Render Ohio (or Virginia) — US data locality holds.
- **Backup/restore + the Gate 4 drill:** PITR is automatic on paid DBs (3-day
  window on the hobby workspace, 7-day on Pro); logical exports from the
  dashboard/`pg_dump` kept 7 days. **Quarterly drill:** `pg_dump` → restore
  into a local `pgvector/pgvector:pg18` container → apply nothing (the dump
  carries schema) → run the app against it + `verify_export` on sealed
  bundles → date the finding. Once a quarter also exercise PITR-to-new-
  instance so the provider's own restore is a rehearsed act, not a belief.
- **Secrets:** Render env groups — encrypted, dashboard-set, injected as env;
  rotation = edit + redeploy (the session-secret law's read-per-call makes
  rotation live). Honest note: anyone in the workspace can read them; the
  workspace IS the access boundary.
- **TLS:** automatic, managed certs on the custom domain.
- **Webhook ingress:** the two routes are ordinary public HTTPS on the
  service URL/custom domain — Twilio and SNS POST to them directly.
- **Monitoring floor:** Render health checks + auto-restart (built-in) · one
  free external monitor (UptimeRobot/Healthchecks.io class) pinging `/` and
  the posture read, alarming when A38's last-beat goes stale · alerts routed
  to the founder's existing ntfy P0 channel · a free status page. Cost: $0.
- **What T1 person-data would add:** encryption at rest is provider-managed
  (verify Render's current at-rest claim in their security docs at lock — do
  not carry it on faith); access logging stays app-level (Render's audit logs
  are workspace-plan-gated and cover the dashboard, not the DB); **the
  paperwork gap is the real cost** — D-007's objection to indie-PG hosts
  applies whole: no FERPA artifacts, so every campus procurement pays the
  paperwork on our side. SSO for operators (C3-1c) is shape-independent.
- **Covenant fit, plainly:** strong mechanics (PG18 ✓ pgvector ✓ PITR ✓ TLS ✓
  workers ✓), weakest paperwork posture, and it is a **recorded departure
  from D-007** — lawful only as your explicit fork, with the migration path
  priced (§VI) and the AWS legs (SES, Object-Lock drill bucket) kept on your
  existing account so the covenant homes of email and WORM never leave AWS.
- **Operational burden:** the lowest of the three. No OS, no TLS, no backup
  cron, no capacity page at 2:14 AM that is yours to answer.

---

## IV · SHAPE B — THE HYPERSCALER (AWS — D-007's letter, priced at two postures)

**The shape (pilot-lean):** one AWS account (it exists — the SES clocks you
started live in it), region **us-east-2** (D-007 left us-east-2 vs us-east-1
to finalize at build; Ohio recommended — same services, calmer neighborhood) ·
**RDS for PostgreSQL 18** (t4g.small, single-AZ at the fictional-data era,
encryption at rest by default KMS, automated backups + PITR up to 35 days
included ≤ DB size) · **App Runner** for the API (managed TLS + custom
domain, no ALB to buy) · one **Fargate** service for the heartbeat worker ·
**Secrets Manager** for the env contract · S3 (Object-Lock bucket for drill
artifacts and export checkpoints — D-006's WORM leg, native only here) ·
CloudWatch alarms → the ntfy channel · OpenTofu from the first resource
(D-007's IaC law; also what makes the exit drill's "rebuild" a command).

**Priced (monthly, us-east-1/2 rates verified 2026-08-13):**

| Line | Pilot-lean | D-007-letter (the T1 posture) |
|---|---|---|
| RDS PG18 compute | t4g.small single-AZ ≈ $23.4 | t4g.medium **Multi-AZ** ≈ $95 (D-007's own ~$95 confirmed current) |
| RDS storage (20 GB gp3) + backups ≤ DB size | ≈ $2.3 | ≈ $5 |
| RDS Proxy (D-007 names it; psycopg pooling suffices at one campus) | $0 — **named-deferred** | ≈ $22 (or keep deferring with a reason) |
| API compute | App Runner 1 vCPU/2 GB low-traffic ≈ $13–16 (provisioned 2 GB ≈ $10.2 + active bursts) | ECS Fargate + ALB ≈ $9 + $16.4 + LCU ~$3 + 2 public IPv4 $7.3 ≈ $36 (or stay on App Runner) |
| Heartbeat worker (Fargate 0.25 vCPU/0.5 GB ARM, 24/7) | ≈ $7.2 + public IPv4 $3.65 | same ≈ $11 |
| Secrets Manager (~6 secrets × $0.40) | ≈ $2.4 (SSM Parameter Store = $0 alternative) | ≈ $2.8 |
| S3 (Object-Lock drill bucket + exports) · ECR · CloudWatch (5 alarms + logs) · Route53 zone if DNS moves | ≈ $5 | ≈ $8 |
| SES (at $0.10/1k sends; pilot volume) | ≈ $0–1 | ≈ $1 |
| **Total** | **≈ $57–65/mo** | **≈ $150–190/mo** |

- **Single-region choice:** us-east-2, cross-region backup copies when T1
  data lands (D-007's DR posture "proportionate to pilot").
- **Backup/restore + the Gate 4 drill:** RDS automated backups + PITR are the
  floor; **the drill is a tofu module**: snapshot-restore into a scratch
  instance → point a scratch task at it → `verify_export` → destroy. The same
  module IS D-007's exit drill ("a migration is pg_dump + tofu apply
  elsewhere") — one rehearsal serves both duties. Drill artifacts land in the
  Object-Lock bucket: the record of the drill is itself WORM.
- **Secrets:** Secrets Manager (E9.4's named home), injected as env at task
  start; rotation without rebuild; nothing long-lived in CI — **GitHub
  Actions authenticates by OIDC federation only** (RD3-2), zero cloud keys in
  the repo's secrets page beyond bootstrap.
- **TLS:** App Runner managed cert on the custom domain (ACM under the hood);
  ALB+ACM if the ECS posture arrives.
- **Webhook ingress:** the App Runner URL/custom domain takes Twilio + SNS
  POSTs directly; SES event destinations → SNS → the existing
  `/webhooks/email/events` route — all first-party, same region, and 2c's
  SNS-signature verification closes it.
- **Monitoring floor:** CloudWatch alarm on 5xx/health + one alarm on the
  posture read's last-beat staleness (a scheduled canary or the same free
  external monitor — external is honest anyway: it watches from outside the
  blast radius) → SNS → the ntfy bridge. Status page stays a free external
  one. ≈ $1–3.
- **What T1 person-data would add:** mostly *checkbox motion, already priced
  in the right column*: single-AZ → Multi-AZ is a modify-and-reboot; KMS at
  rest is already on; CloudTrail + RDS/pgAudit logging turn on; **the
  account-per-rung Organization with SCPs (RD3-1)** is the real T1 act —
  standing access dies structurally, CI reaches prod only through the deploy
  role. And the paperwork is the point: **the dedicated AWS FERPA whitepaper
  + HECVAT familiarity** is what a design-partner's counsel accepts quickly
  (D-007's stated reason).
- **Covenant fit, plainly:** this is the canon. D-007 chose it with the
  alternatives honestly weighed and recorded; the SES/Twilio wire (2a–2d)
  lands where the deploy lives; S3 Object Lock is D-006's WORM leg; the exit
  is kept real by plain PG + OpenTofu + open schemas.
- **Operational burden:** highest of the two managed shapes — IAM, VPC,
  OpenTofu are a real learning curve, and misconfiguration is the classic
  AWS failure mode. Honest mitigations: the pilot surface is three managed
  services + a bucket; the runway slice is door-reviewed before anything
  live runs on it (wire gate 2d, already law); OpenTofu makes every
  resource reviewable text instead of console-clicking at midnight.

---

## V · SHAPE C — THE SOVEREIGN BOX (Hetzner/OVH + Docker Compose)

**The shape:** one VPS · Docker Compose runs THE EXACT PINNED IMAGE
(`pgvector/pgvector:pg18`) beside the app containers — the only shape where
production Postgres is byte-for-byte the witnessed image · Caddy terminates
TLS (auto-Let's Encrypt) · nightly `pg_dump` + restic to off-box storage ·
LUKS/at-rest encryption by hand · Healthchecks.io dead-man on the worker
beat · unattended-upgrades + a patch habit.

**Priced (monthly; the June/March 2026 repricings measured — this is the
finding that changed this shape's story):**

| Variant | Compute | Backups/off-box | Total |
|---|---|---|---|
| **Hetzner US (Ashburn/Hillsboro)** — CPX21 3 vCPU/4 GB | €31.99 (was €11.99 — the 2026-06-15 adjustment ~2.7×'d US shared vCPU) | +20% backups ≈ €6.4 + storage box ≈ €3 | **≈ €41 (~$45)/mo** |
| **Hetzner EU (Falkenstein/Helsinki)** — CAX21 ARM 4 vCPU/8 GB | ≈ €10 (ARM/CX lines rose only ~1.3–1.4×) | +20% ≈ €2 + €3 | **≈ €15 (~$17)/mo** — but EU locality for a US campus is a question only you can rule |
| **OVHcloud US (Vint Hill/Hillsboro)** — VPS-2-class 4 vCPU/8 GB | ≈ $9–13 (OVH's 2026-03 rise ~30%; daily backups included) | + S3-class offsite ≈ $2 | **≈ $12–15/mo** — the surviving US budget-sovereign path |

- **Single-region choice:** exactly one box in exactly one named country —
  this shape's genuine superpower is that YOU pick the jurisdiction, which
  matters the day a campus demands data locality AWS/Render can't name.
- **Backup/restore + the Gate 4 drill:** nightly logical dump + restic to
  off-box storage; **no PITR unless we install it** (pgBackRest/wal-g to
  object storage gives real PITR at ~2–4 h setup + its own quarterly verify —
  the honest add if this shape ever carries T1 data). Drill: restic-restore
  to a scratch VM → `compose up` → `verify_export` → destroy. Cheap and
  genuinely sovereign — and entirely on your calendar discipline.
- **Secrets:** a root-only `.env` (chmod 600) outside any repo, or sops-age;
  rotation by hand. Meets the letter of the law; has no audit trail.
- **TLS:** Caddy auto-certs — excellent, zero-touch.
- **Webhook ingress:** the box's public HTTPS — fine for Twilio/SNS.
- **Monitoring floor:** Healthchecks.io dead-man (the beat pings it; silence
  pages ntfy) + an external uptime ping + a disk-space alert (the classic
  silent killer on self-hosted PG). $0 in money; the cost is attention.
- **What T1 person-data would add:** everything by hand — LUKS at rest,
  access logging, an SSH audit story, patch SLAs, the DPA/FERPA paperwork
  entirely on us, and a bus factor of exactly one. §8.4 says the 2:14 AM
  promise must be *safe degradation and honest visibility, never a pretended
  NOC* — on this shape, the NOC is you, and the constitution requires saying
  so out loud in the pilot MSA.
- **Covenant fit, plainly:** strongest stack-truth (the literal pinned
  image), strongest locality control, weakest everything-else at T1: a
  recorded departure from D-007, no managed PITR by default, no paperwork
  artifacts, and the worst-night burden lands on one founder's sleep. E15.3
  was written about the member's dying phone; it reads across to the
  operator's dying Saturday.

---

## VI · THE MIGRATION LATTICE — no shape is a marriage

The workload is deliberately 12-factor-plain: containers + env vars + one
PostgreSQL. **Every migration between shapes is the same rehearsed act:**
`pg_dump` → restore into PG18+pgvector elsewhere → re-seat the env contract
(§I's list) → re-point DNS → re-verify. Two facts make the exits real rather
than rhetorical:

1. **The Gate 4 drill IS the migration rehearsal.** A quarterly
   export+rebuild that ends in `verify_export` green is, verbatim, the
   procedure for leaving any provider — D-007 recorded exactly this as its
   lock-in counterweight ("plain PG + OpenTofu + open schemas keep the exit
   real"). We never have to *trust* that we can move; we prove it four times
   a year on a calendar.
2. **The sealed chain gives a move cryptographic teeth.** After any restore
   or migration, the export bundles verify against the same pinned CA — a
   migrated database that dropped or reordered a sealed event fails loudly at
   the chain, not quietly at an audit two years later.

Costs of the moves, honestly: A→B ≈ one focused day (dump/restore + tofu
runway + DNS + webhook re-point + secret re-seat) — *cheaper if the AWS
runway was already half-built for SES*. C→anything ≈ the same day. B→out ≈
the drill + `tofu destroy`. The only true one-way doors anywhere in this
council are **S3 Object-Lock retention** (WORM holds by design — plan
retention windows, don't resent them) and **paperwork already filed naming a
processor** (a T1-era switching cost, which is an argument for being ON the
final processor before T1 paperwork starts).

---

## VII · RECOMMENDATIONS — reasoning bare (your lens: covenant fit > a solo founder's operational simplicity > cost)

**FIRST: Shape B, pilot-lean — AWS us-east-2 at ≈ $57–65/mo, sized up to
D-007's letter at the T1 member-data crossing.**
*Reasoning:* (1) **It is the canon.** D-007 already weighed GCP, Azure, the
indie-PG hosts, and chose AWS with reasons that have not aged (FERPA
whitepaper, HECVAT familiarity, S3 Object Lock as D-006's WORM leg, RDS PG18
GA) — the deploy council's job is to give you a *first home*, not to re-run a
ratified groundwork decision by the back door. (2) **The wire already points
there.** Your SES domain and Twilio clocks are running; wire gate 2d names
"the AWS runway" as the deploy target for the live model + SES — one account,
one region, one secrets home for every credential the next two arcs (ζ: the
real mind, η: the IdP) will need. (3) **T1 is a dial, not a move.** The
pilot-lean posture upgrades to D-007's letter (Multi-AZ, proxy, Organization
+ SCPs, CloudTrail) by turning knobs inside the home you already occupy —
the realness crossings you have queued arrive without a re-platforming in
the middle of them. (4) The cost premium over Render is ≈ $10–25/mo —
noise against the paperwork and re-migration it pre-pays. *The honest cost:*
the steepest ops learning curve of the three; bounded by keeping the pilot
surface tiny (App Runner + RDS + one bucket + one Fargate service), OpenTofu
from day one, and the already-ruled door review on the runway slice.

**SECOND: Shape A (Render) at ≈ $35–54/mo — IF you rule that near-zero
operational burden outweighs D-007's letter for the fictional-data era.**
Take it as an explicit, recorded fork: a *two-home plan* — Render for the
T0/pilot era (PG18 ✓, PITR ✓, TLS ✓, workers ✓, nothing to patch), with the
SES + Object-Lock legs staying on your AWS account, and a pre-committed
migration to Shape B **before the member-data crossing** (the FERPA paperwork
gap makes AWS the T1 destination regardless, so the move is a when, not an
if — and §VI prices it at about a day, rehearsed quarterly by the drill).
This is the right choice if the next two arcs need every hour of your
attention on the product rather than on IAM. It is a fork of D-007 and lands
only on your written word.

**Ranked last for THIS pilot: Shape C.** The June-2026 Hetzner repricing
erased the US cost story (~$45/mo — more than AWS-lean), the EU box answers a
locality question no one has asked yet, and the shape's true price is your
nights (§8.4 forbids pretending otherwise). It returns to the table the day
a campus contractually demands named-country locality, or the day there is
an ops bench — and when it returns, its stack-truth (the literal pinned
image) is a real virtue. OVH-US (~$12–15) is the budget door if you ever
want a sovereign *staging* twin for drills; it should not carry the pilot.

**What I do not recommend, regardless of lock:** Fly MPG (PG16 — fails
stack-truth today) · Railway as the DB home (no PITR under a proof-bearing
store) · any shape without the quarterly export+rebuild drill on a calendar ·
multi-region anything at pilot scale (D-007: one region + backup copies is
the proportionate DR posture).

---

## VIII · WHAT NEEDS YOUR HANDS REGARDLESS OF SHAPE

Nothing below is buildable, guessable, or delegable — each is a credential,
an account, or a word only you hold. (This list adds no new asks: 2a–2d
already sit in `WIRE_GATE_CHECKLIST.md`; this collects the deploy-shaped
subset in one place.)

1. **Domain + DNS.** The host subdomain choice under your domain and its
   records at your DNS provider; the SES DKIM/SPF/DMARC records (the clocks
   you started finish only when the records land); later, the OIDC redirect
   URI blessing for C3-1c.
2. **The billing account(s).** The AWS account root hygiene (MFA, billing
   alerts, a budget cap with a number you chose) — or the Render/Hetzner/OVH
   account + card if you fork to A/C. At the T1 rung: the Organization +
   account-per-rung structure (RD3-1) is an act only the root holder can
   perform.
3. **The secrets themselves.** `SPINE_SESSION_SECRET` minted at deploy
   (never hardcoded — the code already enforces the law's shape) · your
   funded `ANTHROPIC_API_KEY` (the $200/mo breaker ceiling and its two
   per-MTok rates still await your slate-I ratification) · Twilio creds +
   signing secret (2a/2b) · SES credentials/role (2c) · the future OIDC
   client secret (C3-1c). Every one enters the secrets home by your hand;
   none ever enters the repo.
4. **The region word.** D-007 left "us-east-2 or us-east-1" to be finalized
   at build — one word from you seals it (recommendation: us-east-2).
5. **The TSA name.** Which RFC-3161 authority the chain trusts is a
   founder/config choice by law (`anchor` seam; D-014) — a name, not a build.
6. **The lock itself.** Hosting · TLS · backups · monitoring · secrets ·
   cost — C3-1b ends at your word, and nothing above moves a byte until then.

---

*Sources — repo (at `7004651`): `packages/spine/pyproject.toml` (deps/floor) ·
`db/apply_harness.py:145` (the pgvector:pg18 pin) · `packages/spine/worker.py`
+ `intake/worker.py` (the two standing processes) · `api/app.py` (routes:
webhooks, `/n/{token}`) · `api/session.py` (the session-secret law) ·
`understand/provider.py`/`router.py` (the Anthropic seam + key law) ·
`proof/export.py` + `api/console_api.py:324` (the gated export) ·
`ARCHITECTURE.md` §6.5–6.6, §8.1–8.4, §9.1 · `DECISIONS.md` D-002 · D-006 ·
D-007 · D-008 · D-014 · `3_Engineering.md` E2.1–E2.2, E3.4 (Gate 4 drill
row), E9.4, E11.1–E11.2, E15.1–E15.4 · `WIRE_GATE_CHECKLIST.md` §2 ·
`fix_plan.md` C3-1b + "THE WIRE KEYS". Web (all fetched 2026-08-13): Render
docs — PG "13 through 18… defaults to 18", PITR 3d/7d, flexible plans,
$0.30/GB storage (render.com/docs/postgresql-creating-connecting, /postgresql-
refresh, /postgresql-backups) + pricing tiers per current published plans
(Starter $7 · Standard $25 · basic-1gb $19; re-check the live pricing page at
lock) · Fly MPG docs — "default Postgres 16", plans from $38 (fly.io/docs/mpg)
· Railway backup docs — daily/weekly/monthly snapshots, no PITR
(docs.railway.com/reference/backups) · AWS — Fargate $0.0404/vCPU-hr +
$0.00444/GB-hr (ARM $0.0324/$0.00356) (aws.amazon.com/fargate/pricing) · App
Runner $0.007/GB-hr provisioned + $0.064/vCPU-hr active
(aws.amazon.com/apprunner/pricing) · RDS db.t4g.medium $0.065/hr ≈ $47.5
single-AZ ≈ $95 Multi-AZ; t4g.micro ≈ $11.7, t4g.small ≈ $23.4
(instances.vantage.sh) · public IPv4 $0.005/hr ≈ $3.65/mo · SES $0.10/1k ·
Hetzner 2026-06-15 price adjustment — CX22 €7.99→€19.49 · CX32 €13.99→€35.49
· US CPX11 €5.99→€17.49 · CPX21 €11.99→€31.99 · CAX11 €4.49→€5.99
(docs.hetzner.com price-adjustment) · OVH 2026-03 ~+30%, VPS-1 ≈ $6.46 with
daily backups (vpsbenchmarks/learnwithhasan). Estimates marked ≈ are
decision-grade, not invoices; re-verify at lock.*

*The floor is yours. Nothing deploys, nothing is spent, until "Locked —
deploy it."*
