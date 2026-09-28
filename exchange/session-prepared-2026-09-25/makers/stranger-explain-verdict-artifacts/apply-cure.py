*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');E=Path(__file__).parent;p=W/'packages/spine/tests/stranger_capture.py';s=p.read_text();(E/'red-test-source.py').write_bytes((W/'packages/spine/tests/test_stranger.py').read_bytes())
marker='class ReplayLifecycle:'
helper='''def verifier_verdict(stdout, returncode, expected):
    """One anchored conclusion; --explain diagnostics may precede it.

    The bound CLI emits GREEN, RED with one of these layers, or UNUSABLE.
    Detail lines may follow the conclusion. Never normalize retained output.
    """
    if type(returncode) is not int or returncode != expected or expected not in (0, 1):
        raise Refused('verifier status does not match control')
    conclusions = [line for line in stdout.splitlines()
                   if re.match(r'(?:GREEN|RED|UNUSABLE)\\b', line.lstrip())]
    if len(conclusions) != 1:
        raise Refused('missing or multiple verifier conclusions')
    line = conclusions[0]
    grammar = (r'GREEN: \\S[^\\r\\n]*' if expected == 0 else
               r'RED \\[(?:canonical|chain|truncation|merkle|timestamp|coverage)\\]: \\S[^\\r\\n]*')
    if re.fullmatch(grammar, line) is None:
        raise Refused('malformed or contradictory verifier conclusion')
    return line


'''
assert s.count(marker)==1;s=s.replace(marker,helper+marker)
old="""            prefix = 'GREEN:' if call['expected_returncode'] == 0 else 'RED ['
            if call['returncode'] != call['expected_returncode'] or not call['stdout'].startswith(prefix):
                raise Refused('original CLI outcome does not match control')"""
new="""            verifier_verdict(call['stdout'], call['returncode'], call['expected_returncode'])"""
assert s.count(old)==1;s=s.replace(old,new)
old="""            if result.returncode != 0 or not result.stdout.startswith('GREEN:') or 'head pinned and reached' not in result.stdout:
                raise Refused('additional original-export verification failed')"""
new="""            verdict = verifier_verdict(result.stdout, result.returncode, 0)
            if 'head pinned and reached' not in verdict:
                raise Refused('additional original-export verification failed')"""
assert s.count(old)==1;s=s.replace(old,new)
old="""                    data['head'] != (original['head'] if pinned else None) or
                    not data['stdout'].startswith('GREEN:' if expected == 0 else 'RED [')):
                raise Refused('retained CLI result/trust/control mismatch')"""
new="""                    data['head'] != (original['head'] if pinned else None)):
                raise Refused('retained CLI result/trust/control mismatch')
            verifier_verdict(data['stdout'], data['returncode'], expected)"""
assert s.count(old)==1;s=s.replace(old,new)
old="""                    data['returncode'] != 0 or not data['stdout'].startswith('GREEN:') or
                    'head pinned and reached' not in data['stdout'] or"""
new="""                    'head pinned and reached' not in verifier_verdict(
                        data['stdout'], data['returncode'], 0) or"""
assert s.count(old)==1;s=s.replace(old,new)
p.write_text(s);p=W/'tools/stranger_sources.json';v=json.loads(p.read_bytes());v['files']['packages/spine/tests/stranger_capture.py']=hashlib.sha256(s.encode()).hexdigest();p.write_text(json.dumps(v,indent=2)+'\n')
