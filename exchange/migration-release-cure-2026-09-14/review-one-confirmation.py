"""Independent fictional migration-runner boundary witnesses; no source changes."""
import importlib.util, os, pathlib, unittest
from unittest.mock import patch
here=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("migration_maker_witness",here/"test_release.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
class ReviewBoundary(m.ReleaseTests):
 def test_review_cr_comment_boundary(self):
  source=m.FIXTURE.replace("INSERT INTO spine.probe_effects VALUES (1);", "INSERT INTO spine.probe_effects VALUES (1);\n-- ordinary comment\rCOMMIT; BEGIN;\nSELECT missing_review_boundary_function();")
  (self.directory/"0001_probe.sql").write_bytes(source.encode())
  result=self.attempt()
  remaining=self.sql(self.db,"SELECT to_regclass('spine.probe_effects') IS NOT NULL")
  ledger=self.ledger() if remaining=='t' else 'no schema'
  effects=self.sql(self.db,'SELECT count(*) FROM spine.probe_effects') if remaining=='t' else 'no effects'
  retry=self.attempt() if remaining=='t' else None
  self.observe(result=result,committed_effect_survives=remaining,ledger=ledger,effect_count=effects,retry=retry,source=source)
  self.assertNotEqual(result['returncode'],0)
  self.assertEqual(remaining,'f','unsupported transaction boundary must refuse before effects can commit')
 def test_review_empty_ledger(self):
  self.sql(self.db,"CREATE SCHEMA spine; CREATE TABLE spine.schema_migrations (version text PRIMARY KEY,file_sha256 text NOT NULL, applied_at timestamptz NOT NULL DEFAULT now())")
  result=self.attempt()
  self.observe(result=result)
  self.assertNotEqual(result['returncode'],0)
  self.assertIn('existing empty ledger',result['stderr'])
  self.assertEqual(self.sql(self.db,"SELECT to_regclass('spine.probe_effects') IS NULL"),'t')
 def test_review_missing_ledger(self):
  self.sql(self.db,'CREATE SCHEMA spine')
  result=self.attempt()
  self.observe(result=result)
  self.assertNotEqual(result['returncode'],0)
  self.assertIn('spine exists without its ledger',result['stderr'])
  self.assertEqual(self.sql(self.db,"SELECT to_regclass('spine.probe_effects') IS NULL"),'t')
 def test_review_wrong_self_record(self):
  self.append(2).write_text("BEGIN; CREATE TABLE spine.wrong_record_effect(id int); INSERT INTO spine.schema_migrations (version,file_sha256) VALUES ('0003','"+m.PLACEHOLDER+"'); COMMIT;")
  result=self.attempt()
  self.observe(result=result)
  self.assertNotEqual(result['returncode'],0)
  self.assertEqual(self.sql(self.db,"SELECT to_regclass('spine.wrong_record_effect') IS NULL"),'t')
  self.assertEqual(len(self.ledger().splitlines()),1)
 def test_review_reset_string_mode(self):
  self.sql('postgres',"ALTER DATABASE "+self.db+" SET standard_conforming_strings=off")
  source=m.FIXTURE.replace("INSERT INTO spine.probe_effects VALUES (1);", "INSERT INTO spine.probe_effects VALUES (1);\nRESET ALL;\nSELECT 'first\\' || '; COMMIT; BEGIN; --';\nSELECT missing_review_reset_function();")
  (self.directory/"0001_probe.sql").write_bytes(source.encode())
  result=self.attempt()
  remaining=self.sql(self.db,"SELECT to_regclass('spine.probe_effects') IS NOT NULL")
  ledger=self.ledger() if remaining=='t' else 'no schema'
  effects=self.sql(self.db,'SELECT count(*) FROM spine.probe_effects') if remaining=='t' else 'no effects'
  retry=self.attempt() if remaining=='t' else None
  self.observe(result=result,committed_effect_survives=remaining,ledger=ledger,effect_count=effects,retry=retry,source=source)
  self.assertNotEqual(result['returncode'],0)
  self.assertEqual(remaining,'f','reset parsing mode must not allow an undetected internal COMMIT')
 def test_review_encoding(self):
  source=m.FIXTURE.replace("INSERT INTO spine.probe_effects VALUES (1);", "INSERT INTO spine.probe_effects VALUES (1);\nSET client_encoding='LATIN1';\nCREATE TABLE spine.encoding_probe(value text);\nINSERT INTO spine.encoding_probe VALUES ('café');")
  (self.directory/"0001_probe.sql").write_bytes(source.encode())
  result=self.attempt()
  value=self.sql(self.db,'SELECT value FROM spine.encoding_probe') if result['returncode']==0 else 'REFUSED'
  self.observe(result=result,stored_value=value,expected_value='café',source=source)
  self.assertTrue(result['returncode']!=0 or value=='café','accepted UTF-8 source must not silently store different text')
 def test_review_ambient_encoding(self):
  self.sql('postgres',"ALTER DATABASE "+self.db+" SET client_encoding='LATIN1'")
  source=m.FIXTURE.replace("INSERT INTO spine.probe_effects VALUES (1);", "INSERT INTO spine.probe_effects VALUES (1);\nCREATE TABLE spine.encoding_probe(value text);\nINSERT INTO spine.encoding_probe VALUES ('café');")
  (self.directory/"0001_probe.sql").write_bytes(source.encode())
  result=self.attempt()
  # Use a fresh connection and explicit UTF8 result encoding for the observation.
  value=self.sql(self.db,"SET client_encoding='UTF8'; SELECT value FROM spine.encoding_probe") if result['returncode']==0 else 'REFUSED'
  self.observe(result=result,stored_value=value,expected_value='café',source=source)
  self.assertTrue(result['returncode']!=0 or value=='café','ambient client encoding must not silently change UTF-8 migration text')
 def test_review_connection_failure(self):
  # A missing fictional database is a real psql connection failure.
  old=self.db; self.db='absent_review_'+old
  result=self.attempt(); self.db=old
  self.observe(result=result)
  self.assertNotEqual(result['returncode'],0)
  self.assertNotIn('migrate: verified',result['stdout'])
if __name__=='__main__':
 names=['test_review_cr_comment_boundary','test_review_reset_string_mode','test_review_ambient_encoding']
 result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(ReviewBoundary(n) for n in names))
 raise SystemExit(0 if result.wasSuccessful() else 1)
