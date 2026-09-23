"""Real-PG runner regressions. Only owned disposable containers/fixture files.

RUNNER selects the real old runner or the candidate; test expectations never
change between those runs. The shim transports to real psql (not a SQL mock).
Named faults deliberately edit owned input or fail a required verification read.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import unittest
import uuid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = 'eb18e296d91b619dfa7359eb26694c789e6d84c7'
IMAGE = 'postgres@sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2'
DOCKER = '/usr/local/bin/docker'
PLACEHOLDER = '(computed by the apply harness at apply time)'
FIXTURE = """BEGIN;
CREATE SCHEMA IF NOT EXISTS spine;
CREATE TABLE IF NOT EXISTS spine.schema_migrations (
 version text PRIMARY KEY, file_sha256 text NOT NULL,
 applied_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS spine.probe_effects (id int NOT NULL);
INSERT INTO spine.probe_effects VALUES (1);
INSERT INTO spine.schema_migrations (version,file_sha256)
 VALUES ('0001','(computed by the apply harness at apply time)')
 ON CONFLICT (version) DO NOTHING;
COMMIT;
"""

SHIM = r'''import os,pathlib,subprocess,sys
args=sys.argv[1:]
mode=os.environ.get('PROBE_MODE','normal')
payload=None
source=None
if '-f' in args:
 i=args.index('-f')+1
 if args[i]=='-': payload=sys.stdin.buffer.read()
 else:
  source=pathlib.Path(args[i]); payload=source.read_bytes(); args[i]='-'
if mode=='final_failure':
 if '-c' in args and 'SELECT version, file_sha256 FROM spine.schema_migrations ORDER BY version' in args[args.index('-c')+1]:
  print('INJECTED_FINAL_QUERY_FAILURE',file=sys.stderr); sys.exit(73)
 if payload is not None:
  payload=payload.replace(b'-- RELEASE_FINAL_VERIFY\n',b'SELECT missing_release_final_check();\n')
if mode=='source_edit' and payload is not None and source is None:
 p=pathlib.Path(os.environ['MIGRATIONS_DIR'])/'0001_probe.sql'
 with p.open('ab') as f: f.write(b'\n-- edited after capture\n')
if mode in ('pause_before','pause_after') and payload is not None:
 version=os.environ.get('PROBE_VERSION','0002')
 marker=(('-- RELEASE_BEFORE_COMMIT ' if mode=='pause_before' else '-- RELEASE_AFTER_COMMIT ')+version+'\n').encode()
 assert payload.count(marker)==1
 checkpoint='/tmp/'+os.environ['PROBE_LABEL']+'.reached'
 pause=("\\! sh -c 'touch "+checkpoint+"; exec sleep 30' >/dev/null 2>&1\n").encode()
 payload=payload.replace(marker,pause)
if mode=='pause_locked' and payload is not None:
 assert payload.count(b'-- RELEASE_LOCKED\n')==1
 payload=payload.replace(b'-- RELEASE_LOCKED\n',b"SELECT pg_sleep(3) /* release_lock_checkpoint */;\n")
container=os.environ['PROBE_CONTAINER']
assert container.startswith('libration-migration-cure-')
pidfile='/tmp/'+os.environ['PROBE_LABEL']+'.pid'
r=subprocess.run(['/usr/local/bin/docker','exec','-i',container,'sh','-c',
 'echo $$ > "$1"; shift; exec psql "$@"','psql-shim',pidfile,*args],input=payload)
if mode=='source_edit' and source is not None and r.returncode==0:
 with source.open('ab') as f: f.write(b'\n-- edited after capture\n')
sys.exit(r.returncode)
'''


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.name = 'libration-migration-cure-' + uuid.uuid4().hex[:12]
        cls.tmpctx = tempfile.TemporaryDirectory(prefix='libration-migration-cure-')
        cls.tmp = Path(cls.tmpctx.name)
        cls.records = {'base': BASE, 'container': cls.name, 'image': IMAGE,
                       'runner': os.environ['RUNNER'], 'attempts': [], 'observations': {}}
        cls.shim = cls.tmp/'bin'; cls.shim.mkdir()
        shim = cls.shim/'psql'
        shim.write_text('#!'+sys.executable+'\n'+SHIM); shim.chmod(0o755)
        cls.runner = Path(os.environ['RUNNER']).resolve()
        cls.records['runner_sha256'] = hashlib.sha256(cls.runner.read_bytes()).hexdigest()
        cls.run_cmd([DOCKER,'run','-d','--pull=never','--name',cls.name,
            '--network','none','--memory','1g','--cpus','2','--pids-limit','128','--read-only',
            '--tmpfs','/var/lib/postgresql:rw,nosuid,nodev,size=512m',
            '--tmpfs','/var/run/postgresql:rw,nosuid,nodev',
            '--tmpfs','/tmp:rw,nosuid,nodev','-e','POSTGRES_HOST_AUTH_METHOD=trust',IMAGE])
        for _ in range(100):
            r = subprocess.run([DOCKER,'exec',cls.name,'pg_isready','-h','127.0.0.1','-U','postgres'],capture_output=True)
            if r.returncode == 0: break
            time.sleep(.2)
        else: raise RuntimeError('Owned postgres never became ready')
        cls.records['postgres_version'] = cls.sql('postgres','SELECT version()')
        cls.records['runtime_shape'] = json.loads(cls.run_cmd([DOCKER,'inspect',cls.name]).stdout)[0]['HostConfig']

    @classmethod
    def tearDownClass(cls):
        r = subprocess.run([DOCKER,'rm','-f','-v',cls.name],capture_output=True,text=True)
        cls.records['cleanup'] = {'returncode':r.returncode,'stdout':r.stdout,'stderr':r.stderr}
        Path(os.environ['RESULTS']).write_text(json.dumps(cls.records,indent=2)+'\n')
        cls.tmpctx.cleanup()

    @staticmethod
    def run_cmd(args, **kwargs):
        return subprocess.run(args,capture_output=True,text=True,check=True,timeout=60,**kwargs)

    @classmethod
    def sql(cls, db, sql):
        return cls.run_cmd([DOCKER,'exec','-i',cls.name,'psql','-U','postgres','-d',db,
                           '-v','ON_ERROR_STOP=1','-qtA','-c',sql]).stdout.strip()

    def setUp(self):
        self.db = 'probe_'+uuid.uuid4().hex[:12]
        self.sql('postgres','CREATE DATABASE '+self.db)
        self.directory = self.tmp/self.db; self.directory.mkdir()
        (self.directory/'0001_probe.sql').write_text(FIXTURE)

    def attempt(self, mode='normal', *, start=False, gate=True, checkpoint='0002'):
        label = 'case_'+uuid.uuid4().hex[:12]
        env = os.environ.copy()
        env.update(PATH=str(self.shim)+':/opt/homebrew/bin:/usr/local/bin:'+os.defpath,
            RUN_GATED_MIGRATE='I-AM-THE-GATED-RELEASE-STEP' if gate else '',
            SPINE_MIGRATE_DATABASE_URL='postgresql://postgres@localhost/'+self.db+'?application_name='+label,
            MIGRATIONS_DIR=str(self.directory), PROBE_CONTAINER=self.name,
            PROBE_MODE=mode, PROBE_LABEL=label, PROBE_VERSION=checkpoint)
        proc = subprocess.Popen(['/bin/bash',str(self.runner)],env=env,
                                stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        if start: return proc,label
        return self.finish(proc,label,mode)

    def finish(self,proc,label,mode):
        out,err = proc.communicate(timeout=180)
        rec = {'test':self.id(),'label':label,'mode':mode,'returncode':proc.returncode,'stdout':out,'stderr':err}
        self.records['attempts'].append(rec)
        print(self._testMethodName,mode,'exit',proc.returncode,flush=True)
        return rec

    def ledger(self):
        return self.sql(self.db,'SELECT version,file_sha256,applied_at FROM spine.schema_migrations ORDER BY version')

    def observe(self, **values):
        self.records['observations'].setdefault(self._testMethodName,{}).update(values)

    def append(self, number, body=''):
        p = self.directory/f'{number:04d}_probe.sql'
        p.write_text('BEGIN;\n'+body+f"\nINSERT INTO spine.schema_migrations (version,file_sha256) VALUES ('{number:04d}','{PLACEHOLDER}');\nCOMMIT;\n")
        return p

    def test_repeat(self):
        self.assertEqual(self.attempt()['returncode'],0)
        before = self.ledger()
        r = self.attempt()
        after = self.ledger()
        effects = self.sql(self.db,'SELECT count(*) FROM spine.probe_effects')
        self.observe(before=before,after=after,effects=effects)
        self.assertEqual(r['returncode'],0)
        self.assertEqual(effects,'1','repeat must not rerun migration effects')
        self.assertEqual(before,after)

    def test_tampered_history(self):
        self.assertEqual(self.attempt()['returncode'],0)
        before=self.ledger()
        with (self.directory/'0001_probe.sql').open('a') as f: f.write('-- altered historical source\n')
        r=self.attempt(); after=self.ledger()
        self.observe(before=before,after=after)
        self.assertNotEqual(r['returncode'],0,'changed history must refuse')
        self.assertEqual(before,after)
        self.assertEqual(self.sql(self.db,'SELECT count(*) FROM spine.probe_effects'),'1')

    def test_final_failure(self):
        r=self.attempt('final_failure')
        self.assertNotEqual(r['returncode'],0,'required final query failure cannot report success')

    def test_captured_bytes(self):
        original=hashlib.sha256((self.directory/'0001_probe.sql').read_bytes()).hexdigest()
        r=self.attempt('source_edit')
        stored=self.sql(self.db,"SELECT file_sha256 FROM spine.schema_migrations WHERE version='0001'")
        changed=hashlib.sha256((self.directory/'0001_probe.sql').read_bytes()).hexdigest()
        self.observe(original=original,stored=stored,changed=changed)
        self.assertEqual(r['returncode'],0)
        self.assertNotEqual(original,changed)
        self.assertEqual(original,stored,'ledger must hash captured executed source')
        self.assertNotEqual(self.attempt()['returncode'],0,'later invocation must refuse the changed file')
        self.assertEqual(self.sql(self.db,'SELECT count(*) FROM spine.probe_effects'),'1')

    def test_full_corpus(self):
        (self.directory/'0001_probe.sql').unlink()
        files=self.run_cmd(['git','ls-tree','-r','--name-only',BASE,'--','db/migrations'],cwd=ROOT).stdout.splitlines()
        self.assertEqual([Path(p).name[:4] for p in files],[f'{i:04d}' for i in range(1,124)])
        manifest={}
        for p in files:
            body=subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT)
            (self.directory/Path(p).name).write_bytes(body)
            manifest[p]=hashlib.sha256(body).hexdigest()
        self.observe(source_manifest=manifest)
        self.assertEqual(self.attempt()['returncode'],0)
        before=self.ledger()
        self.assertEqual(len(before.splitlines()),123)
        self.assertEqual(self.attempt()['returncode'],0)
        after=self.ledger()
        self.observe(before=before,after=after)
        self.assertEqual(before,after)

    def test_pending_suffix(self):
        self.assertEqual(self.attempt()['returncode'],0)
        self.append(2,'INSERT INTO spine.probe_effects VALUES (2);')
        self.assertEqual(self.attempt()['returncode'],0)
        before=self.ledger()
        self.assertEqual(self.attempt()['returncode'],0)
        self.assertEqual(self.ledger(),before)
        self.assertEqual(self.sql(self.db,'SELECT id FROM spine.probe_effects ORDER BY id'),'1\n2')

    def test_duplicate_version(self):
        (self.directory/'0001_duplicate.sql').write_text(FIXTURE)
        r=self.attempt()
        self.assertNotEqual(r['returncode'],0)
        self.assertEqual(self.sql(self.db,"SELECT to_regclass('spine.schema_migrations') IS NULL"),'t')

    def test_ledger_hole(self):
        self.append(2)
        self.assertEqual(self.attempt()['returncode'],0)
        self.sql(self.db,"DELETE FROM spine.schema_migrations WHERE version='0001'")
        before=self.ledger()
        self.assertNotEqual(self.attempt()['returncode'],0)
        self.assertEqual(self.ledger(),before)

    def test_placeholder_refusal(self):
        self.assertEqual(self.attempt()['returncode'],0)
        self.sql(self.db,f"UPDATE spine.schema_migrations SET file_sha256='{PLACEHOLDER}'")
        before=self.ledger()
        self.assertNotEqual(self.attempt()['returncode'],0)
        self.assertEqual(before,self.ledger())

    def test_unexplained_version(self):
        self.assertEqual(self.attempt()['returncode'],0)
        self.sql(self.db,"INSERT INTO spine.schema_migrations (version,file_sha256) VALUES ('9999','unexplained')")
        before=self.ledger()
        self.assertNotEqual(self.attempt()['returncode'],0)
        self.assertEqual(before,self.ledger())

    def test_failure_rollback_retry(self):
        self.append(2,'CREATE TABLE spine.failed_effect (id int); SELECT missing_function_for_failure();')
        self.append(3,'CREATE TABLE spine.later_effect (id int);')
        self.assertNotEqual(self.attempt()['returncode'],0)
        prefix=self.ledger()
        self.assertEqual(len(prefix.splitlines()),1)
        self.assertEqual(self.sql(self.db,"SELECT to_regclass('spine.failed_effect') IS NULL AND to_regclass('spine.later_effect') IS NULL"),'t')
        self.append(2,'CREATE TABLE spine.failed_effect (id int);')
        self.assertEqual(self.attempt()['returncode'],0)
        self.assertEqual(len(self.ledger().splitlines()),3)
        self.assertEqual(self.ledger().splitlines()[0],prefix)
        self.observe(successful_prefix=prefix,after_retry=self.ledger())

    def wait_query(self, fragment):
        for _ in range(120):
            r=self.sql('postgres',f"SELECT count(*) FROM pg_stat_activity WHERE datname='{self.db}' AND state='active' AND query LIKE '%{fragment}%'")
            if r=='1': return
            time.sleep(.05)
        self.fail('fault checkpoint not reached: '+fragment)

    def test_simultaneous(self):
        first,label=self.attempt('pause_locked',start=True)
        self.wait_query('release_lock_checkpoint')
        second=self.attempt()
        one=self.finish(first,label,'pause_locked')
        self.assertEqual(one['returncode'],0)
        self.assertNotEqual(second['returncode'],0,'contender must refuse while lock is held')
        self.assertIn('release lock busy',second['stderr'])
        self.assertEqual(self.attempt()['returncode'],0,'new attempt must reread committed state')
        self.assertEqual(self.sql(self.db,'SELECT count(*) FROM spine.probe_effects'),'1')

    def test_lock_survives_commit(self):
        self.append(2,"SELECT pg_sleep(3) /* release_lock_checkpoint */;")
        first,label=self.attempt(start=True)
        self.wait_query('release_lock_checkpoint')
        self.assertEqual(len(self.ledger().splitlines()),1,'first migration must already be committed')
        second=self.attempt()
        self.assertNotEqual(second['returncode'],0)
        self.assertIn('release lock busy',second['stderr'])
        self.assertEqual(self.finish(first,label,'normal')['returncode'],0)
        self.assertEqual(self.attempt()['returncode'],0)

    def test_invalid_envelope(self):
        rejected = {
            'internal_commit': 'BEGIN; SELECT 1; COMMIT; SELECT 2; COMMIT;',
            'commit_and_chain': 'BEGIN; SELECT 1; COMMIT AND CHAIN;',
            'rollback': 'BEGIN; SELECT 1; ROLLBACK;',
            'prepare': "BEGIN; PREPARE TRANSACTION 'migration'; COMMIT;",
            'psql_command': 'BEGIN;\n\\quit\nCOMMIT;',
            'unfinished_dollar': 'BEGIN; DO $body$ BEGIN; END; COMMIT;',
            'unfinished_comment': 'BEGIN; /* COMMIT;',
            'unterminated_literal': "BEGIN; SELECT 'COMMIT;",
            'dialect_change': "BEGIN; SET standard_conforming_strings=off; COMMIT;",
            'escape_continuation': "BEGIN; SELECT E'first part '\n 'continued quote\\\' COMMIT; remains string'; COMMIT;",
        }
        for label,body in rejected.items():
            with self.subTest(label=label):
                self.append(2).write_text(body)
                r=self.attempt()
                self.assertNotEqual(r['returncode'],0)
                self.assertIn('REFUSED',r['stderr'])
                self.assertEqual(self.sql(self.db,"SELECT to_regclass('spine.schema_migrations') IS NULL"),'t')

    def test_quoted_boundaries(self):
        self.append(2,"""/* outer COMMIT; /* nested COMMIT; */ end */
CREATE FUNCTION spine.quoted_boundary() RETURNS text LANGUAGE plpgsql AS $body$
BEGIN
 RETURN 'COMMIT; -- still a string';
END;
$body$;
SELECT spine.quoted_boundary(), E'quote\\\' COMMIT; remains string', 'doubled '' COMMIT;';
CREATE TABLE spine."COMMIT;" ("BEGIN;" int);
-- COMMIT;
""")
        self.assertEqual(self.attempt()['returncode'],0)
        self.assertEqual(len(self.ledger().splitlines()),2)
        self.assertEqual(self.sql(self.db,'SELECT spine.quoted_boundary()'),'COMMIT; -- still a string')

    def kill_at(self, mode):
        self.assertEqual(self.attempt()['returncode'],0)
        prefix=self.ledger()
        self.append(2,'CREATE TABLE spine.kill_effect (id int);')
        self.append(3,'CREATE TABLE spine.after_kill (id int);')
        proc,label=self.attempt(mode,start=True)
        for _ in range(120):
            ready=subprocess.run([DOCKER,'exec',self.name,'test','-f','/tmp/'+label+'.reached'],capture_output=True)
            if ready.returncode==0: break
            time.sleep(.05)
        else: self.fail('client pause not reached')
        before_kill=self.ledger()
        pid=self.run_cmd([DOCKER,'exec',self.name,'cat','/tmp/'+label+'.pid']).stdout.strip()
        self.assertRegex(pid,r'^[0-9]+$')
        self.run_cmd([DOCKER,'exec',self.name,'kill','-KILL',pid])
        r=self.finish(proc,label,mode)
        self.assertNotEqual(r['returncode'],0)
        # Wait for PostgreSQL to observe this client's disconnect. No explicit
        # backend termination or ledger repair participates in recovery.
        for _ in range(120):
            if self.sql('postgres',f"SELECT count(*) FROM pg_stat_activity WHERE application_name='{label}'")=='0': break
            time.sleep(.05)
        else: self.fail('killed client connection remains live')
        before_retry=self.ledger()
        self.observe(before_kill=before_kill,before_retry=before_retry,killed_psql_pid=pid,successful_prefix=prefix)
        self.assertEqual(len(before_retry.splitlines()),1 if mode=='pause_before' else 2)
        self.assertEqual(before_retry.splitlines()[0],prefix)
        self.assertEqual(self.sql(self.db,"SELECT to_regclass('spine.after_kill') IS NULL"),'t')
        self.assertEqual(self.attempt()['returncode'],0)
        self.assertEqual(len(self.ledger().splitlines()),3)
        self.assertEqual(self.ledger().splitlines()[0],prefix)

    def test_kill_before_commit(self): self.kill_at('pause_before')
    def test_kill_after_commit(self): self.kill_at('pause_after')

    def test_bootstrap_interruptions(self):
        source=subprocess.check_output(['git','show',BASE+':db/migrations/0001_tenants_and_rls.sql'],cwd=ROOT)
        digest=hashlib.sha256(source).hexdigest()
        for mode in ('pause_before','pause_after'):
            with self.subTest(mode=mode):
                self.setUp()
                (self.directory/'0001_probe.sql').unlink()
                (self.directory/'0001_tenants_and_rls.sql').write_bytes(source)
                proc,label=self.attempt(mode,start=True,checkpoint='0001')
                for _ in range(120):
                    ready=subprocess.run([DOCKER,'exec',self.name,'test','-f','/tmp/'+label+'.reached'],capture_output=True)
                    if ready.returncode==0: break
                    time.sleep(.05)
                else: self.fail('bootstrap client pause not reached')
                pid=self.run_cmd([DOCKER,'exec',self.name,'cat','/tmp/'+label+'.pid']).stdout.strip()
                self.assertRegex(pid,r'^[0-9]+$')
                self.run_cmd([DOCKER,'exec',self.name,'kill','-KILL',pid])
                self.assertNotEqual(self.finish(proc,label,mode)['returncode'],0)
                for _ in range(120):
                    if self.sql('postgres',f"SELECT count(*) FROM pg_stat_activity WHERE application_name='{label}'")=='0': break
                    time.sleep(.05)
                else: self.fail('bootstrap client disconnect not observed')
                if mode=='pause_before':
                    self.assertEqual(self.sql(self.db,"SELECT to_regnamespace('spine') IS NULL"),'t')
                    before='no spine schema'
                else:
                    before=self.ledger()
                    self.assertEqual(self.sql(self.db,"SELECT file_sha256 FROM spine.schema_migrations WHERE version='0001'"),digest)
                self.assertEqual(self.attempt()['returncode'],0)
                self.assertEqual(self.sql(self.db,"SELECT file_sha256 FROM spine.schema_migrations WHERE version='0001'"),digest)
                self.observe(**{mode:{'before_retry':before,'after_retry':self.ledger(),'killed_psql_pid':pid}})

    def test_gate_required(self):
        self.assertNotEqual(self.attempt(gate=False)['returncode'],0)
        self.assertEqual(self.sql(self.db,"SELECT to_regclass('spine.schema_migrations') IS NULL"),'t')


if __name__=='__main__': unittest.main(verbosity=2)
