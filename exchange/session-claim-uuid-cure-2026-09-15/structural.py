"""Run the maintained lifecycle check against this one new test module only."""
from pathlib import Path
import ast
import hashlib
import json
import unittest

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
source=ROOT/'packages/spine/tests/test_suite_integrity.py'
subject=HERE/'files/packages/spine/tests/test_session_claim_uuid.py'
method='test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE'
tree=ast.parse(source.read_text())
node=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name==method)
class Subject:
    def glob(self,pattern):
        assert pattern=='test*.py'
        return [subject]
namespace={'ast':ast,'TESTS':Subject(),'_SUITE_GLOB':'test*.py'}
exec(compile(ast.Module(body=[node],type_ignores=[]),str(source),'exec'),namespace)
namespace[method](unittest.TestCase())
print(json.dumps({'maintained_checker':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
 'method':method,'subject':str(subject),'subject_sha256':hashlib.sha256(subject.read_bytes()).hexdigest(),
 'passed':True,'scope':'one unchanged maintained method, one explicit candidate subject; no repository scan or gate run'},indent=2))
