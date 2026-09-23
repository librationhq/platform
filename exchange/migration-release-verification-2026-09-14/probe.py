#!/usr/bin/env python3
"""Run the unchanged release script against an owned, isolated PostgreSQL.

Report-only fault probe, not a replacement migration runner. No cloud accounts,
published ports, host mounts, production data or existing containers are used.
The psql shim only transports SQL to real container psql, with named faults.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import uuid

ROOT = Path(__file__).resolve().parents[2]
BASE = 'eb18e296d91b619dfa7359eb26694c789e6d84c7'
IMAGE = 'postgres@sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2'
RUNNER_SHA = '051164aa1c4c539529c027b8c02de398fe4ebbafda01287cb5091e92664f9730'
DOCKER = '/usr/local/bin/docker'

FIXTURE = '''BEGIN;
CREATE SCHEMA IF NOT EXISTS spine;
CREATE TABLE IF NOT EXISTS spine.schema_migrations (
 version text PRIMARY KEY, file_sha256 text NOT NULL,
 applied_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS spine.probe_effects (id bigserial PRIMARY KEY);
INSERT INTO spine.probe_effects DEFAULT VALUES;
INSERT INTO spine.schema_migrations (version,file_sha256)
 VALUES ('0001','(computed by the apply harness at apply time)')
 ON CONFLICT (version) DO NOTHING;
COMMIT;
'''

# SQL bytes are read once, then passed unmodified to real psql's stdin.
# Only the failure modes below alter execution; all are recorded explicitly.
SHIM = r'''import hashlib,json,os,pathlib,re,signal,subprocess,sys
container=os.environ['PROBE_CONTAINER']
assert re.fullmatch(r'libration-migration-probe-[0-9a-f]{12}',container)
args=sys.argv[1:]
mode=os.environ['PROBE_MODE']
payload=None
source=None
if '-f' in args:
 i=args.index('-f')+1
 source=pathlib.Path(args[i]).resolve()
 assert source.parent==pathlib.Path(os.environ['MIGRATIONS_DIR']).resolve()
 payload=source.read_bytes()
 args[i]='-'
 with open(os.environ['PROBE_SQL_TRACE'],'a') as f:
  f.write(json.dumps({'file':source.name,'executed_sha256':hashlib.sha256(payload).hexdigest()})+'\n')
if '-c' in args:
 sql=args[args.index('-c')+1]
 if mode=='fail_final_read' and 'SELECT version, file_sha256 FROM spine.schema_migrations ORDER BY version' in sql:
  print('INJECTED_FINAL_LEDGER_READ_FAILURE',file=sys.stderr)
  sys.exit(73)
 if mode=='kill_before_checksum' and 'UPDATE spine.schema_migrations SET file_sha256=' in sql:
  pid=int(pathlib.Path(os.environ['PROBE_PID_FILE']).read_text())
  assert os.getppid()==pid
  pathlib.Path(os.environ['PROBE_KILL_MARK']).write_text('SQL committed; runner killed before checksum UPDATE\n')
  os.kill(pid,signal.SIGKILL)
  sys.exit(87)
result=subprocess.run(['/usr/local/bin/docker','exec','-i',container,'psql',*args],input=payload)
if result.returncode==0 and source is not None and mode=='mutate_after_commit':
 with source.open('ab') as f: f.write(b'\n-- changed after psql committed the captured bytes\n')
sys.exit(result.returncode)
'''


def run(args, **kw):
    return subprocess.run(args, capture_output=True, text=True, check=True, **kw)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    output = Path(parser.parse_args().output).resolve()
    assert not output.exists(), 'Evidence output must be new'
    runner = ROOT / 'infra/migrate.sh'
    assert hashlib.sha256(runner.read_bytes()).hexdigest() == RUNNER_SHA
    listed = run(['git','ls-tree','-r','--name-only',BASE,'--','db/migrations'],cwd=ROOT).stdout.splitlines()
    assert listed and all(re.fullmatch(r'db/migrations/[0-9]{4}_[a-z0-9_]+\.sql',s) for s in listed)
    assert [s.split('/')[-1][:4] for s in listed] == [f'{i:04d}' for i in range(1,len(listed)+1)]
    name = 'libration-migration-probe-' + uuid.uuid4().hex[:12]
    result = {'base':BASE,'runner_sha256':RUNNER_SHA,'image':IMAGE,'container_name':name,
              'scope':'Real PostgreSQL, unchanged host Bash runner, Docker-exec psql transport. Main corpus excludes unlanded 0124. Named faults use owned fixture/process only. No RDS, IAM, release-lock, full oracle or production qualification.',
              'cases':{},'source_files':{}}
    started = False
    with tempfile.TemporaryDirectory(prefix='libration-migration-probe-') as temp:
        tmp = Path(temp)
        corpus = tmp/'main'; corpus.mkdir()
        for s in listed:
            body = subprocess.check_output(['git','show',f'{BASE}:{s}'],cwd=ROOT)
            (corpus/Path(s).name).write_bytes(body)
            result['source_files'][s] = hashlib.sha256(body).hexdigest()
        shim = tmp/'bin'; shim.mkdir()
        (shim/'psql').write_text('#!'+sys.executable+'\n'+SHIM)
        (shim/'psql').chmod(0o755)

        def sql(database, statement):
            return run([DOCKER,'exec','-i',name,'psql','-U','postgres','-d',database,
                        '-v','ON_ERROR_STOP=1','-qtA','-c',statement]).stdout.strip()

        def new_database(database):
            assert re.fullmatch(r'probe_[a-z_]+',database)
            sql('postgres','CREATE DATABASE '+database)

        def attempt(label, database, directory, mode='normal'):
            env = os.environ.copy()
            trace = tmp/(label+'.trace')
            pid_file = tmp/(label+'.pid')
            kill_mark = tmp/(label+'.killed')
            env.update(PATH=str(shim)+':'+os.defpath, MIGRATIONS_DIR=str(directory),
                       RUN_GATED_MIGRATE='I-AM-THE-GATED-RELEASE-STEP',
                       SPINE_MIGRATE_DATABASE_URL='postgresql://postgres@localhost/'+database,
                       PROBE_CONTAINER=name, PROBE_MODE=mode, PROBE_SQL_TRACE=str(trace),
                       PROBE_PID_FILE=str(pid_file), PROBE_KILL_MARK=str(kill_mark))
            proc = subprocess.Popen(['/bin/bash',str(runner)],env=env,stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE,text=True)
            pid_file.write_text(str(proc.pid))
            try:
                stdout,stderr = proc.communicate(timeout=240)
            except subprocess.TimeoutExpired:
                proc.kill(); stdout,stderr = proc.communicate()
                raise RuntimeError('Own migration runner timed out: '+label)
            record = {'returncode':proc.returncode,'stdout':stdout,'stderr':stderr,
                      'sql_files_executed':[json.loads(s) for s in trace.read_text().splitlines()] if trace.exists() else [],
                      'injected_kill_reached':kill_mark.exists()}
            result['cases'][label] = record
            print(label, 'exit', proc.returncode, 'files', len(record['sql_files_executed']),flush=True)
            return record

        def fixture(label):
            directory = tmp/label; directory.mkdir()
            (directory/'0001_probe.sql').write_text(FIXTURE)
            return directory

        try:
            run([DOCKER,'run','-d','--pull=never','--name',name,'--network','none',
                 '--memory','1g','--cpus','2','--read-only',
                 '--tmpfs','/var/lib/postgresql:rw,nosuid,nodev,size=512m',
                 '--tmpfs','/var/run/postgresql:rw,nosuid,nodev', '--tmpfs','/tmp:rw,nosuid,nodev',
                 '-e','POSTGRES_HOST_AUTH_METHOD=trust',IMAGE])
            started = True
            for _ in range(100):
                ready = subprocess.run([DOCKER,'exec',name,'pg_isready','-h','127.0.0.1','-U','postgres'],capture_output=True)
                if ready.returncode==0: break
                time.sleep(.2)
            else: raise RuntimeError('Owned PostgreSQL did not become ready')
            result['postgres_version'] = sql('postgres','SELECT version()')
            result['runtime_shape'] = json.loads(run([DOCKER,'inspect',name]).stdout)[0]['HostConfig']

            new_database('probe_main')
            first = attempt('main_first','probe_main',corpus)
            assert first['returncode']==0, 'Main bootstrap failed; inspect captured evidence'
            before = sql('probe_main','SELECT version,file_sha256 FROM spine.schema_migrations ORDER BY version')
            repeat = attempt('main_repeat','probe_main',corpus)
            after = sql('probe_main','SELECT version,file_sha256 FROM spine.schema_migrations ORDER BY version')
            result['main_repeat_ledger_unchanged'] = before==after
            assert repeat['returncode']!=0 and 'already exists' in repeat['stderr']
            assert before==after

            new_database('probe_history'); history = fixture('history')
            initial = attempt('history_initial','probe_history',history)
            old = sql('probe_history',"SELECT file_sha256 FROM spine.schema_migrations WHERE version='0001'")
            with (history/'0001_probe.sql').open('a') as f: f.write('\n-- edited after it was already applied\n')
            changed = hashlib.sha256((history/'0001_probe.sql').read_bytes()).hexdigest()
            repeated = attempt('history_changed','probe_history',history)
            stored = sql('probe_history',"SELECT file_sha256 FROM spine.schema_migrations WHERE version='0001'")
            count = sql('probe_history','SELECT count(*) FROM spine.probe_effects')
            result['historical_checksum'] = {'before':old,'edited_file':changed,'after':stored,'effect_count':count}
            assert initial['returncode']==repeated['returncode']==0 and old!=changed==stored and count=='2'

            new_database('probe_crash')
            killed = attempt('main_killed_before_hash','probe_crash',corpus,'kill_before_checksum')
            result['crash_ledger'] = sql('probe_crash','SELECT version,file_sha256 FROM spine.schema_migrations ORDER BY version')
            resumed = attempt('main_resume_after_kill','probe_crash',corpus)
            assert killed['returncode']==-9 and killed['injected_kill_reached']
            assert '(computed by the apply harness at apply time)' in result['crash_ledger']
            assert resumed['returncode']!=0 and 'already exists' in resumed['stderr']

            new_database('probe_read_failure')
            read_failure = attempt('final_read_failure','probe_read_failure',fixture('read_failure'),'fail_final_read')
            assert read_failure['returncode']==0 and 'INJECTED_FINAL_LEDGER_READ_FAILURE' in read_failure['stderr']
            assert 'every sha matches its file' in read_failure['stdout']

            new_database('probe_mutation'); mutation = fixture('mutation')
            mutated = attempt('changed_after_execution','probe_mutation',mutation,'mutate_after_commit')
            executed = mutated['sql_files_executed'][0]['executed_sha256']
            current = hashlib.sha256((mutation/'0001_probe.sql').read_bytes()).hexdigest()
            stored = sql('probe_mutation',"SELECT file_sha256 FROM spine.schema_migrations WHERE version='0001'")
            result['execution_checksum'] = {'executed':executed,'later_file':current,'stored':stored}
            assert mutated['returncode']==0 and executed!=current==stored
            result['probe_completed'] = True
        except BaseException as exc:
            result['probe_error'] = repr(exc)
            raise
        finally:
            if started:
                removed = subprocess.run([DOCKER,'rm','-f','-v',name],capture_output=True,text=True)
                result['cleanup'] = {'returncode':removed.returncode,'stdout':removed.stdout,'stderr':removed.stderr}
            result['runner_unchanged'] = hashlib.sha256(runner.read_bytes()).hexdigest()==RUNNER_SHA
            output.write_text(json.dumps(result,indent=2)+'\n')
            print('evidence',output,flush=True)


if __name__=='__main__':
    main()
