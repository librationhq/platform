*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from html.parser import HTMLParser
from pathlib import Path
from collections import Counter
import re,json,hashlib,subprocess
w=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
p=Path(__file__).parent
base='ac26388c7d8173a6d0942dbbfb351a58ace913b3'
class Criteria(HTMLParser):
 def __init__(self):
  super().__init__();self.h=None;self.level=None;self.pending=None;self.rows=[]
 def handle_starttag(self,t,a):
  if t=='h4':self.h=[]
  if t=='p' and dict(a).get('class')=='conformance-level':self.level=[]
 def handle_data(self,s):
  if self.h is not None:self.h.append(s)
  if self.level is not None:self.level.append(s)
 def handle_endtag(self,t):
  if t=='h4' and self.h is not None:
   text=' '.join(''.join(self.h).replace('§','').split());self.h=None
   m=re.fullmatch(r'Success Criterion (\d+\.\d+\.\d+) (.+)',text)
   self.pending=m.groups() if m else None
  if t=='p' and self.level is not None:
   value=''.join(self.level);self.level=None
   m=re.fullmatch(r'\(Level (A+)\)',value)
   if self.pending and m:self.rows.append((*self.pending,m[1]));self.pending=None
parser=Criteria();raw=(p/'wcag21-20180605.html').read_bytes();parser.feed(raw.decode())
expected=[x for x in parser.rows if x[2] in ('A','AA')]
doc=w/'design/ACCESSIBILITY_MATRIX.md';s=doc.read_text()
actual=[]
for line in s.splitlines():
 m=re.match(r'^\| \[(\d+\.\d+\.\d+) ([^\]]+)\]\(([^)]+)\) \| (A+) \| ',line)
 if not m:continue
 cells=[x.strip() for x in line.split('|')[1:-1]]
 assert len(cells)==6,(m[1],len(cells))
 assert cells[-1]=='NOT VERIFIED' and all(cells)
 actual.append((m[1],m[2],m[4]))
 inv=next(r for r in json.loads((p/'authoritative-inventory.json').read_text()) if r['id']==m[1])
 assert m[3]=='https://www.w3.org/TR/2018/REC-WCAG21-20180605/#'+inv['anchor']
 assert 'id="'+inv['anchor']+'"' in raw.decode()
assert len(parser.rows)==78
assert expected==actual,(expected,actual)
assert len(actual)==len({x[0] for x in actual})==50
assert Counter(x[2] for x in actual)=={'A':30,'AA':20}
refs=[]
for target in sorted(set(re.findall(r'\]\((\.\./[^)]+)\)',s))):
 path=(doc.parent/target).resolve();relative=path.relative_to(w).as_posix()
 b=subprocess.run(['git','-C',str(w),'show',base+':'+relative],capture_output=True,check=True).stdout
 assert path.read_bytes()==b,relative
 refs.append({'path':relative,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
needles={
'web/src/a11y.test.tsx':['function declaredRoutes','moves FOCUS to the status region when the async result lands','ANNOUNCES the async result in a live region whose text CHANGES'],
'web/src/console/CaseRoom.test.tsx':['gives the second act its OWN ids — one label, one input'],
'web/src/console/ConsoleShell.test.tsx':['commits NOTHING on an early release','never throws on Enter — pointer-hold or Space-hold only'],
'packages/spine/api/app.py':['def notice_page','def _notice_html','def _email_stop_html','def email_stop_confirm','def email_stop_record','def report_read'],
'packages/spine/tests/test_readability_floor.py':['CDC ≥ 90 is a third of the floor and is NOT automatable here.'],
'.github/workflows/ai-code-gates.yml':['run: npx vitest run','needs: [gates, web-tests]'],
}
for path,words in needles.items():
 for word in words:assert word in (w/path).read_text(),(path,word)
result={'base':base,'w3c_source_url':'https://www.w3.org/TR/2018/REC-WCAG21-20180605/','w3c_source_bytes':len(raw),'w3c_source_sha256':hashlib.sha256(raw).hexdigest(),'extraction_methods':'assembly regex; independent audit HTMLParser heading/conformance-level traversal','all_criteria':len(parser.rows),'selected':len(actual),'unique_ids':len({x[0] for x in actual}),'levels':dict(Counter(x[2] for x in actual)),'aaa_rows':sum(x[2]=='AAA' for x in actual),'status_counts':{'NOT VERIFIED':len(actual)},'exact_id_title_level_order_matches':True,'criterion_anchor_checks':50,'local_source_refs':refs,'source_needles':needles,'document_bytes':len(doc.read_bytes()),'document_lines':len(s.splitlines()),'document_sha256':hashlib.sha256(doc.read_bytes()).hexdigest()}
(p/'inventory-reference-audit.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('local_source_refs','source_needles')},indent=2))
print('Local references verified against base:',len(refs))
print('Source assertion/name checks:',sum(map(len,needles.values())))
