*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');r=json.loads((s/'deflection-product-release.json').read_text());assert r['runtime_closed']
assert subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()==r['source'];assert not subprocess.check_output(['git','-C',str(w),'status','--porcelain']).strip()
p=w/'packages/spine/api/app.py';old=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='33a876f411b4d0f3f0b5c961afc8272aa28c29a1b9e6c8a9813aa87ac91cceb6'
pairs=[('the card carries no live deflection."""','the card carries no live deflection. Only reports created by member_web\n    intake are compatible with this incumbent callback. Source compatibility\n    does not authenticate its caller or prove that a person viewed guidance."""'),('"SELECT r.card_id, c.overlay FROM spine.reports r "','"SELECT r.card_id, c.overlay, r.source_channel "\n                    "FROM spine.reports r "'),('                card_id, overlay = row\n','                card_id, overlay, source_channel = row\n                if source_channel != MEMBER_WEB_CHANNEL:\n                    raise HTTPException(\n                        409, "This endpoint cannot confirm a web deflection "\n                             "for this report.")\n')]
new=old
for a,b in pairs:assert new.count(a)==1,a;new=new.replace(a,b)
p.write_text(new);diff=subprocess.check_output(['git','-C',str(w),'diff','--','packages/spine/api/app.py'],text=True);(s/'deflection-channel-product.diff').write_text(diff);subprocess.run(['git','-C',str(w),'diff','--check'],check=True)
print(diff);print(json.dumps({'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'test_unchanged':not subprocess.check_output(['git','-C',str(w),'diff','--','packages/spine/tests/test_deflection_channel.py']).strip()}))
