"""Pre-successor legacy input. SOURCE ONLY; never call after R2 installation.

The future independently reviewed installer supplies a fresh exclusively owned
baseline database, fixed-main Python/import closure, explicit preallocated per-method synthetic tenant,
and its real installer connection. This does not install schemas or accept them.
"""
from __future__ import annotations
from uuid import uuid4
from psycopg.pq import TransactionStatus
from packages.spine.intake.intake import intake_report

KINDS=('legacy_receipt','foreign_receipt','foreign_policy','missing_version')

def seed_legacy(*,conn,tenant_id):
    if conn.closed or not conn.autocommit or conn.info.transaction_status!=TransactionStatus.IDLE:
        raise RuntimeError('RET1_SEED_OWNER_STATE')
    if conn.execute("SELECT to_regnamespace('retention_private')").fetchone()[0] is not None:
        raise RuntimeError('RET1_SEED_SUCCESSOR_ALREADY_PRESENT')
    if conn.execute('SELECT spine.current_tenant()').fetchone()[0]is None:
        raise RuntimeError('RET1_SEED_TENANT_ABSENT')
    if str(conn.execute('SELECT spine.current_tenant()').fetchone()[0])!=str(tenant_id):
        raise RuntimeError('RET1_SEED_TENANT_BINDING')
    rows=[]
    for kind in KINDS:
        marker='Fictional pre-successor report '+uuid4().hex
        ref='fictional-legacy-person-'+uuid4().hex
        result=intake_report(conn,tenant_id=tenant_id,source_channel='member_web',
            reporter_ref=ref,verification_tier='unverified',content_text=marker,
            provenance={'source':'web','chain':['fictional pre-successor local seed']},
            intake_priority='normal')
        report=conn.execute('SELECT received_at FROM spine.reports WHERE tenant_id=%s AND report_id=%s',(tenant_id,result['report_id'])).fetchone()
        stage=conn.execute("SELECT staging_id,payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='report.received' ORDER BY staging_id",(tenant_id,result['card_id'])).fetchall()
        if report is None or len(stage)!=1 or not stage[0][1].get('content_commitment',{}).get('dek_ref'):
            raise RuntimeError('RET1_SEED_NATIVE_BIRTH_UNAVAILABLE')
        rows.append({'kind':kind,'tenant_id':str(tenant_id),
            'report_id':str(result['report_id']),'card_id':str(result['card_id']),
            'received_staging_id':str(stage[0][0]),'source_dek_id':str(stage[0][1]['content_commitment']['dek_ref']),
            'received_at':report[0].isoformat(),'source_marker':marker,'person_ref':ref})
    if conn.execute("SELECT to_regnamespace('retention_private')").fetchone()[0] is not None:
        raise RuntimeError('RET1_SEED_SUCCESSOR_APPEARED')
    return {'version':1,'basis':'fixed-main-before-successor','tenant_id':str(tenant_id),'rows':rows}
