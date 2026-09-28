"""Exercise unchanged migration scanners on explicit scratch input variants.
No SQL is executed; no repository source or guard implementation is changed.
"""
from pathlib import Path
import argparse,hashlib,importlib,io,json,os,subprocess,sys,unittest
p=argparse.ArgumentParser();p.add_argument('--repo',required=True);p.add_argument('--head',required=True);p.add_argument('--output',required=True);a=p.parse_args()
w=Path(a.repo);out=Path(a.output);out.mkdir(exist_ok=False)
sys.dont_write_bytecode=True
assert subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()==a.head
assert not subprocess.check_output(['git','-C',str(w),'status','--porcelain'],text=True).strip()
sys.path.insert(0,str(w));m=importlib.import_module('packages.spine.tests.test_migrations');original=m.MIGRATIONS
names=['test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING','test_no_silent_weakening_after_migration_zero','test_counting_tripwire_no_invisible_shapes']
source=w/'db/migrations/0126_stored_terminal_holds.sql';text=source.read_text();needle='ALTER TABLE spine.cards ENABLE ALWAYS TRIGGER card_hold_consistency;';assert text.count(needle)==1
cases=[('candidate_original',None,names,True),('missing_always_statement',text.replace(needle,'',1),[names[0]],False),('replica_downgrade',text.replace(needle,needle.replace('ALWAYS','REPLICA'),1),[names[1]],False),('forbidden_select_into',text+'\nSELECT 1 INTO spine.counterfactual_only;\n',[names[2]],False)]
results=[]
try:
 for label,variant,methods,expected in cases:
  if variant is None:m.MIGRATIONS=original
  else:
   directory=out/label;directory.mkdir();file=directory/source.name;file.write_text(variant)
   # Input substitution only: the selected guard body and all other corpus
   # paths remain the exact imported candidate bytes. This is not an oracle.
   m.MIGRATIONS=[file if p.name==source.name else p for p in original]
  stream=io.StringIO();suite=unittest.TestSuite(m.TestMigrationCorpus(n) for n in methods);result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
  (out/(label+'.log')).write_text(stream.getvalue())
  row={'case':label,'expected_success':expected,'actual_success':result.wasSuccessful(),'tests':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'methods':methods,'input_sha256':hashlib.sha256((text if variant is None else variant).encode()).hexdigest()};results.append(row)
  assert result.wasSuccessful()==expected,row
  assert not result.errors,row
  if not expected:assert len(result.failures)==1,row
finally:m.MIGRATIONS=original
assert not subprocess.check_output(['git','-C',str(w),'status','--porcelain'],text=True).strip()
report={'source':a.head,'cases':results,'limits':'Isolated static input counterfactuals only. Imported scanner implementations unchanged, input list explicitly substituted in this process and restored. No SQL, oracle, database guard, product source or repository edits.'}
(out/'result.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
