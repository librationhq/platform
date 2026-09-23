from pathlib import Path
import json,hashlib
p=Path('exchange/r6-session-recovery-focus-2026-09-15/reviewer-one').resolve();m=json.loads((p.parent/'source-manifest.json').read_text());d=p/'negative-control/candidate';sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
for n,v in m['submitted_files'].items():
 src=p/'candidate'/n;assert sha(src)==v['candidate_sha256'];out=d/n;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(src.read_bytes())
src=p/'candidate/web/src/console/ConsoleShell.tsx';s=src.read_text();a='    if (origin && origin.generation !== generation.current) return\n';b='    if (submitting.current || !handle.trim() || !password) return';assert s.count(a)==1 and s.count(b)==1;s=s.replace(a,'').replace(b,'    if (!handle.trim() || !password) return');(d/'web/src/console/ConsoleShell.tsx').write_text(s)
probe='reviewer-session-boundaries.test.tsx';(d/'web/src/console'/probe).write_bytes((p/probe).read_bytes());(d/'web/node_modules').symlink_to((Path.cwd()/'web/node_modules'),target_is_directory=True)
config=(p/'vitest.config.mjs').read_text().replace(str(p/'candidate/web'),str(d/'web')).replace(str(p/'cache'),str(p/'negative-control/cache'));(p/'negative-control/vitest.config.mjs').write_text(config)
(p/'negative-control/manifest.json').write_text(json.dumps({'purpose':'Deliberately remove two synchronous duplicate guards in an owned disposable source copy; never a candidate','original_shell_sha256':sha(src),'mutated_shell_sha256':sha(d/'web/src/console/ConsoleShell.tsx'),'unchanged_probe_sha256':sha(p/probe),'removed_reload_guard':a.strip(),'removed_login_guard':'submitting.current ||'},indent=2)+'\n')
