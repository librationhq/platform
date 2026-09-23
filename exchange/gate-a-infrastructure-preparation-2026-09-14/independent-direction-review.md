# Independent direction and forecast review — 2026-09-14

**ACCEPT for unratified direction-preparation scope only. No remaining material blocker found in the final proposal.** This is not an activation-ready, implementation, runtime, security-qualification or landing approval. The founder's selection, exact implementation, independent checks and bounded activation act remain future work. The existing infrastructure gate stays closed.

Reviewer: delegated independent reviewer `approval_code_review_one`; author of neither proposed direction nor forecast. T0, off-cliff, report-only. I first completed the separate [scaffold source audit](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/gate-a-infrastructure-preparation-2026-09-14/independent-scaffold-audit.md>); that report is evidence of defects and omissions, not a landing door for my own work.

## Exact reviewed versions

| Artifact | SHA-256 |
| --- | --- |
| [INFRASTRUCTURE-DECISION.md](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/gate-a-infrastructure-preparation-2026-09-14/INFRASTRUCTURE-DECISION.md>) | `a64c5181534d1d0707b18fd8305757b8b6a9dd5e35d63affe87ae2fc0adcac86` |
| [COST-FORECAST.md](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/gate-a-infrastructure-preparation-2026-09-14/COST-FORECAST.md>) | `65b9e4cda60659587b582b7dc0f65d1cb193ef413209309554c9585fb201911c` |
| [forecast.py](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/gate-a-infrastructure-preparation-2026-09-14/forecast.py>) | `d6bf0ba62f83dfa2e047a395c5d6af3c7dad9b01a6717b1b675024e839f64e2f` |
| [forecast.json](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/gate-a-infrastructure-preparation-2026-09-14/forecast.json>) | `40ba85ac208d8e0af31d677480cbaeefe81cef60e9fedc1997df5aca8daf24d5` |
| [official-rates.json](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/gate-a-infrastructure-preparation-2026-09-14/official-rates.json>) | `4c39ab107b3ae5e4eb1fb9b3beeea15b4c5f4937bb24b84e68a48892a52e8b1b` |
| [BUILDOUT-CHOICES-2026-09-14.md](</Users/deepankerseth/Work/libration-campaign/BUILDOUT-CHOICES-2026-09-14.md>) | `b144cb24dfeef5cd00d27d360528cc8b80e1997883efdedcd961176f1add6b31` |
| Prior independent scaffold audit | `b8728e981b141ebf4b176f2585dfdc20067d69168852ea8a1398f91eaa76afee` |

The two prose proposals were read whole. The arithmetic script and capture, reduced official rate evidence and targeted choices 25–29 were inspected. Public technical source checks included AWS App Runner availability/VPC behavior, ECS Express defaults and OpenTofu S3 locking. The scaffold audit records its own finite 18-file source set. I did not follow raw-price evidence paths, re-fetch the price catalogs, inspect an account, or rederive historical D-007 from canon in this follow-up. The pricing reviewer's rate extraction is separate evidence, not work I claim to have reproduced.

## Finding corrected before acceptance

