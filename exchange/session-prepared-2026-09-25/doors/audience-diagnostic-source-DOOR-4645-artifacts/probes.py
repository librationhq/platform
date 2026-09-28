*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Independent literal PR64 primitive fixtures; no maker fixture/helper import."""
import copy
import importlib.util
import json
import pathlib
import hashlib

ROOT = pathlib.Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
spec = importlib.util.spec_from_file_location('reviewed_audience_delta', ROOT / 'packages/spine/notify/audience_delta.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
K = lambda value: {'kind': 'known', 'value': value}
U = lambda: {'kind': 'unknown', 'reason': 'unprovided'}

def literal():
    ctx = dict(tenant_id='example.edu', card_id='fictional-card', notice_id='fictional-notice', audience_idx=0, lineage='ordinary')
    epoch = dict(approval_id='approval-one', epoch_id='epoch-one')
    views = {}
    for role in ('approval', 'prior', 'candidate'):
        views[role] = dict(view_id=role+'-view', generation=role+'-gen', context=copy.deepcopy(ctx), observed_at='2026-01-02T00:00:00.000000Z', approval_epoch=K(copy.deepcopy(epoch)), window=K(dict(window_id='incident-one',generation='window-one',start='2026-01-01T00:00:00.000000Z',end='2026-01-04T00:00:00.000000Z')))
        for f in ('graph_ref','ontology_ref','criteria_ref','content_ref','source_generation'):
            views[role][f] = K(f+'-one')
    sets = {}
    links = []
    for role in ('B','P','C','H','E','W'):
        vr = dict(B='approval',P='prior',C='candidate').get(role)
        sets[role] = dict(context=copy.deepcopy(ctx), completeness='complete', generation=vr+'-gen' if vr else role+'-gen', members=['f001'] if role in ('B','P','C','H') else [])
        if vr:
            links.append(dict(role=role,view_id=vr+'-view',generation=vr+'-gen',context=copy.deepcopy(ctx),member_ref='f001',kind='membership',reason_ref='reason-one',source_ref='sis-one',origin_generation='origin-one'))
    params = {}
    for g, p, limit, ref in [('b2',1,25,'D048-row6'),('b5',2,20,'D048-row7')]:
        params[g] = K(dict(comparator_version={'b2':'b2-directional-strict-v1','b5':'b5-cumulative-inclusive-v1'}[g],ratio=dict(numerator=p,denominator=20),absolute_limit=limit,parameter_generation='parameter-one',basis=dict(kind='ratified',basis_ref=ref)))
    return dict(spec_version='audience-diagnostic-v1',context=ctx,approval_epoch=K(epoch),views=views,sets=sets,reason_links=links,reason_coverage=dict(B='declared-complete',P='declared-complete',C='declared-complete'),history=K(dict(mode='complete-distinct-identities-unchanged-epoch-v1',completeness='complete',approval_epoch=K(copy.deepcopy(epoch)),h_generation=K('H-gen'),prior_generation=K('prior-gen'),history_basis_ref=K('history-one'))),quality=dict(freshness=U(),provenance=U(),sync=U()),calendar=U(),**params)

def plain(x):
    if isinstance(x, module.Diagnostic): return {k:plain(x[k]) for k in x}
    if isinstance(x, module._OpaqueSequence): return [plain(v) for v in x]
    return x

cases = []
def case(name, edit, expect, check):
    req=literal(); edit(req)
    try:
        out=module.evaluate(req)
        actual={'outcome':'accepted','history_binding':plain(out['history_binding']),'b5':plain(out['b5_diagnostic']),'delta':plain(out['delta']),'comparisons':plain(out['version_comparisons'])}
    except module.DiagnosticError as e:
        actual={'outcome':'refused','code':e.code,'field':e.field}
    cases.append(dict(name=name,expected=expect,matched=check(actual),actual=actual,request=req))

case('lawful-literal',lambda q:None,'known history and B5 growth 0',lambda x:x['outcome']=='accepted' and x['history_binding']['status']=='known' and x['b5']['value']['growth']==0)
case('partial-H-complete-history',lambda q:q['sets']['H'].update(completeness='partial'),'must not claim Known complete supported history with partial H',lambda x:x['outcome']=='refused' or x['history_binding']['status']!='known')
case('partial-empty-H-complete-history',lambda q:q['sets']['H'].update(completeness='partial',members=[]),'must not claim Known complete supported history with partial empty H',lambda x:x['outcome']=='refused' or x['history_binding']['status']!='known')
case('unknown-H-complete-history',lambda q:q['sets'].__setitem__('H',dict(completeness='unknown',context=copy.deepcopy(q['context']),reason='unprovided')),'history and B5 not evaluated',lambda x:x['outcome']=='accepted' and x['history_binding']['status']=='not_evaluated' and x['b5']['status']=='not_evaluated')
case('partial-history-complete-H',lambda q:q['history']['value'].update(completeness='partial'),'history and B5 not evaluated',lambda x:x['outcome']=='accepted' and x['history_binding']['status']=='not_evaluated' and x['b5']['status']=='not_evaluated')
case('unsupported-history-mode',lambda q:q['history']['value'].update(mode='future-mode'),'history and B5 not evaluated',lambda x:x['outcome']=='accepted' and x['history_binding']['status']=='not_evaluated' and x['b5']['status']=='not_evaluated')
case('H-generation-contradiction-with-unknown-b5',lambda q:(q.__setitem__('b5',U()),q['history']['value'].__setitem__('h_generation',K('different'))),'structural refusal',lambda x:x.get('code')=='history-generation-mismatch')
case('subset-contradiction-with-unknown-history',lambda q:(q.__setitem__('history',U()),q['sets']['H'].update(members=[])),'structural refusal',lambda x:x.get('code')=='B-not-subset-H')
case('epoch-contradiction-with-unknown-root',lambda q:(q.__setitem__('approval_epoch',U()),q['views']['candidate']['approval_epoch']['value'].update(epoch_id='different')),'structural refusal',lambda x:x.get('code')=='conflicting-epoch')
case('candidate-set-generation-contradiction',lambda q:q['sets']['C'].update(generation='different'),'structural refusal',lambda x:x.get('code')=='stale-set-attachment')
case('partial-C-complete-reason-coverage',lambda q:q['sets']['C'].update(completeness='partial'),'structural refusal',lambda x:x.get('code')=='contradictory-reason-coverage')
case('known-criteria-mismatch-with-unknown-quality',lambda q:q['views']['candidate'].__setitem__('criteria_ref',K('different')),'known false comparison',lambda x:x['outcome']=='accepted' and x['comparisons']['criteria_same']==dict(status='known',value=False))
case('bool-audience-index',lambda q:q['context'].update(audience_idx=False),'structural refusal',lambda x:x.get('code')=='invalid-integer')
case('float-ratio-denominator',lambda q:q['b5']['value']['ratio'].update(denominator=20.0),'structural refusal',lambda x:x.get('code')=='invalid-integer')
case('extra-count-field',lambda q:q['sets']['H'].update(count=1),'structural refusal',lambda x:x.get('code')=='missing-or-extra-field')
case('unknown-H-generation',lambda q:q['history']['value'].__setitem__('h_generation',U()),'history and B5 not evaluated',lambda x:x['outcome']=='accepted' and x['history_binding']['status']=='not_evaluated' and x['b5']['status']=='not_evaluated')
case('unknown-root-epoch',lambda q:q.__setitem__('approval_epoch',U()),'history and B5 not evaluated',lambda x:x['outcome']=='accepted' and x['history_binding']['status']=='not_evaluated' and x['b5']['status']=='not_evaluated')
case('unknown-b5-retains-known-history',lambda q:q.__setitem__('b5',U()),'history known independently, B5 not evaluated',lambda x:x['outcome']=='accepted' and x['history_binding']['status']=='known' and x['b5']['status']=='not_evaluated')
print(json.dumps(dict(source_sha256=hashlib.sha256((ROOT/'packages/spine/notify/audience_delta.py').read_bytes()).hexdigest(),cases=cases,total=len(cases),matched=sum(c['matched'] for c in cases)),indent=2))
