*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import hashlib,json
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
p=W/'tools/stranger.py';s=p.read_text();old="""    env = {key: os.environ[key] for key in
           ('PATH', 'HOME', 'TMPDIR', 'DOCKER_HOST', 'DOCKER_CONTEXT', 'DOCKER_CONFIG')
           if key in os.environ}
    env.update(PYTHONDONTWRITEBYTECODE='1', SPINE_TEST_WORKER=str(args.reserved_worker))
    result = supervise([sys.executable, str(Path(__file__).resolve()), '_child',
                        '--output', str(args.output.resolve()), '--run-id', run_id,
                        '--reserved-worker', str(args.reserved_worker)],
                       args.output, run_id, args.timeout, env)
""";new="""    command, env = child_command(args.output, run_id, args.reserved_worker, os.environ)
    result = supervise(command, args.output, run_id, args.timeout, env)
""";assert old in s;s=s.replace(old,new)
fn='''
def child_command(output, run_id, worker, environ):
    """Explicit fixture worker, limited environment; no source or runtime action."""
    env = {key: environ[key] for key in
           ('PATH', 'HOME', 'TMPDIR', 'DOCKER_HOST', 'DOCKER_CONTEXT', 'DOCKER_CONFIG')
           if key in environ}
    env.update(PYTHONDONTWRITEBYTECODE='1', SPINE_TEST_WORKER=str(worker))
    return ([sys.executable, str(Path(__file__).resolve()), '_child',
             '--output', str(Path(output).resolve()), '--run-id', run_id,
             '--reserved-worker', str(worker)], env)

'''
s=s.replace('\ndef main(argv=None):',fn+'\ndef main(argv=None):');p.write_text(s)
p=W/'packages/spine/tests/test_stranger.py';s=p.read_text();fn='''
    def test_child_worker_matches_db_util_contract_and_drops_ambient_provider_keys(self):
        import ast
        command, env = stranger.child_command(self.root / 'out', 'fictional-run', 4651,
                        {'PATH': '/fictional/bin', 'SPINE_TEST_WORKER': '0',
                         'FICTIONAL_PROVIDER_SECRET': 'must not pass'})
        self.assertEqual(env, {'PATH': '/fictional/bin', 'SPINE_TEST_WORKER': '4651',
                               'PYTHONDONTWRITEBYTECODE': '1'})
        self.assertEqual(command[-2:], ['--reserved-worker', '4651'])
        tree = ast.parse((stranger.ROOT / 'packages/spine/tests/db_util.py').read_text())
        assignment = next(n for n in tree.body if isinstance(n, ast.Assign)
                          and any(isinstance(t, ast.Name) and t.id == 'WORKER' for t in n.targets))
        keys = [n.value for n in ast.walk(assignment) if isinstance(n, ast.Constant)
                and isinstance(n.value, str)]
        self.assertIn('SPINE_TEST_WORKER', keys)
        self.assertNotIn('SPINE_WORKER', env)

''';s=s.replace("\n\nif __name__ == '__main__':",'\n'+fn+"\n\nif __name__ == '__main__':");p.write_text(s)
p=W/'tools/stranger_sources.json';c=json.loads(p.read_text());c['files']={f:hashlib.sha256((W/f).read_bytes()).hexdigest() for f in c['files']};p.write_text(json.dumps(c,indent=2)+'\n')
