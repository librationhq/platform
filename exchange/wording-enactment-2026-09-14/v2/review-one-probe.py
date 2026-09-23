"""Independent finite-overlay review; synthetic identities are never authority."""
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import types
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
os.environ['PATH'] = str(NODE.parent) + os.pathsep + os.environ['PATH']
SCANNER = HERE / 'console_strings.cjs'
EXPECTED = {
    HERE / 'candidate.patch': '8f3a3a1b22ef6a47945914a71d35bd5b7221aa80336b35c844a1e034efa56082',
    HERE.parent / 'product-cure.patch': '961f10d863a8a30dff329e862f7a5f8d8527a43fb57a766f653e927af9b9da5a',
}
for path, digest in EXPECTED.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest

result = {'runtime': subprocess.check_output([str(NODE), '--version'], text=True).strip(),
          'patches': {p.name: d for p,d in EXPECTED.items()}}
with tempfile.TemporaryDirectory(prefix='libration-d10-review-one-') as temp:
    overlay = Path(temp)
    targets = set()
    for path in EXPECTED:
        targets.update(re.findall(r'^\+\+\+ b/(.+)$', path.read_text(), re.M))
    targets.update('web/src/console/'+n for n in ('CaseRoom.tsx','ConsoleShell.tsx','Escalations.tsx','Quarantine.tsx'))
    for relative in sorted(targets):
        old = REPO / relative
        new = overlay / relative
        new.parent.mkdir(parents=True, exist_ok=True)
        if old.exists(): new.write_bytes(old.read_bytes())
    for path in EXPECTED:
        applied = subprocess.run(['git','apply',str(path)], cwd=overlay, capture_output=True,text=True)
        assert applied.returncode == 0, applied.stderr
    module = types.ModuleType('independent_d10_review_one')
    module.__file__ = str(REPO/'packages/spine/tests/test_console_panel_sentences.py')
    exec(compile((overlay/'packages/spine/tests/test_console_panel_sentences.py').read_text(),
                 module.__file__, 'exec'), module.__dict__)
    module._SCANNER = SCANNER
    module._CATALOG = overlay/'design/console/COPY_CATALOG.json'
    sources = {n:(overlay/'web/src/console'/n).read_text() for n in module.ruled_surfaces()}
    module.source = lambda name: sources[name]
    result['source_hashes'] = {n:hashlib.sha256(s.encode()).hexdigest() for n,s in sources.items()}
    result['entry_bindings'] = []
    for entry in module.catalog():
        actual = module.validate_instances(entry)
        result['entry_bindings'].append({'key':entry['key'],'digest':module.entry_digest(entry),'instances':len(actual)})
    real_read_text = Path.read_text
    def finite_authority_read(path, *args, **kwargs):
        if path in (REPO/'A43_PANEL_SENTENCES.md', REPO/'A44_PANEL_SENTENCES_2.md'):
            return real_read_text(overlay/path.name,*args,**kwargs)
        return real_read_text(path,*args,**kwargs)
    log = io.StringIO()
    with patch.object(Path,'read_text',finite_authority_read):
        ran = unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(module))
    (HERE/'review-one-guard-output.txt').write_text(log.getvalue())
    result['guard'] = {'methods':ran.testsRun,'errors':len(ran.errors),'failing_subcases':len(ran.failures),
                       'failures':[str(case) for case,_ in ran.failures],
                       'all_failures_are_missing_reviews':all('requires two independent semantic approvals' in trace for _,trace in ran.failures)}
    assert ran.testsRun == 25 and not ran.errors and len(ran.failures)==11
    assert result['guard']['all_failures_are_missing_reviews']

    fixture = "function makeLabel(value:string){return class{render(){return value}}}; class Message extends makeLabel('Unreviewed words.') {}; globalThis.observed = new Message().render();"
    fixtures = {
        'runtime_class_heritage': fixture,
        'as_heritage': "class Message extends ('Unreviewed words.' as unknown as typeof Component) {}",
        'satisfies_control': "const text = {value:'Unreviewed words.'} satisfies Record<string,string>; function V(){return <p>{text.value}</p>}",
        'as_const_control': "const text = ('Unreviewed words.' as const);function V(){return <p>{text}</p>}",
        'destructured_default_control': "const {value='Unreviewed words.'}={};function V(){return <p>{value}</p>}",
        'computed_property_control': "const obj={['Unreviewed words.']:true};function V(){return <p>{Object.keys(obj)}</p>}",
        'jsx_spread_control': "const props={'aria-description':'Unreviewed words.'};function V(){return <p {...props}/>}",
        'nested_template_control': "const a=`First ${`Unreviewed words.`}`;function V(){return <p>{a}</p>}",
        'decorator_control': "@annotate('Unreviewed words.') class V {}",
        'unicode_escape_control': r"const text='\u0055nreviewed words.';function V(){return <p>{text}</p>}",
    }
    result['syntax'] = {name: {'source':value,'words':module.human_strings(value)} for name,value in fixtures.items()}
    js = "const fs=require('node:fs'),vm=require('node:vm'); const ts=require(require.resolve('typescript',{paths:[process.cwd()+'/web']})); const source=fs.readFileSync(0,'utf8');const compiled=ts.transpileModule(source,{compilerOptions:{target:ts.ScriptTarget.ES2022}}).outputText;const sandbox={};vm.runInNewContext(compiled,sandbox);process.stdout.write(JSON.stringify({typescript:ts.version,compiled,observed:sandbox.observed}));"
    executed = subprocess.run([str(NODE),'-e',js],cwd=REPO,input=fixture,capture_output=True,text=True,check=True)
    result['runtime_heritage_execution'] = json.loads(executed.stdout)
    assert result['runtime_heritage_execution']['observed']=='Unreviewed words.'
    assert result['syntax']['runtime_class_heritage']['words']==[]
    for name,data in result['syntax'].items():
        if name.endswith('_control'): assert 'Unreviewed words.' in data['words'], name

    old_shell = sources['ConsoleShell.tsx']
    changed = old_shell + '\n' + fixture + '\n'
    result['heritage_extension_census_unchanged'] = module.human_strings(old_shell)==module.human_strings(changed)
    sources['ConsoleShell.tsx'] = changed
    machine = copy.deepcopy(next(e for e in module.catalog() if e['key']=='machine:consoleshell'))
    try: module.validate_instances(machine)
    except AssertionError as exc: result['old_source_binding_refusal']=str(exc)
    else: raise AssertionError('old source binding unexpectedly accepted')
    machine['source_sha256'] = module.source_digest('ConsoleShell.tsx')
    # Appending the missed class preserves every old source instance.
    module.validate_instances(machine)
    try: module.validate_entry(machine)
    except AssertionError as exc: result['changed_binding_still_needs_new_reviews']=str(exc)
    else: raise AssertionError('invented authority unexpectedly accepted')
    sources['ConsoleShell.tsx'] = old_shell

    # Fresh identity attacks, independent of the maker's fixture. These
    # explicitly synthetic files exist only in this disposable overlay.
    evidence = overlay/'evidence/doors'
    evidence.mkdir(parents=True)
    entry = {'key':'reviewone:fixture','maker':'Synthetic Writer','source_sha256':'0'*64,'reviews':[]}
    purpose = 'classification-and-truthfulness'
    def make_review(name, who, header=None):
        content = ('SYNTHETIC TEST INPUT; NOT REVIEW AUTHORITY\nD10-REVIEWER '+(header or who)+'\n'
                   +f'D10-COPY-REVIEW {entry["key"]} {module.entry_digest(entry)} APPROVE {purpose}\n')
        (evidence/name).write_text(content)
        return {'path':'evidence/doors/'+name,'reviewer':who,'sha256':hashlib.sha256(content.encode()).hexdigest()}
    def attempt(name, reviews):
        entry['reviews']=reviews
        try: module.validate_reviews(entry,purpose)
        except (AssertionError,OSError) as exc: result.setdefault('identity_attacks',{})[name]={'refused':True,'reason':str(exc)}
        else: result.setdefault('identity_attacks',{})[name]={'refused':False}
    with patch.dict(module.__dict__,{'REPO':overlay}):
        one=make_review('one.md','Synthetic Checker One');two=make_review('two.md','Synthetic Checker Two')
        attempt('distinct_control',[one,two])
        assert not result['identity_attacks']['distinct_control']['refused']
        alias=dict(two,path='evidence/doors//two.md');attempt('double_separator',[one,alias])
        alias=dict(two,path='evidence/doors/sub/../two.md');attempt('parent_segment',[one,alias])
        (evidence/'symbolic.md').symlink_to(evidence/'two.md')
        attempt('symbolic_file',[one,dict(two,path='evidence/doors/symbolic.md')])
        os.link(evidence/'one.md',evidence/'hard.md')
        attempt('hard_link_and_claimed_other_identity',[one,dict(two,path='evidence/doors/hard.md',sha256=one['sha256'])])
        normalized=make_review('normalized.md','Ｓynthetic Checker One')
        attempt('nfkc_same_identity',[one,normalized])
        maker=make_review('maker.md','synthetic writer')
        attempt('casefold_maker',[maker,two])
        stale=dict(two,sha256='1'*64);attempt('changed_evidence_digest',[one,stale])
        for name,outcome in result['identity_attacks'].items():
            if name!='distinct_control': assert outcome['refused'],name

(HERE/'review-one-results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'guard':result['guard'],'runtime_heritage_words':result['syntax']['runtime_class_heritage']['words'],
 'runtime_observed':result['runtime_heritage_execution']['observed'],
 'whole_source_protection':result['old_source_binding_refusal'],
 'identity_cases':result['identity_attacks']},indent=2))
