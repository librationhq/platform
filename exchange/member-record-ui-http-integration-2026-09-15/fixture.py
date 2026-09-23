"""Fictional UI-to-HTTP assertions; shared notice setup is not a producer."""
from collections import Counter
import json

from member_record_http_fixture import prepare  # exact inherited, finite binding


def verify(admin, fixture, observations):
    tenant = fixture['tenant']
    admin.execute("SET statement_timeout='8s'")
    admin.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
    reports = [o for o in observations if o['kind'] == 'report']
    reads = [o for o in observations if o['kind'] == 'record']
    logins = [o['identity'] for o in observations if o['kind'] == 'login']
    logouts = [o for o in observations if o['kind'] == 'logout']
    requests = [o for o in observations if o['kind'] == 'request']
    assert len(reports) == 1 and reports[0]['status'] == 200
    assert len(logins) == len(logouts) == 2
    assert {o['member_id'] for o in logins} == {fixture['members'][k]['id'] for k in ('alpha', 'notice')}
    assert len(reads) == 6 and all(o['status'] == 200 for o in reads)
    assert [o['view_kind'] for o in reads if o['label'] == 'alpha'] == ['reports', 'notices', 'reports', 'reports']
    assert [o['view_kind'] for o in reads if o['label'] == 'notice'] == ['reports', 'notices']
    assert len([o for o in requests if o['status'] == 401]) == 1
    assert all(o['status'] == 200 or (o['label'] == 'notice' and o['path'] == '/api/member/session/context'
                                    and o['status'] == 401) for o in requests)
    rows = admin.execute("SELECT i.receipt_id,i.request_id,i.report_id,i.source_id,i.original_card_id,i.comparison_available,"
                         "r.reporter_ref,r.verification_tier,r.provenance,r.origin_card_id,r.intake_receipt_id,i.source_kind "
                         "FROM spine.intake_receipts i JOIN spine.reports r ON r.tenant_id=i.tenant_id AND r.report_id=i.report_id "
                         "WHERE i.tenant_id=%s", (tenant,)).fetchall()
    assert len(rows) == 1
    row, observed = rows[0], reports[0]
    assert str(row[0]) == observed['receipt_id'] and str(row[1]) == observed['request_id']
    assert str(row[2]) == observed['report_id'] == str(row[3])
    assert row[4] == row[9] and row[5] is True and row[0] == row[10] and row[11] == 'report'
    assert row[6] == fixture['members']['alpha']['id'] and row[7] == 'authenticated_member'
    assert row[8]['source'] == 'member_web' and row[8]['chain'] == 'direct'
    assert row[8]['report_session_scope'] == observed['scope']
    assert admin.execute("SELECT count(*) FROM spine.intake_receipts WHERE tenant_id=%s", (tenant,)).fetchone()[0] == 1
    sessions = admin.execute("SELECT session_id,member_id,revoked_at IS NOT NULL FROM spine.member_sessions WHERE tenant_id=%s", (tenant,)).fetchall()
    assert {(str(s), str(m), revoked) for s, m, revoked in sessions} == {
        (o['session_id'], o['member_id'], True) for o in logins}
    assert {o['session_id'] for o in logouts} == {o['session_id'] for o in logins}
    expected = [{'_actor': {'type': 'human', 'ref': o['scope']['member_id']},
                 'scope': {'kind': 'member_record', 'member_ref': o['scope']['member_id']},
                 'view_kind': o['view_kind'], 'object_refs': o['object_refs'],
                 'pagination_cutoff': o['pagination_cutoff'], 'read_started_at': o['read_started_at']} for o in reads]
    audits = [row[0] for row in admin.execute("SELECT payload FROM spine.event_staging WHERE tenant_id=%s "
                                             "AND literal='access.member_view'", (tenant,)).fetchall()]
    canonical = lambda values: Counter(json.dumps(value, sort_keys=True, separators=(',', ':')) for value in values)
    assert len(audits) == 6 and canonical(audits) == canonical(expected)
    return {'accepted_report_count': len(rows), 'session_count': len(sessions), 'revoked_session_count': len(logouts),
            'http_request_count': len(requests), 'http_record_successes': len(reads), 'matching_durable_access_rows': len(audits),
            'empty_access_rows': sum(not o['object_refs'] for o in reads),
            'audit_comparison': 'Exact actor, scope, kind, ordered references and both time values; staged, not sealed',
            'notice_producer': 'Inherited direct synthetic read fixtures only'}
