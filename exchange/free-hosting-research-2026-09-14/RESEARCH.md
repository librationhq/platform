# Q9: free hosting from first principles — 14 September 2026

**Research only; T0, off-cliff.** Independent researcher `/root/free_hosting_research`, commissioned by the founder through the root agent. No account inventory, eligibility check, credentials, provider API invocation, installation, test, deployment, spend, contact, or landing occurred. Only this report was written. The four parked packages were neither read nor touched. The earlier ECS proposal remains a proposal. This report is not a landing review or provider qualification.

## Recommendation

**Do not buy or continuously run a cloud environment merely to resume software development.** Build and exercise the actual Python services, PostgreSQL and browser journeys locally on existing equipment. Open-source software can avoid a new software subscription; it cannot manufacture independent infrastructure or third-party service entitlements. “No new provider spend” also does not mean electricity, existing equipment, model usage or human work has no cost.

The underlying need is reliable execution and evidence: the API must serve people, workers must make progress without a browser request, durable PostgreSQL must preserve transactions and role boundaries, external providers must reach callbacks, and proof and recovery must remain available after failures. Those needs become external qualification requirements at specific milestones. A permanently running AWS deployment is not itself a software-build prerequisite. The parent independently examines the repository's exact sequencing; the founder has now retained **pilot-first integration qualification**, with its completion dependency.

**First-best route:** local implementation and release preparation now; later, a bounded qualification window on the committed AWS services, using existing eligible credits or an approved startup grant if available. Keep the AWS/PostgreSQL/storage contracts stable and avoid migration work undertaken only to chase a temporary offer. Start expiring trials when the software, people, sandbox access and approval packet are ready. Credits can make an eligible window cost no cash; nobody has established that Libration has them.

**Second-best if zero hosted cash outlay is an absolute present constraint and remote rehearsal is valuable:** a replaceable Oracle Always Free ARM environment, running the same containers and self-managed PostgreSQL. It is a rehearsal environment, with explicit evidence gaps below, not silent acceptance of a new production provider or substitute AWS qualification. If managed database qualification and an existing Microsoft relationship matter more than perpetual free compute, Azure's time-limited offer is stronger; inspect actual entitlement before choosing it. Neither alternative is needed for local development.

## What the current official offers establish

