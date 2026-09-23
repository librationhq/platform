"""Materialize only this candidate's finite copied sources from the frozen base."""
from pathlib import Path
import ast,json,hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
BASE=ROOT/'exchange/r6-freeze-review-binding-2026-09-14/composition-v2'
manifest=json.loads((BASE/'source-manifest.json').read_text())
assert hashlib.sha256((BASE/'candidate.patch').read_bytes()).hexdigest()=='311ff185c750d2a26f6f90155d6f3f15b843398242b12547c59beaae44b342fe'
def source(name):
    item=manifest['files'].get(name)
    p=ROOT/item['candidate_path'] if item else ROOT/name
    if item:assert hashlib.sha256(p.read_bytes()).hexdigest()==item['candidate_sha256']
    return p.read_text()
def write(name,s):
    p=HERE/'files'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
# Existing internal callers retain their default result shape.
s=source('packages/spine/protect.py')
s=s.replace('reason: str) -> dict:', 'reason: str, with_record: bool = False) -> dict:')
s=s.replace('"(%s, %s, \'protect.obligation_discharged\', %s)",', '"(%s, %s, \'protect.obligation_discharged\', %s) "\n                "RETURNING staging_id,tenant_id,card_id,literal,payload,created_at",')
pos=s.index('    return {"card_id": str(card_id)')
s=s[:pos]+'            record = cur.fetchone()\n'+s[pos:]
s=s.replace('    return {"card_id": str(card_id)', '    out = {"card_id": str(card_id)')
s+='\n    if with_record:\n        out["_record"] = record\n    return out\n'
write('packages/spine/protect.py',s)
s=source('packages/spine/notify/lifecycle.py')
# Exact AST boundary avoids changing other public ending signatures.
tree=ast.parse(s);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='_end_notice')

