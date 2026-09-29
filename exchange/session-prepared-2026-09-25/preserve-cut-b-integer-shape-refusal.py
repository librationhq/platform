*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess,sys
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/';r=s/'makers/governed-handoff-cut-b-4650-r3'
sys.dont_write_bytecode=True;sys.path.insert(0,str(c));from packages.spine import pii
assert not subprocess.check_output(['git','-C',str(c),'diff','--cached','--name-only']).strip()
rows=[];needle=str(2**31-1).encode();replacement=b'[INT32_MAX decimal code constant redacted by shape guard]'
for x in json.loads((r/'MANIFEST-FINAL.json').read_text())['files']:
 src=Path(x['path']);dest=c/prefix/str(src.relative_to(s));b=dest.read_bytes();findings=pii.non_fictional_pii(b.decode())
 if findings:
  assert findings==['phone'];hits=[z for z in pii.PHONE.findall(b) if not pii.ALLOWED_PHONE.search(z)];assert hits and all(z==needle for z in hits),(src.name,len(hits))
  assert src.read_bytes().count(needle)==len(hits)
  head=('*Additional evidence-copy disclosure: '+str(len(hits))+' decimal INT32_MAX code constant(s) are redacted by the unchanged fictional-register shape guard. The marker names the integer bound exactly; original source remains frozen in scratch at raw SHA256 '+x['sha256']+'. No code behavior is changed here. This disclosure qualifies any following copy notice that says nothing else differs.*\n\n').encode()
  dest.write_bytes(head+b.replace(needle,replacement));assert not pii.non_fictional_pii(dest.read_text());rows.append({'path':str(dest.relative_to(c)),'raw_source_sha256':x['sha256'],'count':len(hits),'replacement':replacement.decode()})
assert len(rows)==4,rows
receipt=s/'cut-b-integer-shape-refusal.json';receipt.write_text(json.dumps({'at':datetime.now(timezone.utc).isoformat(),'observed_failure':'Root evidence-precommit non_fictional_pii assertion refused phone shape in assembled0127. This is a decimal numeric maximum in code, not observed person-data. No official suite was run. Root read incumbent PHONE and source scanner: ordinary scan also reaches this shape.','action':'Original frozen artifacts unchanged; exact bound named and explicitly redacted in evidence copies only. Same-value source expression is owed in later product cure; no scanner/exemption change.','rows':rows},indent=2)+'\n')
for p in [receipt,Path(__file__)]:subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+p.name,str(c)],check=True,capture_output=True)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+datetime.now(timezone.utc).isoformat()+' — **Evidence checkpoint paused on numeric source-shape refusal; original preserved.** Root precommit PII check refused the decimal INT32_MAX numeric bound in0127 as phone-shaped. It is a code constant, not observed person-data; unchanged source scanner also reaches it. Four saved raw-source/patch copies now carry an explicit first-line disclosure and exact-bound symbolic redaction; all original scratch artifacts/hashes unchanged. No checker weakened, no product cure applied or runtime credit. Whole SQL reviewer informed; a same-value non-phone-shaped source expression is owed before product integration.\n')
print(json.dumps({'redacted_evidence_files':len(rows),'raw_source_unchanged':True},indent=2))
