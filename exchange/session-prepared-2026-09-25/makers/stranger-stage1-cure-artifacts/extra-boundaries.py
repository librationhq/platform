*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
p=Path('~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_stranger.py')
s=p.read_text()
s=s.replace("        variants = [\n", "        def duplicate(events, kind):\n            index = next(i for i, e in enumerate(events) if e['kind'] == kind)\n            events.insert(index, dict(events[index]))\n        variants = [\n",1)
s=s.replace("            ('early_success', lambda es: move_before(es, 'addSuccess', 'startTest'), None),", "            ('early_success', lambda es: move_before(es, 'addSuccess', 'startTest'), None),\n            ('completion_before_run_stop', lambda es: move_before(es, 'original-verified', 'stopTestRun'), None),\n            ('late_provenance', lambda es: move_before(es, 'provenance', 'stopTestRun'), None),\n            ('summary_count', lambda es: None, {'ordinary_tests_run': 0}),\n            ('summary_success', lambda es: None, {'ordinary_was_successful': False}),\n            ('summary_callbacks', lambda es: None, {'named_success_callbacks': []}),")
s=s.replace("        for name, mutate, summary in variants:\n", "        variants += [('duplicate_' + kind, lambda es, k=kind: duplicate(es, k), None)\n                     for kind in ('startTestRun', 'startTest', 'addSuccess',\n                                  'stopTest', 'stopTestRun')]\n        for name, mutate, summary in variants:\n",1)
s=s.replace("for phase in ('before_run', 'after_stop', 'wrong_story'):","for phase in ('before_run', 'after_success', 'after_stop', 'wrong_story'):")
s=s.replace("                    elif phase == 'after_stop':\n", "                    elif phase == 'after_success':\n                        index = next(i for i, e in enumerate(events) if e['kind'] == 'addSuccess') + 1\n                    elif phase == 'after_stop':\n")
p.write_text(s)
