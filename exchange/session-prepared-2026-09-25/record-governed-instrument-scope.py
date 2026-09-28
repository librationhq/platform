*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
files={Path(__file__)}
for rel in ['doors/governed-handoff-INSTRUMENT-SCOPE-DOOR-4645.manifest.json','doors/governed-handoff-CUT-A-SOURCE-4651.manifest.json']:
 p=s/rel;files.add(p);m=json.loads(p.read_text())
 for r in m.get('entries',[])+m.get('artifacts',[])+([m['report']] if 'report'in m else []):files.add(Path(r['path']))
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:f.write(f'''

## PR-83 — {t} — exact governed-handoff instrument scope correction

- **Question:** How can the agreed global settings and exact constraint extensions obey the incumbent migration instruments when the original15-path ceiling omitted their live re-witness?
- **Assumed decision:** Extend PR81/82 ceiling to16paths by adding only db/apply_harness.py. Adopt the exact source-bound scope report15964bytes/421fcfdf: add only spine.emergency_handoff_settings to test_migrations.GLOBAL_TABLES and harnessGLOBALS; add0127 exact ordered DROP CONSTRAINT occurrences for events.card_scope and pages.pages_subject_kind_check; add exact KNOWN_WIDENINGS tuple for pages.subject_kind, predecessor0121, addedword emergency_handoff. Add paired lawful positives and isolated named negatives for actual changedconstraints, including tenant-scope-only/card-free artifact distinctions and all incumbentpagekinds; narrow truthful0121 diagnostic wording. Keep all old executableguard/helper/parser/negative bodies, oldmigrations and grantsoverall exact. Measuredcensus updates stayseparate; no candidate totals invented.
- **Reasoning and evidence:** T2 fictional schema/proof engineering with T0 instrumentation, no actual real-usecliff. Whole15964-byte independent scopeaccount read;4artifact identities matched. GLOBAL_TABLES is imported by test_rls_probe, so no17thpath demonstrated. Simple-INextractor deliberately excludes compoundcard_scope; no parseredit/fakewideningtuple. Existing namederror membership alone cannot prove newprobe execution; actualnewoppositecases must be reviewed. Original15path feasibility explicitly was not a guarantee and remainspreserved. User's explicitsealedlist doesnot name db/apply_harness; root authorizes ordinaryinstrumentcandidate under100/64/89, not sealed/policy change.
- **Reversal cost:** New narrowinstrumentcandidate alongsidethe samefeature; onlyoneglobalclassification exception, exactallowances and newbehaviorprobes. All seven tenantrelations remainENABLE/FORCE and exacttenantpolicies. No broadernamespace exemption, skip, loosecount, phantomnamedprobe, owner-success-as-app-proof or privilegedgrant. Root integrates scratchdrafts afterreading; finalordinary plusdistinctbypass signatures, exact register/revert/digest and eventualadmission remainowed. This record doesnot perform heldmetadata/status/registeractions.
- **Undo path:** Preserve original15pathcontract/report and returnfuturepath surprises forscope. Newprobes must fail for their namedlaw and admit validrows, avoidingunrelatedFK/uniqueness/actorerrors or emptyINSERTSELECT. Existing card_scope arms survive; newartifact-specificguards' actualnames eachgettheir ownpairedprobe. Revertbyordinaryreviewedadditivecommit, no historyrewrite or instrumentweakening. Scope release sourceonly; runtime stillseparatelypinned and owned. Specific PR63/76/token/heldmetadata/founder/sealed/vault/provider/external/real-use holds persist.
''')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write(f'- ({t}) **Scope returned and narrowly extended16paths (PR83).** Makerfoundglobalclassification/constraintre-witness needs; independent4645 whole15964bytes/421fcfdf and4identities verified. Exact twoGLOBALnames,0127 orderedconstraintallowances, pageKNOWN_WIDENINGS andpairednamedliveprobes authorizedaslocalinstrumentcandidate; oldguards/negatives/resourceshelpers unchanged. No17thpathdemonstrated. Whole9274-byte CutAindependentSAFE/0cebe6ab and11identities verified; actual405 remainsdistinctfrompredicted404 andpost201assertionsunrun. Rootfake10witnesses committedc7e90315 beforefakecode, CutA103lineprefixretained+7linefactualcomment ASTunchanged. No runtimecurrentlyactive.\n')
print(json.dumps({'at':t,'PR83':'16path instrument candidate source scope; no runtime/admission','reports_preserved':len(files)}))