s=s.replace('actor_type: str = "human") -> dict:', 'actor_type: str = "human", with_record: bool = False) -> dict:')
s=s.replace('"literal, payload) VALUES (%s, %s, %s, %s)",\n                (tenant_id, card_id, literal, json.dumps(payload)))', '"literal, payload) VALUES (%s, %s, %s, %s) "\n                "RETURNING staging_id,tenant_id,card_id,literal,payload,created_at",\n                (tenant_id, card_id, literal, json.dumps(payload)))\n            record = cur.fetchone()')
s=s.replace('    return out\n', '    if with_record:\n        out["_record"] = record\n    return out\n',1)
s=s.replace('def resolve_notice(conn, *, tenant_id: str, notice_id: str, actor_ref: str,\n                   reason: str) -> dict:', 'def resolve_notice(conn, *, tenant_id: str, notice_id: str, actor_ref: str,\n                   reason: str, with_record: bool = False) -> dict:')
s=s.replace('actor_ref=actor_ref, reason=reason, act="resolve")','actor_ref=actor_ref, reason=reason, act="resolve",\n                       with_record=with_record)')
write('packages/spine/notify/lifecycle.py',s)
s=source('packages/spine/escalation.py')
s=s.replace('\ndef resolve_stale_task(', (HERE/'stale-lock-source.txt').read_text()+'\ndef resolve_stale_task(',1)
a=s.index('def resolve_stale_task');b=s.index('            cur.execute(',a)
s=s[:b]+"            lock_stale_resolution(cur, tenant_id=tenant_id, task_id=task_id)\n"+s[b:]
s=s.replace('actor_ref: str, reason: str) -> None:', 'actor_ref: str, reason: str, with_record: bool = False):')
s=s.replace('"RETURNING card_id",\n                (actor_ref, reason, tenant_id, task_id))','"RETURNING task_id,card_id,resolved_by,resolution_note,resolved_at",\n                (actor_ref, reason, tenant_id, task_id))')
s=s.replace('            card_id = row[0]\n            if card_id is not None:', '            card_id = row[1]\n            if card_id is not None:')
pos=s.index('\n\ndef read_stale_tasks')
s=s[:pos]+'\n    if with_record:\n        return row\n'+s[pos:]
write('packages/spine/escalation.py',s)
s=source('packages/spine/api/console_api.py')
helper='''

def _holds_review_or_act(target_id, body, operator, session_cookie, act, *,
                         confirm, audience_idx=None):
    """Reviewed preconditions and the existing performer share one transaction."""
    tenant_id = os.environ["SPINE_TENANT_ID"]
    if act != "stale_resolve" and not has_visible_character(body.reason):
        detail = ("a discharge carries its reason — 'why these people are no "
                  "longer owed a notice' is the whole of what this seal records"
                  if act == "audience_discharge" else
                  "a resolution carries its reason — an ending nobody can "
                  "explain is an ending nobody can appeal")
        raise HTTPException(status_code=422, detail=detail)
    with _conn() as conn:
        try:
            with locked_holds_review(conn, tenant_id=tenant_id,
                target_id=str(target_id), audience_idx=audience_idx, act=act,
                reason=body.reason, actor=_whoami(operator).model_dump(),
                reauthorize=lambda: (
                    _whoami(require_operator(session_cookie)).model_dump(),
                    _session_secret())) as review:
                if not confirm:
                    return review
                verify_holds_review(review, body.review_commitment)
                actor = review["actor"]["handle"]
                if act == "audience_discharge":
                    result = discharge_audience(conn, tenant_id=tenant_id,
                        card_id=str(target_id), audience_idx=audience_idx,
                        actor_ref=actor, reason=body.reason, with_record=True)
                elif act == "notice_resolve":
                    result = resolve_notice(conn, tenant_id=tenant_id,
                        notice_id=str(target_id), actor_ref=actor,
                        reason=body.reason, with_record=True)
                else:
                    result = resolve_stale_task(conn, tenant_id=tenant_id,
                        task_id=str(target_id), actor_ref=actor,
                        reason=body.reason, with_record=True)
                with conn.cursor() as cur:
                    return verified_holds_result(cur, tenant_id=tenant_id,
                                                 review=review, result=result)
        except LookupError:
            raise HTTPException(status_code=404,
                detail=_FLAT_MISS_NOTICE if act == "notice_resolve" else _FLAT_MISS) from None
        except (ValueError, psycopg.errors.IntegrityError) as exc:
            raise HTTPException(status_code=409, detail=_a_refusal(exc)) from None
'''
s=s.replace('class StaleResolveIn(BaseModel):',helper+'\n\nclass StaleResolveIn(BaseModel):',1)
# Preserve the original reason bounds and validators on the prepare classes.
for old,prep in [('StaleResolveIn','StaleResolveReviewIn'),('DischargeIn','DischargeReviewIn'),('ResolveNoticeIn','ResolveNoticeReviewIn')]:
    tree=ast.parse(s);node=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name==old)
    lines=s.splitlines(keepends=True);original=''.join(lines[node.lineno-1:node.end_lineno])
    body=original.replace('class '+old+'(BaseModel):','class '+prep+'(BaseModel):')
    # Replace obsolete copied model comments with the current exact role.
    parsed=ast.parse(body);doc=parsed.body[0].body[0]
    if isinstance(doc,ast.Expr) and isinstance(doc.value,ast.Constant) and isinstance(doc.value.value,str):
        bl=body.splitlines(keepends=True);bl[doc.lineno-1:doc.end_lineno]=['    """The unchanged reason contract for non-committing review."""\n'];body=''.join(bl)
    body+='\n\nclass '+old+'('+prep+'):\n    review_commitment: str = Field(pattern=r"^[0-9a-f]{64}$")\n'
    lines[node.lineno-1:node.end_lineno]=[body];s=''.join(lines)
