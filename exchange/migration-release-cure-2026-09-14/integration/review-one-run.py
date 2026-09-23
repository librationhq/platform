"""Independent finite-overlay execution; no source, test or gate mutation."""
from pathlib import Path
import ast,hashlib,importlib.util,json,os,re,subprocess,sys,tempfile
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PATCH='e339425e7b555bebf832712a09673f3a14f335f30e09ad08555785843eda25cf'
CODE={'infra/migrate.sh':'01d00029c2839aeb7c1e87181fec0895511e0026730ff3a54b75f33f70e18f9c',
      'infra/migrate.py':'c6d60cbd27f1cf0803e63234be7561b003f0279c1453e0520859fe65331946af',
      'packages/spine/tests/test_migration_release.py':'f4df02c407d20eab9b08bb768e160a943af7c5b9397c17c6d20ae05f54aeba14'}
manifest=json.loads((HERE/'source-manifest.json').read_text())
digest=lambda b:hashlib.sha256(b).hexdigest()
assert digest((HERE/'candidate.patch').read_bytes())==PATCH==manifest['patch_sha256']
selected=['test_encoded_direct_parsing_control_cannot_escape_transaction',
          'test_parser_defaults_are_bound_with_utf8_and_real_escape_strings',
          'test_quoted_unicode_comments_crlf_and_escape_strings_preserve_values_and_hash',
          'test_session_lock_excludes_contenders_before_and_between_commits',
          'test_client_death_before_and_after_commit_preserves_recoverable_prefix']
summary={'patch_sha256':PATCH,'python':sys.version,'selected_methods':selected}
with tempfile.TemporaryDirectory(prefix='review-one-overlay-',dir=HERE) as temp:
    overlay=Path(temp)
    for relative,item in manifest['files'].items():
        assert relative in CODE or relative=='packages/spine/tests/db_util.py' or re.fullmatch(r'db/migrations/[0-9]{4}_[a-z0-9_]+\.sql',relative),relative
        if relative in CODE: assert item['sha256']==CODE[relative]
        body=Path(item['source']).read_bytes();assert digest(body)==item['sha256'],relative
        target=overlay/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body)
        target.chmod(0o755 if relative=='infra/migrate.sh' else 0o644)
    summary['finite_overlay_files']=len(manifest['files'])
    summary['migration_files']=sum(n.startswith('db/migrations/') for n in manifest['files'])
    # Run the existing discovery implementation only, never its gate main().
    os.environ['SPINE_TESTS_ROOT']=str(overlay)
    spec=importlib.util.spec_from_file_location('review_existing_discovery',ROOT/'evals/statespec_shards.py')
    discovery=importlib.util.module_from_spec(spec);spec.loader.exec_module(discovery)
    found=discovery.discover();assert found==['test_migration_release'],found
    summary['existing_discovery_result']=found
    summary['discovered_test_methods']=[n.name for n in ast.walk(ast.parse((overlay/'packages/spine/tests/test_migration_release.py').read_text())) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')]
    cmd=[sys.executable,'-m','unittest','-v',*['packages.spine.tests.test_migration_release.MigrationReleaseTests.'+n for n in selected]]
    summary['command']=cmd
    with (HERE/'review-one-tests.txt').open('w') as stream:
        stream.write('Independent exact finite overlay; existing discovery verified; selected actual test methods.\n'+repr(cmd)+'\n');stream.flush()
        result=subprocess.run(cmd,cwd=overlay,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),stdout=stream,stderr=subprocess.STDOUT,timeout=180)
    summary['exit_code']=result.returncode
summary['overlay_removed']=not overlay.exists()
summary['capture_sha256']=digest((HERE/'review-one-tests.txt').read_bytes())
(HERE/'review-one-verification.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
raise SystemExit(summary['exit_code'])
