*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
m=s/'doors/records-pr74-76-DOOR-4645.manifest.json';assert hashlib.sha256(m.read_bytes()).hexdigest()=='2d6cb97327857bdc3a183fb260a57ce5464adb75a29ec5ac1d05c0326b87d9cd'
metadata=json.loads(m.read_text());assert metadata['base']=='3a865a41d35865bb27baa6e055c393d6d4aa3e5c' and metadata['head']=='2958e3e0b24e9c2713d2ad4d4bf588153b8b1b2d' and len(metadata['artifacts'])==7
files=[m,Path(__file__)]
for e in metadata['artifacts']:
 p=Path(e['path']);assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256'];files.append(p)
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:f.write(f'- ({t}) **Whole bounded local records SAFE preserved**.13,936-byte accountdd95cc7a/seven-artifactmanifest2d6cb973 read/hashverified/copied. Exact3a865a41..2958e3e0 only;153paths10914insertions/threeprefixes/150wholecopies/128manifestentries independentlyverified.93identical49pathredacted8additionaldisclosedvendoraddressredactions. Immutablewhitespaceexit2 exactlyfourrawpaths, notproductwaiver; originalconditional/RED and boundedSAFE/finiteclosurelimits preserved. PR76sourceapprovalhold intact, R14invocationonly atthatcut; laterR14GREEN docket709 is outside this signature. No new source/runtime/older-futurerecords/formallanding authority.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|door4645/root · bounded local records SAFE preserved|{t}|GPT-6 Astra high/xhigh(requested/inherited)|unavailable|unavailable|Whole13,936-byte account/7artifacts;150copies128manifestentries, exactcheckpoint only|20children unchanged; no resources or duplicate semantic review|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'at':t,'docket':len(d.read_text().splitlines()),'cost':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
