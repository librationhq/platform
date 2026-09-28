*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import hashlib,difflib
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
E=Path(__file__).parent
old=S/'run-namespace-pr57-qualification-4651.py'
raw=old.read_bytes();assert hashlib.sha256(raw).hexdigest()=='ddaa055f15263588724bb8641862326ef40cb6cf037038291bbb82c05b231917'
s=raw.decode()
def replace(before,after):
    global s
    assert s.count(before)==1,(before,s.count(before))
    s=s.replace(before,after,1)
helpers='''def ready_in_budget(until, now):
    need(now < until, 'readiness observation/intervention deadline')


def validate_positive_flags(validation):
    value = strict(validation)
    need(isinstance(value, dict) and set(value) == {
        'bounded_record_consistent', 'runtime_qualified', 'ceremony_complete'}, 'validator result fields')
    need(value['bounded_record_consistent'] is True
         and value['runtime_qualified'] is False and value['ceremony_complete'] is False,
         'validator flags must be exact booleans')


def validate_ready_suffix(journal, prefix, attempt, ready):
    need(journal.startswith(prefix), 'journal prefix differs')
    expected = canonical({'seq': 3, 'kind': 'ready', 'attempt': attempt,
                          'source_sha256': SOURCE_SHA, 'marker': ready})
    need(expected.startswith(journal[len(prefix):]), 'ready journal suffix differs')


'''
replace('def ready_capture(ns, run, observations, attempt, deadline):\n    until = min(deadline, time.monotonic() + 10)',helpers+'def ready_capture(ns, run, observations, attempt, until):\n    ready_in_budget(until, time.monotonic())')
replace("        need(time.monotonic() < until, 'readiness observation deadline')", "        ready_in_budget(until, time.monotonic())")
replace("    need(len(lines) in (3, 4), 'unexpected event already past ready phase')\n    if len(lines) == 4 and lines[3].endswith(b'\\n'):\n        expected = {'seq': 3, 'kind': 'ready', 'attempt': attempt, 'source_sha256': SOURCE_SHA, 'marker': ready}\n        need(lines[3] == canonical(expected), 'ready journal event differs')", "    validate_ready_suffix(journal, prefix, attempt, ready)")
replace("'observed_at_unix': time.time(), 'context': context, 'leader': leader,", "'observed_at_unix': time.time(), 'observed_monotonic': time.monotonic(),\n           'ready_until_monotonic': until, 'context': context, 'leader': leader,")
replace('    return context, ready, ready_raw, journal_inode', '    ready_in_budget(until, time.monotonic())\n    return context, ready, ready_raw, journal_inode')
replace("            code, _, _ = commands.docker(['start', cid], deadline); need(code == 0, 'start failed')", "            start_invoked = time.monotonic()\n            ready_until = min(deadline, start_invoked + 10)\n            result['start_invoked_monotonic'] = start_invoked\n            result['ready_until_monotonic'] = ready_until\n            code, _, _ = commands.docker(['start', cid], deadline); need(code == 0, 'start failed')\n            result['start_returned_monotonic'] = time.monotonic()")
replace('ready_capture(ns, run, obs, attempt, deadline)', 'ready_capture(ns, run, obs, attempt, ready_until)')
replace("                if control == 'supervisor-loss':\n                    code, _, _ = commands.docker(['kill', '--signal', 'KILL', cid], deadline)", "                if control == 'supervisor-loss':\n                    ready_in_budget(ready_until, time.monotonic())\n                    code, _, _ = commands.docker(['kill', '--signal', 'KILL', cid], ready_until)")
replace('                        os.rename(run / \'events.jsonl\', preserved)', "                        ready_in_budget(ready_until, time.monotonic())\n                        os.rename(run / 'events.jsonl', preserved)")
replace("                    ns.publish_once(run / 'release.json', canonical(release))", "                    ready_in_budget(ready_until, time.monotonic())\n                    ns.publish_once(run / 'release.json', canonical(release))")
replace("                need(strict(validation) == {'bounded_record_consistent': True, 'runtime_qualified': False, 'ceremony_complete': False}, 'validator flags')", '                validate_positive_flags(validation)')
replace("                elif not create_attempted:\n                    result['closure_confirmed'] = True", "                elif not create_attempted:\n                    need(not commands.cli_unclosed, 'no container create, but owned CLI closure unresolved')\n                    result['closure_confirmed'] = True")
new=S/'run-namespace-pr57-qualification-4651-r2.py'
with new.open('xb') as f:f.write(s.encode())
(E/'controller-r1-to-r2.diff').write_text(''.join(difflib.unified_diff(raw.decode().splitlines(True),s.splitlines(True),fromfile=old.name,tofile=new.name)))
print(len(s.encode()),hashlib.sha256(s.encode()).hexdigest())
