from pathlib import Path
root=Path('exchange/r3-intake-engagement-2026-09-15')
p=root/'files/packages/spine/api/app.py';s=p.read_text()
s=s.replace('from pydantic import BaseModel, ConfigDict, Field','from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator')
s=s.replace('from packages.spine.intake.damper import submit_report','from packages.spine.intake.receipt_intake import (submit_received_report, is_r3_card,\n    ReceiptInputMismatch, ReceiptInputUnavailable, RECEIPT_GENERATION)')
s=s.replace('from packages.spine.tenancy import assert_session_tenant','from packages.spine.tenancy import assert_session_tenant, tenant_transaction')
start=s.index('class ReportIn(');end=s.index('\n\nSMS_CHANNEL',start)
part=s[start:end].replace('content_text: str = Field(min_length=1, max_length=20_000)', 'content_text: str = Field(min_length=0, max_length=20_000)\n    request_id: uuid.UUID | None = None\n    affirmative_emergency_request: StrictBool = False')
part+='''\n    @model_validator(mode='after')
    def body_or_affirmative_request(self):
        from packages.spine.reasons import has_visible_character
        if not has_visible_character(self.content_text) and not (
                self.affirmative_emergency_request and self.content_text == ''):
            raise ValueError('A report needs text or an affirmative emergency request.')
        return self
'''
s=s[:start]+part+s[end:]
s=s.replace('    body: str = Field(min_length=1, max_length=20_000)\n', '    body: str = Field(min_length=1, max_length=20_000)\n    request_id: uuid.UUID | None = None\n')
s=s.replace('class SmsInboundOut(BaseModel):\n    reply: str', '''class SmsInboundOut(BaseModel):
    receipt_id: str | None = None
    request_id: str | None = None
    receipt_generation: Literal['r3-intake-receipt/v1'] | None = None
    admission_state: Literal['admitted','overflowed','pending','unavailable'] | None = None
    reply: str''')
s=s.replace('class ReportOut(BaseModel):','''class ReportOut(BaseModel):
    receipt_id: str
    request_id: str | None = None
    receipt_generation: Literal['r3-intake-receipt/v1']
    admission_state: Literal['admitted','overflowed','pending','unavailable']''')
s=s.replace('                card_id, overlay = row\n', '''                card_id, overlay = row
                if is_r3_card(cur,tenant_id=tenant_id,card_id=card_id):
                    raise HTTPException(409,'This receipt generation cannot use the legacy handoff callback.')
''',1)
start=s.index('def create_report(');end=s.index('\n\n# §5.6/§5.9',start)
s=s[:start]+'''def create_report(body: ReportIn) -> ReportOut:
    from fastapi import HTTPException
    tenant_id = os.environ['SPINE_TENANT_ID']
    with _conn() as conn:
        try:
            out = submit_received_report(
                conn,tenant_id=tenant_id,request_id=body.request_id,
                affirmative_emergency_request=body.affirmative_emergency_request,
                source_channel=MEMBER_WEB_CHANNEL,reporter_ref=body.reporter_ref,
                verification_tier=_witnessed_tier(),content_text=body.content_text,
                occurred_at=body.occurred_at,provenance=_server_provenance())
        except (ReceiptInputMismatch,ReceiptInputUnavailable) as exc:
            raise HTTPException(409,str(exc)) from exc
    return ReportOut(receipt_id=out['receipt_id'],request_id=out['request_id'],
                     receipt_generation=out['receipt_generation'],admission_state=out['admission_state'],
                     disposition='admitted' if out['disposition']=='admitted' else 'queued',
                     card_id=out.get('card_id'),report_id=out.get('report_id'),
                     emergency_redirect=out['emergency_redirect'],
                     safety_line_elevated=_safety_line_elevated())
'''+s[end:]
# SMS directory observation is a separate clean LOCAL unit. Retry comparison
# ignores this new observation and returns the original accepted generation.
start=s.index('    with _conn() as conn:',s.index('def sms_inbound'))
end=s.index('    hit = tripwire_hit(body.body)',start)
old=s[start:end]
old=old.replace('        with conn.cursor() as cur:', '        with tenant_transaction(conn,tenant_id=tenant_id), conn.cursor() as cur:',1)
old=old.replace('            cur.execute("SELECT set_config(\'app.tenant_id\', %s, false)",\n                        (tenant_id,))\n','')
old=old.replace('        out = submit_report(\n            conn, tenant_id=tenant_id,', '        out = submit_received_report(\n            conn, tenant_id=tenant_id,request_id=body.request_id,\n            affirmative_emergency_request=forced_redirect,')
s=s[:start]+old+s[end:]
s=s.replace('    received = ("Your report was received."', '    received = ("Your report was received. Its admission status is unavailable."\n                if out["admission_state"] == "unavailable" else\n                "Your report was received."')
s=s.replace('    return SmsInboundOut(reply=reply, disposition=disposition,\n                         emergency_redirect=bool(redirect))', '''    return SmsInboundOut(reply=reply, disposition=disposition,
                         emergency_redirect=bool(redirect),receipt_id=out['receipt_id'],
                         request_id=out['request_id'],receipt_generation=out['receipt_generation'],
                         admission_state=out['admission_state'])''')