for name,act,prep,final,route,args,call in [
 ('console_resolve_stale','stale_resolve','StaleResolveReviewIn','StaleResolveIn','/stale/{task_id}/resolve','task_id: uuid.UUID','task_id'),
 ('console_discharge_audience','audience_discharge','DischargeReviewIn','DischargeIn','/cards/{card_id}/audiences/{audience_idx}/discharge','card_id: uuid.UUID, audience_idx: int','card_id'),
 ('console_resolve_notice','notice_resolve','ResolveNoticeReviewIn','ResolveNoticeIn','/notices/{notice_id}/resolve','notice_id: uuid.UUID','notice_id')]:
    extra=', audience_idx=audience_idx' if act=='audience_discharge' else ''
    def route_text(suffix,fn,model,confirm):
        return f'''@router.post("{route}{suffix}")
def {fn}(
    {args}, body: {model},
    operator: WitnessedOperator = Depends(require_operator),
    session_cookie: str | None = Cookie(default=None, alias=SESSION_COOKIE),
) -> dict:
    return _holds_review_or_act({call}, body, operator, session_cookie,
                                "{act}", confirm={confirm}{extra})
'''
    tree=ast.parse(s);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
    lines=s.splitlines(keepends=True);start=min(n.lineno for n in node.decorator_list)-1
    lines[start:node.end_lineno]=[route_text('-review',name+'_review',prep,False)+'\n\n'+route_text('',name,final,True)]
    s=''.join(lines)
anchor='from packages.spine.notify.notice_action_review import ('
pos=s.index(anchor)
s=s[:pos]+'from packages.spine.console.holds_review import (\n    locked_holds_review, verify_holds_review, verified_holds_result)\n'+s[pos:]
write('packages/spine/api/console_api.py',s)
for name in ['packages/spine/protect.py','packages/spine/notify/lifecycle.py','packages/spine/escalation.py','packages/spine/api/console_api.py']:
    ast.parse((HERE/'files'/name).read_text())
# Maintain existing behavior witnesses through the required preparation step.
s=source('packages/spine/tests/test_console_holds.py').replace('self.client.post(', 'self._post(')
pos=s.index('    # ── fixtures')
s=s[:pos]+'''    def _post(self, path, *, json):
        """Existing act cases now traverse review; invalid input stays invalid."""
        reviewed_act = (path.endswith('/discharge') or
                        path.endswith('/resolve') and
                        (path.startswith('/api/console/notices/') or
                         path.startswith('/api/console/stale/')))
        if reviewed_act:
            review = self.client.post(path + '-review', json=json)
            if review.status_code != 200:
                return review
            json = dict(json, review_commitment=review.json()['commitment'])
        return self.client.post(path, json=json)

'''+s[pos:]
s=s.replace('self.assertIn("discharged", second.json()["detail"])','self.assertIn("Review it again", second.json()["detail"])')
s=s.replace('self.assertIn("notice_active", r.json()["detail"])','self.assertIn("Review it again", r.json()["detail"])')
a=s.index('                self.assertIn(state, detail)');b=s.index('                self.assertEqual(',a)
s=s[:a]+'''                self.assertIn("Review it again", detail,
                              "an ineligible review must refuse without a write")
'''+s[b:]
s=s.replace('test_a_DISCHARGE_over_a_LIVE_NOTICE_REFUSES_and_NAMES_THE_HONEST_ACT','test_a_DISCHARGE_over_a_LIVE_NOTICE_REFUSES_the_review')
write('packages/spine/tests/test_console_holds.py',s)
s=source('packages/spine/tests/test_reason_visible.py')
s=s.replace('"notice_resolve": (f"/api/console/notices/{u}/resolve",\n                               {"reason": reason}),','"notice_resolve": (f"/api/console/notices/{u}/resolve",\n                               {"reason": reason,"review_commitment":"0"*64}),\n            "notice_resolve_review": (f"/api/console/notices/{u}/resolve-review", {"reason":reason}),')
s=s.replace('"discharge": (f"/api/console/cards/{u}/audiences/0/discharge",\n                          {"reason": reason}),','"discharge": (f"/api/console/cards/{u}/audiences/0/discharge",\n                          {"reason": reason,"review_commitment":"0"*64}),\n            "discharge_review": (f"/api/console/cards/{u}/audiences/0/discharge-review", {"reason":reason}),')
write('packages/spine/tests/test_reason_visible.py',s)
