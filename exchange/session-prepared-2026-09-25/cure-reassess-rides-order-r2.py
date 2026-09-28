*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,hashlib
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');out=s/'reassess-rides-authoring';p=w/'packages/spine/notify/reassess.py'
commit=json.loads((out/'test-commit.json').read_text());assert subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()==commit['head'];assert p.read_bytes()==(out/'before-source.py').read_bytes()
a=p.read_text();start=a.index('            if classification in ("invalidated", "retouch"):\n');end=a.index('                # THE CAS',start);old=a[start:end];lines=old.splitlines(True)
assert len(lines)==13 and lines[-1].strip()=='raise ValueError(f"notice {notice_id!r} changed under this reassessment")'
common='            # PR-67: every recorded result must still name its standing ceremony.\n'+''.join(line[4:] for line in lines[1:])+lines[0]
a=a[:start]+common+a[end:]
note='''**PR-67 — recording-order correction to the PR-66 limit above.**
Every branch now holds the existing parent-first notice lock and revalidates
its exact original approval through recording. Replacement/withdrawal before
that lock refuses a stale rides claim; a later ending waits for the earlier
record. Assessment stays outside this short lock. This does not add parent
base/protect predicates, deduplicate repeated rides, alter the send fence or
claim arbitrary isolation/lock-order guarantees. Caller-owned transactions
still control the durability of nested assessment and recording work.

'''
a=a.replace('**NOT BUILT (named, G-21-gated):**',note+'**NOT BUILT (named, G-21-gated):**',1)
compile(a,str(p),'exec');p.write_text(a);(out/'after-source.py').write_bytes(p.read_bytes())
print(json.dumps({'test_commit':commit['head'],'product_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'at':datetime.now(timezone.utc).isoformat(),'r1_failure':'After tests commit, before product write: exact block was13lines, not asserted14. Original retained.'}))
