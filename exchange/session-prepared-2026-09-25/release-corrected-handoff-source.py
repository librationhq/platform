*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
import hashlib,json,subprocess

s=Path(__file__).parent
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
def digest(b):return hashlib.sha256(b).hexdigest()
def copy(p):
    subprocess.run(['python3',str(s/'copy-report.py'),str(p),'exchange/session-prepared-2026-09-25/'+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
assert subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()=='7568bc4f9d3380fd916adac6c18bdc92ff5892c3'
assert not subprocess.check_output(['git','-C',str(w),'status','--porcelain'],text=True).strip()
p=s/'doors/governed-cut-b-later-witness-ORDINARY-4651.manifest.json'
assert digest(p.read_bytes())=='da76955d4d796efc658d6457c7bf0b564f88daf3e0e33e754d2bdd54d02ec35c'
m=json.loads(p.read_text())
for r in m['files']:
    b=Path(r['path']).read_bytes();assert len(b)==r['bytes'] and digest(b)==r['sha256']
receipt=s/'doors/governed-cut-b-later-witness-ORDINARY-4651.static.json'
q=json.loads(receipt.read_text())
for r in q['git_sources']:
    b=subprocess.check_output(['git','-C',r['repo'],'show',r['commit']+':'+r['path']])
    assert len(b)==r['bytes'] and digest(b)==r['sha256']
for r in q['patch_reconstruction']:
    b=(w/r['path']).read_bytes();assert len(b)==r['proposed']['bytes'] and digest(b)==r['proposed']['sha256']
for f in [p,receipt,s/'doors/governed-cut-b-later-witness-ORDINARY-4651.md',Path(__file__)]:copy(f)
t=datetime.now(timezone.utc).isoformat()
brief=s/'briefs/governed-cut-b-corrected-source-4650.md'
brief.write_text('''# Corrected governed handoff B source preparation

Root live continuation; T2 fictional proof/authority engineering, no actual real-use cliff. You are a report-only maker: write solely in the new scratch directory makers/governed-handoff-cut-b-4650-r3. You spawn no agents.

W2 is now committed and clean at7568bc4f9d3380fd916adac6c18bdc92ff5892c3 (tree d0ba0971814ccc51d2793a78228f9f31a8013bf0). First and later witnesses are committed before product. Root read/preserved your whole frozen witness handoff and coverage and verified40 files/28 inputs. Whole11545-byte independent later ordinary report54ea040d is bounded SOURCE-WITNESS SAFE, with full B still NOT READY. Root adopted whole13870-byte SOURCE-INTERFACES6da52fda as PR89, including the private SECURITY INVOKER fence and public attempt outbox_state/contact_ref. No runtime success or product signature exists.

This releases corrected B PRODUCT SOURCE DRAFTS only, not checkout edits or runtime. Implement the complete0127 schema, producer/routes/read/authority handling, state literals/fold/export support under the exact PR81–83/85/87/89 contract and frozen guard/transition designs. All B1–B8 protections must be implemented coherently, including all source-derived identities, closed shapes, native xid8, exact OLD/NEW-bound staged proofs, deferred final mirrors, settlement/restoration/absorption, original-time semantics, actor/tenant controls, page linkage and canonical chain readiness. Never integrate/copy forward an unguarded portion of v1 merely to satisfy the current samples. Frozen v1 and r2 design/witness packages remain unchanged.

Use the adopted finite typed input/field/error names, actual immutable sources, current exact witness bytes and existing grants/default privileges. No operation/progress GUC, generic transition permission framework, new relation beyond the eight, extra grant/role/security-definer, weakened guard or timestamp override. Model observation declarations establish structural SQL consistency only; actual trusted performer/SQLite provenance remains C. The fence return is valid only inside its current locked transaction and conveys no ACK or callback success. Do not claim arbitrary privileged-SQL forgery resistance or full AC4/SEC5.

Keep the16-path PR83 ceiling. In B the current worker, release.py, paging.py, fake and races remain exact. No corrected performer, concurrent ordinary SMS/fake seam expansion, ordinary source behavior change, real send or new lifecycle helper. Installed witness/instrument files stay exact; propose any necessary interface reconciliation explicitly rather than changing the test to accept unrelated failures. The old126 migrations, existing guards/assertions, sealed set, vault/held directories and every specific original-verifier/PR63/PR76/token/metadata/register/real-use/external hold remain untouched. No imports/tests, SQL engine, Docker/SQLite, processes/fixtures, network, dependency action, worktree/ref/index edit, push/PR/merge or formal status update.

Perform stdlib AST/compile-without-execution and immutable source checks only. Keep remaining B edge/proof/read/export/census obligations as B; C process/ACK/timing/budget/concurrency schedules stay distinct. A static source census may be freshly derived from actual finished0127 bytes; no guessed old count or invented live total. Test schema/source prerequisites are readiness conditions; none is a behavioral RED.

Deliver exact full candidate source files or patches against7568, input/artifact hashes, load-bearing invariants mapped to actual code and existing/new witness selectors, honest unresolved issues and coverage limits, source-only verification outputs, and a concise whole HANDOFF. Needed additional B paired witnesses may be proposed in separate source files before related product integration, preserving all current tests. Do not broaden scope to chase exhaustive C schedules. Stop at the handback; no runtime is armed. If a write is refused, return the whole report as text and do not evade the refusal. You spawn no agents.
''')
copy(brief)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
    f.write('- '+t+' — **Later ordinary source SAFE preserved; corrected B source preparation released.** Whole11545-byte account54ea040d read; '+str(len(m['files']))+' file identities and'+str(len(q['git_sources']))+' immutable Git identities verified, two instrument reconstructed bytes equal actual7568. Full B remains NOT READY. PR89 adoption plus committed witnesses satisfies the finite source-before-product condition. Separate brief releases corrected source drafts in new r3 scratch only, all B1–B8 guards required; no weak0127, worker/release/paging/fake/races change, checkout edit, import/runtime/resource or admission. Existing maker will be resumed after this record; no dispatch is claimed here.\n')
print(json.dumps({'at':t,'verified_files':len(m['files']),'verified_git_sources':len(q['git_sources']),'brief_bytes':brief.stat().st_size,'brief_sha256':digest(brief.read_bytes()),'release':'corrected B source drafts only; no runtime'}))
