*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast,json,hashlib
E=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/stranger-stage1-artifacts')
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
p=W/'packages/spine/tests/test_stranger.py';s=p.read_text();s=s.replace("\n\nif __name__ == '__main__':",'\n'+(E/'add-tests.txt').read_text()+"\n\nif __name__ == '__main__':");p.write_text(s)
p=W/'packages/spine/tests/stranger_capture.py';s=p.read_text();s=s.replace("'verifier_sha256': self.verifier_sha,\n                                 'toolchain'", "'verifier_sha256': self.verifier_sha,\n                                 'verifier_path': str(self.verifier),\n                                 'toolchain'")
s=s.replace("        self.store.audit()\n        self.closed = True", "        self.store.audit()\n        audit_exports(self.store.events, self.store.read_blob, self.source)\n        self.closed = True")
s=s.replace('\n_active = None\n',(E/'audit-events.txt').read_text()+'\n_active = None\n');p.write_text(s)
p=W/'tools/stranger.py';s=p.read_text();needle='    return report\n\n\ndef supervise';addition='''    starts = [e['data']['test_id'] for e in events if e['kind'] == 'startTest']
    stops = [e['data']['test_id'] for e in events if e['kind'] == 'stopTest']
    if starts != list(capture.REQUIRED) or stops != list(capture.REQUIRED):
        raise capture.Refused('child lifecycle stream is incomplete')
    def read_blob(ref):
        sha = ref['sha256']
        if ref['$blob'] != 'blobs/' + sha or ref['$blob'] not in files:
            raise capture.Refused('unretained blob reference')
        data = (root / ref['$blob']).read_bytes()
        if capture.digest(data) != sha or len(data) != ref['bytes']:
            raise capture.Refused('retained blob identity differs')
        return data
    source = check_source()
    capture.audit_exports(events, read_blob, source)
    return report


def supervise''';assert needle in s;s=s.replace(needle,addition);p.write_text(s)
# Freeze finite expected source bindings. This contract itself is reviewed source,
# not a self-attestation or a substitute for the ordinary/bypass door.
files=['packages/spine/tests/'+n+'.py' for n in ['test_living_loop','stranger_capture','test_journey_1_member_reports','test_journey_2_operator_accepts','test_journey_3_recipient_guided','test_journey_4_maintainer_recovers','test_journey_5_verifier_establishes','test_capability_ledger','test_third_party_verifier','local_tsa','db_util','__init__']]+['tools/stranger.py','verifier/verify_libration_export.py']
scope=ast.parse((W/'packages/spine/tests/stranger_capture.py').read_text());values={}
for n in scope.body:
 if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('STORIES','LEDGER'):
  values[n.targets[0].id]=ast.literal_eval(n.value)
contract={'reviewed_base':'ac26388c7d8173a6d0942dbbfb351a58ace913b3','required_ids':[*values['STORIES'],values['LEDGER']],'files':{f:hashlib.sha256((W/f).read_bytes()).hexdigest() for f in sorted(files)}}
(W/'tools/stranger_sources.json').write_text(json.dumps(contract,indent=2)+'\n')
print('extended result/artifact witnesses, stream revalidation, finite source contract')
