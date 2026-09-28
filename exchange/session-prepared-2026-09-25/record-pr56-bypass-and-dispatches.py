*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,hashlib,subprocess,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
names=['stranger-stage2-cure-BYPASS-root.md','stranger-stage2-cure-bypass-root.py','stranger-stage2-cure-bypass-root.log','stranger-stage2-cure-bypass-root-observations.json','stranger-stage2-cure-bypass-derivation.json','stranger-stage2-cure-adjacent-root.py','stranger-stage2-cure-adjacent-root.log','stranger-stage2-cure-adjacent-root-observations.json'];files=[s/'doors'/n for n in names];fixture=[]
for dirname in ['stranger-stage2-cure-bypass-root-artifacts','stranger-stage2-cure-adjacent-root-artifacts']:
 for p in sorted((s/'doors'/dirname).rglob('*')):
  if p.is_symlink():fixture.append({'path':str(p.relative_to(s)),'kind':'symlink','target':str(p.readlink()),'copied':False})
  elif p.is_file():fixture.append({'path':str(p.relative_to(s)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'copied':False})
m=s/'doors/stranger-stage2-cure-BYPASS-root-manifest.json';assert not m.exists();m.write_text(json.dumps({'source':'b9a4a9ef339b8dca8b0e3811060ab90e276b5d8d','files':[{'path':str(p.relative_to(s)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files],'reconstructible_fixture_inventory':fixture},indent=2)+'\n');files += [m,s/'record-pr56-bypass-and-dispatches.py']
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write(f'- ({t}) **PR57 source-only maker4651 actually dispatched; PR56 sameordinary4645 actually dispatched**. Both completebriefs followedup after14:48:54PR57record. W2namespace correction/fixedheldhandshake sourceonly; W3bookkeepingcure review atb9a4, source-firstrequired. NoDB/runtime/Docker/image/dependency/namespacelease to either. Originalrefusals preserved; separate fullaccounts andindependentreview remainowed.\n')
 f.write(f'- ({t}) **PR56 independentroot boundedbypass SAFE**. Exactb9a4; unchangedoriginal19caseprobe now17determinatepredicatesmatch, twooriginalexploratoryexpectationsstaynull; newPR56scopecheck requiresanchorrefusal andexplicitunverifiedoperationaldeclaration. Sevenadditional publicmodeltypecontrols allrefused afterrehashing; allrealflagsfalse, oldtests/docs exactprefix and3changedpaths independentlychecked. Whole account/eightcompanions andfixturemanifestcopied; no runtime/fullceremony/admission. Ordinarywholecureaccountstillpending.\n')
 f.write(f'- ({t}) **AC3/G-A3 source-only investigation4650 actually dispatched**. Savedwholebrief followedup; exactR9Gitobjects while W1b9a4 cleanpreserved. Fullfloor exhaustiveorderedpairs/1000seededsequencesperchannel/12mandatoryconditions retained; independentreferencemodel andmeaningfulred/lease/cost plan requestedbefore implementation. Noimports/tests/DB/Docker/probe/branchchange/edit orledgerstatus. Nextfunctionalwork, notanoverrideof external/founderholds.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 for who,detail in [('4651','PR57 sourceonly actualdispatch'),('4645','PR56 sameordinary actualdispatch'),('root','PR56 independent19+7 publicmodelcases, boundedSAFE no runtime'),('4650','AC3/G-A3 readonlysourceinvestigation actualdispatch')]:f.write(f'|{who}|{t}|GPT-6 Astra high children/xhigh root(requested)|unavailable|unavailable|{detail}|20distinctchildren reused; no new spawn|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md');print(json.dumps({'recorded':t,'whole_copies':len(files),'docket_lines':len((c/'exchange/DOCKET-2026-09-26.md').read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
