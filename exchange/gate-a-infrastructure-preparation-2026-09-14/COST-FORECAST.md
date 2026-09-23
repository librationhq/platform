# Gate A cost forecast — 14 September 2026

**Planning evidence only.** The founder still owns all billing, resource setup and activation. This is neither an actual AWS bill nor authority to spend. It prices the proposed fictional footprint in Ohio, using public on-demand USD rates with no free tier, credits, reserved commitment or Spot discount. `official-rates.json` records the independent public-source extraction. `forecast.py` prints the arithmetic without network access or writes; `forecast.json` is its capture.

A comparison month is **730 hours**. One API task at 0.5 vCPU/1 GiB and two workers each at 0.25 vCPU/0.5 GiB run continuously. RDS is db.t4g.small Single-AZ with 20 GB-month of gp3. The ALB is assumed to average one LCU across the month; this is a traffic scenario, not a measured requirement or included free allowance. Public IPv4 counts are a minimum planning assumption that can grow with load-balancer scaling or deployment overlap.

| Core component | Rate basis | Private tasks + one NAT | Public-task comparator |
|---|---|---:|---:|
| API plus two ARM workers | $0.03238/vCPU-hour + $0.00356/GB-hour | $28.835 | $28.835 |
| RDS small Single-AZ + 20 GB gp3 | $0.032/hour + $0.115/GB-month | $25.660 | $25.660 |
| ALB + assumed one LCU | $0.0225/hour + $0.008/LCU-hour | $22.265 | $22.265 |
| Public IPv4 | $0.005/address-hour; 3 versus 5 addresses | $10.950 | $18.250 |
| NAT gateway fixed hours | $0.045/hour | $32.850 | $0.000 |
| **Core monthly subtotal** | Summed without intermediate rounding | **$120.560** | **$95.010** |

The private topology's difference is **$25.55/month** before NAT processing and transfer. NAT processing adds $0.045/GB; a 10 GB example adds $0.45. This price covers connectivity, not destination filtering or exfiltration prevention. [AWS Fargate](https://aws.amazon.com/fargate/pricing/), [RDS PostgreSQL](https://aws.amazon.com/rds/postgresql/pricing/), [load balancing](https://aws.amazon.com/elasticloadbalancing/pricing/), [VPC and IPv4](https://aws.amazon.com/vpc/pricing/).

## Budget recommendation and limits

For planning, reserve **$175/month for the fictional AWS environment**, subject to the final activation packet and the founder's explicit budget decision. This is a discretionary planning allowance, not an AWS quote: $120.56 core, roughly $25 for low-volume operational/storage usage, with about $29 of remaining headroom. The $25 is an engineering allowance whose individual usage assumptions must be replaced by measured or configured quantities before approving activation. Do not present $175 as a guaranteed cap or as Libration's full monthly operating cost.

The subtotal excludes logs, metrics and alarms; S3, state and ECR storage/requests; Secrets Manager/KMS; NAT bytes; cross-AZ/internet transfer; additional and cross-region backups; RDS surplus CPU credits; DNS/domain and support charges; restoration drills and rollout overlap. Model qualification, both TSA services, messaging, chosen CMMS, external monitoring and human review/operations are separate resource lines. Their unknown cost is not zero. Taxes and currency conversion are additional.

Proposed controls: tag each resource by environment/owner; limit API/worker desired counts and release overlap; bound fictional intake, model use, payloads and log growth; use provider quotas; alert on actual and forecast spending at 50%, 80% and 100% of the ratified budget. A budget alert is delayed and cannot guarantee a hard stop. Record who will act on it. Do not automatically destroy retained evidence, interrupt a governed real-person action or silently stop monitoring to meet a cost target. Only pre-agreed fictional load generation or optional experiments may pause automatically. [AWS budget latency](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html).

No spend question is asked yet: this is a hosting-direction decision. The final plan must price the chosen providers, backup/retention quantities, alarm/monitoring delivery and temporary drill resources before the founder's actual activation approval.

## Sensitivities and the full destination

- One additional continuously running API task adds **$14.4175/month** of ARM compute, before traffic and any public address cost.
- One additional NAT and its public IPv4 add **$36.50/month**, before processing and transfer.
- Each additional average LCU adds **$5.84/month** over 730 hours.
- db.t4g.medium Multi-AZ with one standby is **$0.129/hour**, and Multi-AZ gp3 is **$0.23/GB-month**: **$98.77/month** at 730 hours and 20 GB-month. Replacing only the fictional small Single-AZ database with this original D-007 class increases the private subtotal to **$193.67**. This isolated substitution is not a live-ready cost estimate: redundant API/egress, DR, load, monitoring, support and staffed operation remain additional.

Single-AZ fictional qualification is not acceptance of a nonredundant live service. The live operating cost and reliability contract must be measured and ratified before real-data activation. Do not buy long-term compute commitments until measured utilization justifies them.

The previous scaffold's approximately $57–65/month claim is not a qualified forecast for this full three-process deployment. It omits newly required topology and operating work; the platform must not quietly lose capabilities to preserve that number.