| Candidate | Actual offer and constraints | Consequence for Libration |
|---|---|---|
| **AWS Free Plan** | New customers only, including no prior AWS account: $100 initial credit plus up to $100 earned; valid payment method required. No usage bill while remaining on Free Plan; ends at six months or credit exhaustion. Account then closes and access is lost; restoration during the 90-day retention period requires Paid Plan. | A temporary experiment, not perpetual free hosting or durable evidence custody. Account eligibility is unknown. [AWS FAQ](https://aws.amazon.com/free/free-tier-faqs/) |
| **AWS plan compatibility** | Creating/joining Organizations or setting up Control Tower automatically upgrades to Paid Plan and immediately expires Free Tier credits. Free Plan also cannot receive other promotional credits. RDS Free Plan allows PostgreSQL on `db.t3.micro`/`db.t4g.micro`, Single-AZ. | The committed organization/account structure and proposed `db.t4g.small` do **not** fit this Free Plan unchanged. Do not drop account separation or database qualification to preserve credits. [Plan rules](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html), [RDS offer](https://aws.amazon.com/rds/free/), [RDS restrictions](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Welcome.html) |
| **AWS Activate** | Current Founders offer starts at $1,000; selected participants may reach $5,000. Requires application, eligible startup status and an AWS Paid Tier account. Award, expiry and eligible charges require actual confirmation. | Most promising subsidy for the existing architecture. Paid Plan means metered liability beyond coverage; it need not mean a fixed subscription or minimum commitment. No grant is presumed. [Activate](https://aws.amazon.com/startups/credits/), [pay-as-you-go plan](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html) |
| **Google Cloud** | Eligible new users: $300/90 days, payment verification, no trial usage bill; resources stop when trial/credit ends unless upgraded. Continuing Free Tier requires an active billing account; paid-account overages are charged. One eligible US `e2-micro` plus 30 GB standard disk is recurring free allowance. | Useful temporary lab, but the VM is 1 GB RAM and 0.25 sustained fractional vCPU; it is not a demonstrated three-process/database capacity. External IPv4 separately costs $0.005/hour after one free hour/month. [Free program](https://docs.cloud.google.com/free/docs/free-cloud-features), [VM shape](https://docs.cloud.google.com/compute/docs/general-purpose-machines), [network pricing](https://cloud.google.com/vpc/network-pricing) |
| **Cloud Run / Cloud SQL** | Worker pools have 384,204 free vCPU-seconds/month at Iowa pricing, about 106.7 hours at one vCPU, not a continuous month. Cloud Run supports Linux x86_64; ARM-only images are insufficient. Cloud SQL's separate 30-day trial has fixed configuration, no SLA and no backups/restoration except a charged final backup. | Request-driven free compute must not idle the existing workers. Ordinary Cloud SQL consumed against trial credits differs from the restricted free-trial instance; the latter cannot prove restore acceptance. [Run pricing](https://cloud.google.com/run/pricing), [runtime contract](https://docs.cloud.google.com/run/docs/container-contract), [SQL trial](https://docs.cloud.google.com/sql/docs/postgres/free-trial-instance) |
| **Oracle Always Free** | Current canonical docs: A1 allowance 1,500 OCPU-hours/9,000 GB-hours monthly, described as 2 OCPUs/12 GB; 200 GB block storage, five volume backups and 20 GB combined object storage in Always-Free-only state. Home-region capacity may be unavailable; idle compute may be reclaimed after a seven-day low-utilization window. | Strongest examined recurring free VM capacity for a small replaceable lab. PostgreSQL must be operated by us; Oracle's free Autonomous Database is not PostgreSQL. Backups, security patching and recovery become our work. [Resource limits](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm) |
| **Oracle account/reliability** | Card verification and one free account per person; no Free Tier SLA and no support service requests for Always-Free-only users. An older official resource mirror still says 4 OCPUs/24 GB, conflicting with the current canonical/general pages. | Size conservatively to 2/12 and verify the actual offer before setup; do not assert grandfathering. No artificial load to evade idle reclamation. This offer cannot establish the committed live reliability contract. [FAQ](https://www.oracle.com/cloud/free/faq/), [older conflicting mirror](https://docs.public.content.oci.oraclecloud.com/iaas/Content/FreeTier/resourceref.htm), [general current page](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier.htm) |
| **Azure** | New customers: $200/30 days with spending protection. Continuing service requires choosing pay-as-you-go. Twelve-month allowances include PostgreSQL B1MS 750 hours/month with 32 GB database and 32 GB backup, and 750 hours each of named VM shapes including ARM B2pts v2. Container Apps has limited recurring free compute, not unlimited worker runtime. | Credible managed rehearsal alternative, not perpetual free full platform. Networking, immutable storage, monitoring, expiry and target PostgreSQL behavior need separate accounting and qualification; changing provider requires a founder decision. [Account rules](https://azure.microsoft.com/en-us/pricing/purchase-options/azure-account), [free service amounts](https://azure.microsoft.com/en-us/pricing/free-services/) |

AWS ECS orchestration has no extra fee for ordinary EC2/Fargate use; the runtime is metered. The official general Free Plan pages inspected did **not** conclusively establish Fargate-specific Free Plan eligibility or this exact resource combination. ECS Anywhere's offer is not that evidence. The account/Organizations and RDS mismatches already prevent promising the proposed footprint is protected by Free Plan. [ECS pricing](https://aws.amazon.com/ecs/pricing/), [Fargate pricing](https://aws.amazon.com/fargate/pricing/), [container offers](https://aws.amazon.com/free/containers/).

## What free software can and cannot replace

PostgreSQL is available under a permissive license. Podman is an open-source OCI runtime, and OpenTofu is open-source infrastructure tooling. They provide a standardized route without a new hosting subscription; existing working tooling should be reused, and substitutions still need ordinary compatibility verification. A self-managed server transfers database administration, OS maintenance, backup and recovery responsibility to Libration. [PostgreSQL license](https://www.postgresql.org/about/licence/), [Podman](https://docs.podman.io/en/latest/), [OpenTofu](https://opentofu.org/docs/intro/).

Do not switch to an ostensibly free “PostgreSQL-compatible” database without preserving the actual safeguards. Aurora DSQL, for example, moves foreign-key and trigger responsibilities into applications, lacks PL/pgSQL and uses different locking/DDL semantics. That would be a substantive redesign, not a free RDS replacement. [AWS migration differences](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-postgresql-compatibility-migration-guide.html).

Local tests can establish product behavior, real PostgreSQL constraints/RLS, crashes/retries, migration mechanics, browser flows and portable export verification within their measured boundaries. They cannot establish Amazon IAM/RDS restrictions, real S3 retention, independent TSA issuance, public callback/delivery behavior, external alert receipt, managed restore or a campus vendor's actual contract. A free HTTPS tunnel would expose a running machine; it would not supply independent uptime, durable storage, background execution while the host sleeps, or cloud qualification.

Proof retention particularly outlives a test session. S3 Compliance-mode retained versions cannot simply be removed to end a trial bill; trial account closure is not a qualified evidence-retention plan. Retention duration, readable export, key custody and exit cost remain explicit before any immutable write. Local emulation or another provider's similarly named lock is not qualification of the committed S3 control. [S3 Object Lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html).

## Decision consequences and remaining evidence

No examined offer establishes the complete committed hosted platform at zero cost indefinitely. That is narrower than claiming such a system is impossible. Actual workload, present accounts, usable credits and vendor entitlements remain unknown. Paid usage may become necessary for independent retention, redundant live resources, sustained workers, model/API evaluation, messaging, TSA service, vendor sandbox access and human qualification; none is priced at zero without evidence.

The local-first route preserves scope and portability with little reversal cost. Trial/provider substitution adds IAM, storage, secrets, release and operational integration work; migration of retained evidence is harder to reverse than changing compute sizes. Do not spend that work merely to save an unneeded monthly lab bill. Change the recommendation if an existing reputable environment already satisfies the needed contracts, AWS access/credits fail at the real qualification milestone, or measured economics justify an explicitly governed provider move.

The next useful founder input is **existing account/credit entitlement and billing constraints, without secrets**. Do not request approval for an unpriced subscription now. Return later with the smallest adequate qualification window, actual eligible credits, any uncovered cost, exact retention/exit duties and required reserved actions. Existing founder-controlled setup and activation boundaries remain. Q10's pilot-first decision is preserved; no reference integration is claimed qualified before its required counterpart exists.

Research stops here. Root should reconcile these findings with its independent repository assessment and present the Q9 recommendation; no provider selection or implementation follows from this report.

## Follow-up: future runtime and Oracle's proof capability

The spending date and deployment architecture are separate choices. **My future-runtime preference remains ordinary ECS/Fargate plus managed PostgreSQL**, not because it was proposed earlier: separate task isolation and lifecycles fit the API and unattended workers, while AWS manages host provisioning and patching. That saves recurring infrastructure operation for a small team. It still costs money/credits and requires careful IAM, networking, image, migration and recovery work. A single VM with containers and PostgreSQL has fewer initial resources and can cost less, but combines failure domains and makes Libration responsible for host and database operations. Favor it if measured workload, available operational expertise and total operating cost justify that responsibility. Neither candidate has been qualified here. [Fargate execution model](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html).

Oracle is a substantive alternative, not disqualified because it is free. Its Object Storage supports irrevocable retention-rule locks after a mandatory **14-day delay**. Rules block object modification/deletion; active retention and enabled object versioning cannot coexist. The Always Free allowance includes Standard Object Storage, and the retention documentation does not name a paid-only restriction; this is evidence of a plausible free proof-storage path, **not verified account entitlement or equivalence to S3's version-specific contract**. Unique immutable object naming, receipts, adapters, exit behavior and the lock delay would need explicit design and qualification. The actual differentiators are reclamation/capacity uncertainty, self-managed PostgreSQL, different account/security controls and storage semantics—not a presumption that paid infrastructure is already trustworthy. A complete fictional OCI environment could be credible if these obligations are met and the founder explicitly amends the provider contract. [Oracle retention and feature interactions](https://docs.oracle.com/en-us/iaas/Content/Object/Tasks/usingretentionrules.htm).


## Root reconciliation with the actual platform

The root hand read the completed independent report above at SHA-256
`a180cb9c652749ebba034be053681c70d9ad07c32886fc17206d43b0e53e7bc3`.
Root separately read D-007 and D-081 in DECISIONS.md, ARCHITECTURE §9.1,
GROUNDWORK §6, infra/README.md and the relevant scaffold files, Dockerfile,
packages/spine/pyproject.toml and both worker entry points. D-081 explicitly
retains local development. The image carries one application with three process
commands; the worker clocks run independently of browser requests. Neither
Fargate nor a continuously paid cloud environment is necessary merely to write,
exercise and integrate that software locally.

Hosted qualification earns different evidence: real account/role isolation,
managed PostgreSQL privileges and restore, independent storage retention,
public provider callbacks and alerts. Local execution cannot substitute for those
claims. The existing full-platform obligations remain, as does the newly selected
pilot-first reference-integration qualification dependency. The $175 planning
allowance described a continuously running fictional staging scenario; it is not
the price of beginning local development or a subscription authorization.

Root independently checked the key public facts supporting the decision: AWS
Free Plan expiry/Organizations credit loss, RDS allowed micro shapes, Activate's
application/Paid Tier conditions, ECS runtime metering, Oracle's canonical 2/12
allowance and reclamation rule, its 14-day retention-lock delay and versioning
interaction, Azure's pay-as-you-go continuation, and the restricted Cloud SQL
trial's lack of backup/restore. Those checks support the bounded recommendation;
they do not verify every table detail or any account entitlement.

Recommended revised Q9: local software work with no new provider purchase now;
prepare standard AWS ECS/Fargate and managed PostgreSQL as the future deployment
direction, while keeping account setup, credit application, exact budget,
retention and activation as explicit later acts. Provision only when an adequate
qualification window is ready, after checking actual credit coverage and any
uncovered cost. If a remotely available, recurring-free environment is required
before paid hosting, OCI is the strongest examined candidate; prepare its exact
provider/operations/storage differences for a founder decision, without waiving
acceptance or treating it as already equivalent to AWS. No provider is selected
by this recommendation, and no new implementation authority is inferred.
