*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');out=s/'living-candidate-consistency-root';prefix=Path('exchange/session-prepared-2026-09-25')
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
def mutate(*a):return subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]',*a],check=True,capture_output=True,text=True)
witness='3bde7fb1a439e55ae717744b22694e3adbbc886e';assert git('rev-parse','HEAD').strip()==witness and not git('status','--porcelain')
redfolder=s/'living-candidate-consistency-red-r1';red=json.loads((redfolder/'result.json').read_text());assert red['child_returncode']==1 and red['reaped'] and red['port_free_after'] and not red['observer_errors'] and all(e['absent'] for e in red['cleanup'])
assert 'FAILED (failures=3)' in (redfolder/'stderr.txt').read_text()
p=w/'packages/spine/notify/living_candidate.py';before=p.read_text()
text=before.replace('Audience, Person, Recipient, assert_active_card, dedupe, resolve_people,','Audience, Person, Recipient, assert_active_card, dedupe, dedupe_recipients, resolve_people,')
helpers='''def _unchanged_fields(before, after, allowed):
    # These are the primitive's declared transformations, not a second engine.
    # Unknown fields have already been refused by the closed record validator.
    for field in fields(before):
        if field.name not in allowed:
            _require(getattr(after, field.name) == getattr(before, field.name))


def _union_conserves(before, after):
    """Declaration union adds reasons; it cannot erase prior observations."""
    _unchanged_fields(before, after, {
        "recipients", "people", "possible_ref_case_mismatch",
        "entities_whose_declarations_were_all_revoked"})
    _require(before.people is None and after.people is None)
    _require(all(not r.declared for r in before.recipients))
    boundary = len(before.recipients)
    _require(after.recipients[:boundary] == before.recipients)
    _require(all(r.declared for r in after.recipients[boundary:]))
    # The declaration-side skew can add warnings; existing ones must survive.
    _require(set(before.possible_ref_case_mismatch) <= set(after.possible_ref_case_mismatch))


def _dedupe_conserves(before, after):
    """Check summaries using the existing pure aggregator, without new rules.

    This detects contradictory returns at the orchestration boundary. It does
    not independently prove the aggregator or defend against privileged code
    replacing both the computation and its validator.
    """
    _unchanged_fields(before, after, {"people", "possible_member_ref_case_mismatch"})
    _require(type(after.people) is tuple)
    _require(after.people == dedupe_recipients(before.recipients))
    # Match the existing warning's meaning without folding any actual identity.
    groups = {}
    for person in after.people:
        groups.setdefault(person.member_ref.lower(), set()).add(person.member_ref)
    expected = tuple(sorted(ref for refs in groups.values() if len(refs) > 1 for ref in refs))
    _require(after.possible_member_ref_case_mismatch == expected)


'''
needle='def _result(args, context, signed, expansion, audience):\n';assert text.count(needle)==1;text=text.replace(needle,helpers+needle)
old='''            audience = union_declared_dependencies(
                cur, tenant_id=args["tenant_id"], card_id=args["card_id"], expansion=expansion,
                audience=audience, ontology_release=signed["ontology_release_ref"])
            _audience(audience, args, expansion)
            audience = dedupe(audience)
            _audience(audience, args, expansion)
'''
new='''            membership_audience = audience
            audience = union_declared_dependencies(
                cur, tenant_id=args["tenant_id"], card_id=args["card_id"], expansion=expansion,
                audience=audience, ontology_release=signed["ontology_release_ref"])
            _audience(audience, args, expansion)
            _union_conserves(membership_audience, audience)
            reason_audience = audience
            audience = dedupe(audience)
            _audience(audience, args, expansion)
            _dedupe_conserves(reason_audience, audience)
'''
assert text.count(old)==1;text=text.replace(old,new);assert text!=before;p.write_text(text)
(w/'ARCHITECTURE_MAP.md').write_bytes(subprocess.check_output(['python3','-B',str(w/'tools/archmap.py')],cwd=w))
mutate('diff','--check')
msg=out/'cure-commit-message.txt';msg.write_text('fix: conserve candidate evidence across primitive stages\n\nRefuse shape-correct returns that lose previously read membership reasons or unchanged stage metadata. Check final summaries against the existing pure reason aggregator and conserve warnings. Keep original primitives, public acquisition contract and all test methods unchanged. This is bounded local consistency validation, not a second criteria engine or proof against privileged code replacement.\n\nLanding-Basis: unattended · ruling100, PR74 · local consistency cure, independent recheck owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
mutate('add','--','packages/spine/notify/living_candidate.py','ARCHITECTURE_MAP.md');q=mutate('commit','-F',str(msg));(out/'cure-commit.stdout').write_text(q.stdout)
head=git('rev-parse','HEAD').strip();assert not git('status','--porcelain')
result={'at':datetime.now(timezone.utc).isoformat(),'witness':witness,'head':head,'tree':git('rev-parse','HEAD^{tree}').strip(),'numstat':git('diff','--numstat',witness,head),'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'runtime':'Fresh23-method runtime released only now; actual result unknown; separate nonbuilder recheck owed'}
(out/'cure.json').write_text(json.dumps(result,indent=2)+'\n')
release=s/'living-candidate-runtime-release-r5.json';assert not release.exists();release.write_text(json.dumps({'r13_lease_closed':True,'worker':81,'name':'spine-intake-test-pg-81','port':5582,'source':head,'at':datetime.now(timezone.utc).isoformat(),'scope':'One root complete23-method candidate run after actual three-regression RED and positive closure; no competingDB. No independent review or newheadoracle inferred.'},indent=2)+'\n')
controller=s/'run-living-candidate-owned-r5.py';assert not controller.exists();controller.write_text((s/'run-living-candidate-owned-r4.py').read_text().replace('runtime-release-r4.json','runtime-release-r5.json'))
for f in [Path(__file__),release,controller,*out.iterdir(),*redfolder.iterdir()]:subprocess.run(['python3',str(s/'copy-report.py'),str(f),str(prefix/f.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:
    f.write(f'- ({t}) **Next signed-comparison design review actually dispatched to reused4645**. Complete19,003-byte proposal and immutable6f079594 source receipts supplied, source/reportonly. Current acquisition CONDITIONAL cure/recheck remains prerequisite; no duplicate runtime,source,policy or approval inferred.\n')
    f.write(f'- ({t}) **PR74 three-regression actualRED and bounded cure preserved**. Witnesshead3bde7fb1,3methods15.334s/3expectedFAIL,child1reaped,wrapper{red["elapsed_seconds"]}s;oneID/volume2positiveabsencechecks/5582free/zeroobservererrors. Root cure actual{head}/tree{result["tree"]};prior membership prefix and unchanged stage fields checked, summaries reuse existing pure aggregator, warning semantics retained. Original23testmethods untouched by cure; original failures remain. New separately named rootworker81 full23-method run released; actualgreen and independentrecheck unknown.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
    f.write(f'|door4645 · next signed-comparison design review dispatched|{t}|GPT-6 Astra high(requested/inherited)|unavailable|unavailable|T0 exactsource designonly; current cure dependency retained|20children unchanged; no resources/source edits|\n')
    f.write(f'|root · PR74 actualRED and stage-conservation cure|{t}|GPT-6 Astra xhigh|unavailable|unavailable|3methods15.334s/3FAIL preserved, ownresourcesclosed;fresh23-methodrun released|No newheadoracle/SAFE/status/external credit|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md');print(json.dumps(result,indent=2))
