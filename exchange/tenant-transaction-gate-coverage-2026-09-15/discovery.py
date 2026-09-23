"""No Docker: demonstrate normal discovery without private harness variables."""
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import unittest

sys.dont_write_bytecode = True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
for key in ('SUBJECT_PATH','TEST_DSN'):
    os.environ.pop(key,None)
prior=ROOT/'exchange/tenant-transaction-foundation-2026-09-15/files/packages/spine/tests/test_tenant_transaction.py'
probe=importlib.util.spec_from_file_location('prior_packet_test',prior)
module=importlib.util.module_from_spec(probe)
sys.modules[probe.name]=module
try:
    probe.loader.exec_module(module)
except KeyError as exc:
    prior_result={'import_succeeded':False,'exception':'KeyError','key':str(exc)}
else:
    prior_result={'import_succeeded':True}
source=HERE/'files/packages/spine/tests/test_tenant_transaction.py'
loader=unittest.TestLoader()
suite=loader.discover(str(source.parent),pattern=source.name)
def flatten(suite):
    for value in suite:
        if isinstance(value,unittest.TestSuite): yield from flatten(value)
        else: yield value
cases=list(flatten(suite))
original_methods=sorted(n.name for n in ast.walk(ast.parse(prior.read_text()))
                        if isinstance(n,ast.FunctionDef) and n.name.startswith('test_'))
actual_methods=sorted(t._testMethodName for t in cases)
record={'private_harness_variables_absent':all(k not in os.environ for k in ('SUBJECT_PATH','TEST_DSN')),
        'prior_packet_import':prior_result,'ordinary_discovery_errors':loader.errors,
        'discovered':[t.id() for t in cases], 'count':len(cases),
        'same_29_method_names':actual_methods==original_methods,
        'unique_methods':len({t.id() for t in cases})==len(cases),
        'new_source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'prior_test_sha256':hashlib.sha256(prior.read_bytes()).hexdigest(),
        'scope':'ordinary unittest discovery only; no database started'}
print(json.dumps(record,indent=2))
assert record['private_harness_variables_absent'] and not loader.errors
assert record['same_29_method_names'] and record['unique_methods'] and len(cases)==29