**P2 — An anticipated App Runner migration was described as inevitable.** Initial direction SHA `48505a7d8b450da5b91a7d7d0abaa6aa481d79aa5c8c04bad1edac206afe7368`, lines 15 and 72, treated a future move as required. AWS says existing customers may continue; the cited notice announces no mandatory migration deadline. I reported the unsupported implication. Final lines 15 and 72 now describe migration risk, and line 80 discloses the correction. The recommendation for ECS remains a defensible engineering judgment without inventing an AWS deadline. [AWS availability notice](https://docs.aws.amazon.com/apprunner/latest/dg/apprunner-availability-change.html).

The parent also added a logging condition at final line 80. It properly bars raw bearer URLs, report bodies and credentials from request/access logs. This is a necessary design constraint for the proposed public ingress and operational telemetry; it is not evidence that current ALB, framework, proxy or exception logging meets it. The actual logging configuration and negative tests remain activation work.

## Basis for the bounded verdict

- **The proposed topology resolves real structural seams without a new product architecture.** Final direction lines 7–17 and 35–45 select a common ARM application digest for three processes, a separate migration artifact, private application subnets, isolated database subnets and explicit public HTTPS ingress. A single NAT, one API task, one task per worker and single-AZ RDS are repeatedly identified as fictional rehearsal assumptions. The document does not turn those settings into a redundant live-service claim or cancel the later reliability destination.
- **The alternatives are accurately bounded.** Standard ECS has explicit resource ownership; Express remains a conditional alternative requiring a demonstrated private-task/public-ingress configuration and one owner per property. AWS confirms Express's public-subnet/public-task versus private-subnet/internal-ALB defaults, x86 default, configurable custom task definition and default maximum of 20 tasks. The proposal does not assume its desired topology follows from selecting private subnets. [AWS Express resource defaults](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/express-service-work.html).
- **The privilege boundary remains a proposal.** Choice 27 retains founder account/billing, privileged setup, secret seating, immutable-retention acceptance and Gate A go. Choice 29 reserves safeguards and gate/reviewer changes while allowing ordinary regression tests under their existing rules. Direction lines 9, 42, 59–64 and 76–78 preserve these distinctions. No new credentials, role grant, retention number, appointed human or permission to implement a reserved change is supplied by accepting this review. The willing outside governance reader remains a separate unfilled prerequisite under choice 25.
- **State, migration and runtime permissions have distinct purposes.** Direction lines 41–53 call for digest-bound releases, historical migration verification, separate owner credentials, scoped runtime roles and a separate state bucket with locking and recovery. OpenTofu documents native S3 locking; the proposal correctly requires a selected, tested version rather than assuming the scaffold's broad constraint establishes support. The final design must still enforce image/release identity as well as role access: a generic ability to launch arbitrary code with a secret-bearing role would not satisfy the qualified-artifact claim. [OpenTofu S3 backend](https://opentofu.org/docs/language/settings/backends/s3/).
- **Monitoring and proof are requirements, not completed integrations.** Direction lines 44–55 and 63–66 retain external outage detection, missing telemetry, actual human alert receipt, S3/TSA integration and independent restore/export verification. Runtime WORM writing and cold deployment monitoring must retain separate least-privilege scopes, as the scaffold audit explains. NAT is expressly not an exfiltration control. A safe raw-log configuration and a confirmed/authenticated SNS-to-ntfy integration remain necessary.
- **Costs are scenarios with material exclusions.** The forecast prices one exact 730-hour footprint, expressly labels one average LCU and address counts as assumptions, and separates operational, provider, restoration, staffing and tax costs. Its USD 175 recommendation is a discretionary planning allowance, not a guaranteed cap or complete operating cost. The USD 25 allowance must become priced quantities before activation. Budget alerts are correctly described as delayed signals, with no unauthorized evidence destruction or interruption of governed actions to meet a cost target.

## Independent arithmetic result and limits

I executed the inspected `forecast.py` as an offline printing program, parsed its output, and compared it with `forecast.json`. They were equal. Every line-item quantity times rate and both subtotal sums reproduced independently:

| Scenario/check | USD |
| --- | ---: |
| Private fictional core | 120.56 |
| Public-task comparator core | 95.01 |
| Private minus public comparator | 25.55 |
| Additional continuous API compute | 14.4175 |
| Additional NAT plus its IPv4 | 36.50 |
| Additional average LCU | 5.84 |
| Medium one-standby Multi-AZ RDS plus storage | 98.77 |
| That database substitution within the private scenario | 193.67 |

The script's rates match the named Ohio/on-demand dimensions in `official-rates.json`; I did not perform a second independent capture of those public catalog rows. The database substitution check was labeled “PITR class substitution” in my transient terminal printout; that label was imprecise. The actual calculation and the proposal both substitute the medium Multi-AZ database/storage cost, not a price for PITR.

No actual usage, capacity, service eligibility, bill, migration behavior, IAM enforcement, restore timing or alert receipt was measured. No broad tests, provider/network application calls, database calls or cloud actions were run. Only the separate scaffold report and this follow-up report were authored.

**Explicit stop:** this bounded preparation review is complete. All implementation, exact activation-packet preparation and reserved decisions remain with their authorized owners; this verdict arms no account action or deployment.