p.write_text(s)
# Shared actual performer, so console direct route cannot bypass the generation fence.
p=root/'files/packages/spine/triage/release.py';s=p.read_text()
s=s.replace('            assert_session_tenant(cur, tenant_id)\n', '''            assert_session_tenant(cur, tenant_id)
            from packages.spine.intake.receipt_intake import is_r3_card
            cur.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR NO KEY UPDATE',
                        (tenant_id,card_id))
            cur.fetchone()
            if is_r3_card(cur,tenant_id=tenant_id,card_id=card_id):
                raise ValueError('This receipt generation requires its current engagement handoff.')
''')
p.write_text(s)
# No duplicate API performer: that route already calls the guarded release function.
# This annotation records the generation fence at its actual call site.
p=root/'files/packages/spine/api/console_api.py';s=p.read_text()
pos=s.index('            confirm_handoff(',s.index('def console_handoff_confirmed'))
s=s[:pos]+'''            # The performer holds the card gate and freshly refuses R3
            # receipt subjects before touching the historical scalar overlay.
'''+s[pos:]
p.write_text(s)
p=root/'files/packages/spine/route/apply.py';s=p.read_text()
s=s.replace('            after = _guard_and_effect(action_name, before)\n', '''            after = _guard_and_effect(action_name, before)
            if after.base != before.base and after.base.value in {
                    'resolved','closed_unverified','closed_not_campus','merged'}:
                cur.execute('SELECT spine.card_has_receipt_work(%s,%s)',(tenant_id,card_id))
                if cur.fetchone()[0]:
                    raise ValueError('Current emergency engagement remains owed.')
''')
p.write_text(s)
# Current selected Q validator successor, not the earlier historical copy.
p=root/'files/packages/spine/console/quarantine_review.py';p.parent.mkdir(parents=True,exist_ok=True)
s=Path('exchange/overflow-error-classification-2026-09-15/v2/files/packages/spine/console/quarantine_review.py').read_text()
s=s.replace("'reconciled_at', 'reconciled_by', 'reconciled_reason')", "'reconciled_at', 'reconciled_by', 'reconciled_reason', 'intake_receipt_id')")
s=s.replace('def effective_payload(stored, quarantined_at):','def effective_payload(stored, quarantined_at, *, affirmative=False):')
s=s.replace('    damper._validate(**payload)', '    damper._validate(**payload,_allow_empty=(affirmative is True and payload[\'content_text\']==\'\'))')
s=s.replace("        effective_payload(stored['payload'], hidden['created_at'])", '''        affirmative = False
        if hidden['intake_receipt_id'] is not None:
            cur.execute('SELECT affirmative_request,input_format,decision_generation,source_kind,source_id '
                        'FROM spine.intake_receipts WHERE tenant_id=%s AND receipt_id=%s',
                        (tenant_id,hidden['intake_receipt_id']))
            receipt = cur.fetchone()
            if receipt is None or receipt[3]!='quarantine' or receipt[4]!=row[0]:
                raise ValueError(REVIEW_REFUSED)
            hidden['receipt_context'] = receipt
            affirmative = receipt[0]
        effective_payload(stored['payload'], hidden['created_at'],affirmative=affirmative)''')
p.write_text(s)
for p in (root/'files').rglob('*.py'):
 compile(p.read_text(),str(p),'exec')
print('Owned Python syntax only: pass')
