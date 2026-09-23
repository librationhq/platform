"""Offline planning arithmetic. No cloud/account calls, writes, or activation.

730 hours is a comparison month, not a claim about September's hour count.
Rates are public on-demand Ohio rates, independently extracted by the pricing
reviewer; see official-rates.json for source/region/SKU/date evidence.
"""
from decimal import Decimal as D
import json


def row(name, quantity, rate, unit):
    q, r = D(str(quantity)), D(str(rate))
    return dict(name=name, quantity=str(q), unit=unit, usd_per_unit=str(r),
                usd=str(q * r))


def scenario(private=True):
    hours = D(730)
    rows = [
        row("API ARM CPU: one 0.5 vCPU task", hours * D('.5'), '.03238', 'vCPU-hour'),
        row("API ARM memory: one 1 GiB task", hours, '.00356', 'GB-hour'),
        row("Two workers ARM CPU: each 0.25 vCPU", hours * D('.25') * 2, '.03238', 'vCPU-hour'),
        row("Two workers ARM memory: each 0.5 GiB", hours * D('.5') * 2, '.00356', 'GB-hour'),
        row("RDS PostgreSQL db.t4g.small Single-AZ", hours, '.032', 'instance-hour'),
        row("RDS gp3 Single-AZ", 20, '.115', 'GB-month'),
        row("Application Load Balancer", hours, '.0225', 'ALB-hour'),
        row("ALB traffic: assumed average one LCU", hours, '.008', 'LCU-hour'),
        row("Public IPv4: ALB two plus NAT one" if private else
            "Public IPv4: ALB two plus three tasks", hours * (3 if private else 5), '.005', 'address-hour'),
    ]
    if private:
        rows.append(row("One NAT gateway", hours, '.045', 'gateway-hour'))
    core = sum(D(r['usd']) for r in rows)
    return dict(rows=rows, core_usd=str(core),
                rounded_core_usd=str(core.quantize(D('.01'))))


result = {
    'scope': 'Forecast only; not a bill, performance qualification, spending authority or full platform operating cost.',
    'currency': 'USD', 'region': 'us-east-2', 'comparison_hours': 730,
    'private_gate_a': scenario(True), 'public_task_comparator': scenario(False),
    'sensitivities': {
        'one_extra_api_task_730h_compute_usd': str(D(730) * (D('.5') * D('.03238') + D('.00356'))),
        'extra_nat_730h_including_one_ipv4_usd': str(D(730) * (D('.045') + D('.005'))),
        'nat_processing_usd_per_GB': '.045',
        'extra_average_LCU_730h_usd': str(D(730) * D('.008')),
        'RDS_medium_MultiAZ_730h_plus_20GB_usd': str(D(730) * D('.129') + D(20) * D('.23')),
    },
    'excluded_not_zero': ['CloudWatch logs/metrics/alarms', 'S3/state/ECR storage and requests',
        'Secrets Manager and KMS', 'NAT bytes', 'cross-AZ and internet transfer',
        'extra/DR backup storage and transfer', 'restore/drill and rolling-deploy overlap',
        'RDS surplus CPU credits', 'DNS/domain charges', 'AWS support plans',
        'TSA/model/CMMS/email/SMS/push/monitoring vendor charges', 'human review and operations',
        'taxes and currency conversion'],
    'no_discounts_assumed': ['free tier', 'credits', 'Savings Plans', 'reserved instances', 'Spot'],
}

if __name__ == '__main__':
    print(json.dumps(result, indent=2))
