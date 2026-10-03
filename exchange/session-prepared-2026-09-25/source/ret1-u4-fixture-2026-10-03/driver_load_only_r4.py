"""Exact R4 load-only entry. Source only; one separate dispatch is required."""
import hashlib
import json
from pathlib import Path
import sys

RUNNER_PATH='/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/source/ret1-u4-fixture-2026-10-03/legacy_seed_runner_r4.py'
RUNNER_SHA256='65338d9d5e38404b5b5c5db45bc03e51945a8259ac3c74449effd984a1023b07'

def pairs(items):
 result={}
 for key,value in items:
  if key in result:raise ValueError('RET1_DRIVER_ENTRY_REQUEST')
  result[key]=value
 return result

def run():
 try:
  if len(sys.argv)!=1:raise ValueError('RET1_DRIVER_ENTRY_ARGUMENTS')
  path=Path(RUNNER_PATH)
  if any(p.is_symlink() for p in (path,*path.parents)) or not path.is_file() or path.resolve(strict=True)!=path:raise ValueError('RET1_DRIVER_ENTRY_PATH')
  data=path.read_bytes()
  if hashlib.sha256(data).hexdigest()!=RUNNER_SHA256:raise ValueError('RET1_DRIVER_ENTRY_DRIFT')
  request=json.load(sys.stdin,object_pairs_hook=pairs)
  namespace={'__name__':'_ret1_driver_loader_r4','__file__':str(path),
   '__ret1_authenticated_source_sha256__':RUNNER_SHA256}
  exec(compile(data,str(path),'exec',dont_inherit=True),namespace)
  # The fixed named callable has no full-main fallback or connection selector.
  return namespace['load_only'](request)
 except BaseException:
  print(json.dumps({'version':1,'status':'DRIVER_LOAD_FAILED','code':'RET1_DRIVER_ENTRY_FAILURE'}));return 1

if __name__=='__main__':raise SystemExit(run())
