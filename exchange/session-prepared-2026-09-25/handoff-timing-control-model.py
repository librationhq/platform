*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Stdlib-only witness control-flow model. No project imports or SQL execution."""
import ast
import hashlib
import json
import subprocess
import types
import unittest

W='~/.codex/worktrees/platform-landing/Libration AI Platform'
TARGET='packages/spine/tests/test_governed_handoff.py'
METHOD='test_incomplete_recovery_closure_refuses_outer_commit_and_rolls_back_outcome'
VERSIONS={
    'original':('7568bc4f9d3380fd916adac6c18bdc92ff5892c3','def49e00990703b9e3ddee2f21b9409140243aa2e5055eab530de3c2eb294d7d'),
    'corrected':('d60e87e88f2f414c485edeb9d541c4aba7f7c896','a10051a6a48aa7510c5eb20d48b591170397113de171853b56b24eddbfb7a8e2'),
}

class ModeledSqlError(Exception):
    sqlstate='23514'
    diag=types.SimpleNamespace(constraint_name='eh_recovery_consistency')

class Transaction:
    def __init__(self,case):self.case=case
    def __enter__(self):
        self.case.inside=True
        return self
    def __exit__(self,typ,value,traceback):
        self.case.inside=False
        self.case.written=False
        if typ is not None:return False
        if self.case.mode=='deferred':raise ModeledSqlError('synthetic outer-commit refusal')
        return False

class ModelCase(unittest.TestCase):
    def __init__(self,mode):
        super().__init__()
        self.mode=mode
        self.inside=False
        self.written=False
        self.conn=types.SimpleNamespace(transaction=lambda:Transaction(self))
    def _prepared_claim(self):return ('episode','card','attempt',{}, {})
    def _receipt_model(self,*args):return {'synthetic':'receipt-model-only'}
    def _execution_uncertain(self,*args):pass
    def _known(self,*args):
        if self.mode=='early_write':raise ModeledSqlError('synthetic immediate write refusal')
        self.written=True
    def _facts(self,*args):
        if self.inside and self.written:
            if self.mode=='early_read':raise ModeledSqlError('synthetic immediate fact-read refusal')
            return [{'operation':'outcome_observed'}]
        return [{'operation':'prior-model-state'}]
    def _row(self,*args):return {'receipt_snapshot':None}

results=[]
for version,(ref,digest) in VERSIONS.items():
    source=subprocess.check_output(['git','-C',W,'show',ref+':'+TARGET])
    assert hashlib.sha256(source).hexdigest()==digest
    cls=next(n for n in ast.parse(source).body if isinstance(n,ast.ClassDef) and n.name=='GovernedHandoffCutBHistory')
    method=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name==METHOD)
    isolated=ast.Module(body=[method],type_ignores=[])
    namespace={'psycopg':types.SimpleNamespace(Error=ModeledSqlError)}
    exec(compile(isolated,'exact-witness-method-from-'+ref,'exec'),namespace)
    for mode in ['early_write','early_read','deferred','no_refusal']:
        case=ModelCase(mode)
        try:
            namespace[METHOD](case)
            accepted=True;detail=None
        except AssertionError as error:
            accepted=False;detail=str(error)
        expected=(mode=='deferred') or (version=='original' and mode in {'early_write','early_read'})
        row={'version':version,'mode':mode,'witness_accepts_model':accepted,'expected_control_flow':expected,'assertion':detail}
        results.append(row)
        assert accepted==expected,row
        assert not case.inside
print(json.dumps({'scope':'Eight exact-method synthetic control-flow invocations only; no actual database, product, fake receipt, or deferred SQL result','results':results},indent=2))
