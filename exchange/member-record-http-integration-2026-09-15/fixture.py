"""Disposable fictional setup and independent durable-row assertions.

Notice rows are direct read fixtures, not run_send or producer qualification.
No admin endpoint is exposed; only the owned Python harness calls this module.
"""
from collections import Counter
import json

from packages.spine.notify.compose import artifact_hash


def prepare(admin, fixture):
    tenant = fixture['tenant']
    admin.execute("SET statement_timeout='8s'")
    admin.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                  "VALUES(%s,%s,'Fictional record HTTP campus',true)", (tenant, 'record-http-' + tenant))
    for label, member in fixture['members'].items():
        admin.execute("INSERT INTO spine.members(tenant_id,member_id,identity_namespace,subject,handle,"
                      "display_name,password_hash) VALUES(%s,%s,'synthetic-local',%s,%s,%s,crypt(%s,gen_salt('bf')))",
                      (tenant, member['id'], member['id'], member['handle'], 'Fictional ' + label, fixture['password']))
    admin.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))

    def notice(members, body='Use the other fictional entrance.', corrupt=False):
        card = admin.execute("INSERT INTO spine.cards(tenant_id,base) VALUES(%s,'triaged') RETURNING card_id", (tenant,)).fetchone()[0]
        admin.execute("INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) VALUES(%s,%s,0)", (tenant, card))
        notice_id = admin.execute("INSERT INTO spine.notices(tenant_id,card_id,audience_idx,owner_ref) "
                                  "VALUES(%s,%s,0,'fictional-owner') RETURNING notice_id", (tenant, card)).fetchone()[0]
        traces = []
        for member, _, _ in members:
            membership = admin.execute("INSERT INTO spine.memberships(tenant_id,member_ref,entity_ref,relation,"
                                       "valid_from,source,as_of,mirrored_at) VALUES(%s,%s,%s,'residence',"
                                       "now()-interval '1 day','fictional.canonical',now(),now()) RETURNING membership_id",
                                       (tenant, member, 'space-' + str(notice_id))).fetchone()[0]
            traces.append({'reason_refs': [str(membership)]})
        release = admin.execute("SELECT release_id FROM spine.releases WHERE kind='graph' ORDER BY release_id LIMIT 1").fetchone()[0]
        snapshot = admin.execute("INSERT INTO spine.impact_snapshots(tenant_id,card_id,criteria_version,graph_release_ref,"
                                 "memberships_digest,threshold_versions,recipient_count,inclusion_traces) "
                                 "VALUES(%s,%s,'fictional-record-http/v1',%s,%s,'{}',%s,%s) RETURNING snapshot_id",
                                 (tenant, card, release, bytes(32), len(members), json.dumps(traces))).fetchone()[0]
        own = admin.execute("SELECT template_release,template_id,template_slots,instruction FROM spine.notices "
                            "WHERE tenant_id=%s AND notice_id=%s", (tenant, notice_id)).fetchone()
        artifact = {'snapshot_id': str(snapshot), 'recipient_count': len(members), 'criteria_version': 'fictional-record-http/v1',
                    'criteria_trace': [], 'sample': [], 'sample_suppressed': True, 'k_threshold': 3,
                    'template_release': own[0], 'template_id': own[1], 'template_slots': own[2], 'instruction': own[3],
                    'rendered_body': body, 'link_rule': 'fictional-read-fixture'}
        digest = bytes(32) if corrupt else artifact_hash(artifact)
        approval = admin.execute("INSERT INTO spine.approvals(tenant_id,card_id,approver_ref,reason,rendering_hash,artifact) "
                                 "VALUES(%s,%s,'fictional-approver','fixture only',%s,%s) RETURNING approval_id",
                                 (tenant, card, digest, json.dumps(artifact))).fetchone()[0]
        admin.execute("UPDATE spine.notices SET approval_id=%s,state='dispatching',expiry=now()+interval '1 day' "
                      "WHERE tenant_id=%s AND notice_id=%s", (approval, tenant, notice_id))
        for member, channel, state in members:
            admin.execute("INSERT INTO spine.delivery_projections(tenant_id,notice_id,recipient_ref,channel,state,endpoint) "
                          "VALUES(%s,%s,%s,%s,%s,%s)", (tenant, notice_id, member, channel, state,
                           'fixture@example.edu' if channel == 'email' else '+15550100001'))
        return str(notice_id)

    own = fixture['members']['notice']['id'], 'sms', 'endpoint_suppressed'
    other = fixture['members']['notice_other']['id'], 'email', 'gateway_accepted'
    fixture['notices'] = {'shared': notice([own, other]),
                          'corrupt': notice([own], body='private fixture words', corrupt=True),
                          'other_only': notice([other])}


def verify(admin, fixture, observations):
    """Compare committed rows to actual HTTP metadata, including client rejects."""
    tenant = fixture['tenant']
    admin.execute("SET statement_timeout='8s'")
    admin.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
    reports = [o for o in observations if o['kind'] == 'report']
    reads = [o for o in observations if o['kind'] == 'record']
    logins = [o['identity'] for o in observations if o['kind'] == 'login']
    revoked = [o['session_id'] for o in observations if o['kind'] == 'revoked']
    assert len(reports) == 22 and all(o['status'] == 200 for o in reports)
    assert len(reads) == 14 and sorted(o['status'] for o in reads) == [200] * 10 + [401] * 2 + [409] * 2
    assert len(logins) == 6 and len(revoked) == 2
    assert len([o for o in observations if o['kind'] == 'logout']) == 2
    principals = {o['tenant_id'] + '/' + o['session_id']: o['member_id'] for o in logins}
    rows = admin.execute("SELECT i.receipt_id,i.request_id,i.report_id,i.source_id,i.original_card_id,i.comparison_available,"
                         "r.reporter_ref,r.verification_tier,r.provenance,r.origin_card_id,r.intake_receipt_id,i.source_kind "
                         "FROM spine.intake_receipts i JOIN spine.reports r ON r.tenant_id=i.tenant_id AND r.report_id=i.report_id "
                         "WHERE i.tenant_id=%s", (tenant,)).fetchall()
    actual = {str(row[0]): row for row in rows}
    assert len(actual) == len(rows) == 22
    assert admin.execute("SELECT count(*) FROM spine.intake_receipts WHERE tenant_id=%s", (tenant,)).fetchone()[0] == 22
    assert set(actual) == {o['receipt_id'] for o in reports}
    for observed in reports:
        row = actual[observed['receipt_id']]
        assert str(row[1]) == observed['request_id'] and str(row[2]) == observed['report_id'] == str(row[3])
        assert row[4] == row[9] and row[5] is True and row[0] == row[10] and row[11] == 'report'
        assert row[6] == principals[observed['scope']] and row[7] == 'authenticated_member'
        assert row[8]['source'] == 'member_web' and row[8]['chain'] == 'direct'
        assert row[8]['report_session_scope'] == observed['scope']
    sessions = admin.execute("SELECT session_id,member_id,revoked_at IS NOT NULL FROM spine.member_sessions WHERE tenant_id=%s", (tenant,)).fetchall()
    session_map = {str(row[0]): (str(row[1]), row[2]) for row in sessions}
    assert set(session_map) == {o['session_id'] for o in logins}
    for identity in logins:
        assert session_map[identity['session_id']] == (identity['member_id'], identity['session_id'] in revoked)
    successful = [o for o in reads if o['status'] == 200]
    expected = [{'_actor': {'type': 'human', 'ref': o['scope']['member_id']},
                 'scope': {'kind': 'member_record', 'member_ref': o['scope']['member_id']},
                 'view_kind': o['view_kind'], 'object_refs': o['object_refs'],
                 'pagination_cutoff': o['pagination_cutoff'], 'read_started_at': o['read_started_at']} for o in successful]
    audits = [row[0] for row in admin.execute("SELECT payload FROM spine.event_staging WHERE tenant_id=%s "
                                             "AND literal='access.member_view'", (tenant,)).fetchall()]
    canonical = lambda values: Counter(json.dumps(value, sort_keys=True, separators=(',', ':')) for value in values)
    assert len(audits) == 10 and canonical(audits) == canonical(expected)
    return {'accepted_report_count': len(rows), 'session_count': len(sessions), 'revoked_session_count': len(revoked),
            'http_record_successes': len(successful), 'http_record_refusals': len(reads) - len(successful),
            'matching_durable_access_rows': len(audits), 'empty_access_rows': sum(not o['object_refs'] for o in successful),
            'audit_comparison': 'Exact actor, member scope, view kind, ordered object references and both timestamp values; staged, not sealed',
            'notice_producer': 'Direct synthetic read fixtures only'}
