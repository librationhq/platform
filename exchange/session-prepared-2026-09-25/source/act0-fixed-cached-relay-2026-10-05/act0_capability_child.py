"""Pinned no-site entry for one PR306 stage. No operation is authorized by this file."""
import hashlib
import json
import os
from pathlib import Path
import stat
import sys


def read_file(value):
    p=Path(value);directory=None;leaf=None
    if not p.is_absolute() or str(p)!=value or '..'in p.parts or len(p.parts)<2:raise ValueError('SOURCE_PATH')
    try:
        directory=os.open('/',os.O_RDONLY|os.O_DIRECTORY)
        for part in p.parts[1:-1]:
            nxt=os.open(part,os.O_RDONLY|os.O_DIRECTORY|getattr(os,'O_NOFOLLOW',0),dir_fd=directory)
            os.close(directory);directory=nxt
        leaf=os.open(p.parts[-1],os.O_RDONLY|getattr(os,'O_NOFOLLOW',0),dir_fd=directory)
        st=os.fstat(leaf)
        if not stat.S_ISREG(st.st_mode):raise ValueError('SOURCE_TYPE')
        with os.fdopen(leaf,'rb')as f:leaf=None;return f.read()
    finally:
        if leaf is not None:os.close(leaf)
        if directory is not None:os.close(directory)


def pin(r):
    if type(r)is not dict or set(r)!={'path','bytes','sha256'}or type(r['bytes'])is not int:raise ValueError('SOURCE_REF')
    b=read_file(r['path'])
    if len(b)!=r['bytes']or hashlib.sha256(b).hexdigest()!=r['sha256']:raise ValueError('SOURCE_PIN')
    return b


def pairs(items):
    result={}
    for k,v in items:
        if k in result:raise ValueError('DUPLICATE')
        result[k]=v
    return result


def main():
    if not(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise ValueError('RUNTIME_FLAGS')
    if len(sys.argv)!=4:raise ValueError('INVOCATION_ARGUMENTS')
    raw=pin({'path':sys.argv[1],'bytes':int(sys.argv[2]),'sha256':sys.argv[3]})
    d=json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('NONFINITE')))
    if type(d)is not dict or set(d)!={'config','bootstrap','launcher'}:raise ValueError('INVOCATION_SCHEMA')
    launch=d['launcher']
    if type(launch)is not dict or set(launch)!={'subject_root','import_directories','environment','runtime'}:raise ValueError('LAUNCHER_SCHEMA')
    if launch['runtime']['path']!=sys.executable:raise ValueError('RUNTIME_LOCATION')
    pin(launch['runtime'])
    expected=launch['environment']
    if type(expected)is not dict or set(expected)!={'PATH','LC_ALL','TMPDIR'}or expected['LC_ALL']!='C':raise ValueError('ENV_SCHEMA')
    if any(os.environ.get(k)!=v for k,v in expected.items())or set(os.environ)-set(expected)-{'__CF_USER_TEXT_ENCODING'}:raise ValueError('ENV_MISMATCH')
    # The known platform key's value is neither opened nor serialized.
    for r in d['config']['source_pins']:pin(r)
    root=Path(launch['subject_root'])
    required={'act0_admission.py','act0_relay.py','act0_capability.py','act0_capability_child.py','act0_operation_plan.py','act0_relay_child.pl'}
    if d['config']['purpose']=='BYTE_CAPABILITY':required.add('act0_control_peer.pl')
    rows={r['path']:r for r in d['config']['source_pins']}
    if not {str(root/name)for name in required}<=set(rows):raise ValueError('SUBJECT_CLOSURE')
    dirs=launch['import_directories']
    if type(dirs)is not list or not dirs or dirs[0]!=str(root)or len(set(dirs))!=len(dirs):raise ValueError('IMPORT_ROOTS')
    for value in dirs:
        # No discovery/site processing: these exact ordinary roots require separate admission.
        if type(value)is not str or not Path(value).is_absolute():raise ValueError('IMPORT_ROOT')
    if any(n in sys.modules for n in ('act0_admission','act0_relay','act0_capability','act0_runner','psycopg')):raise ValueError('PRELOADED_SUBJECT')
    sys.path[:0]=dirs
    import act0_capability
    if read_file(act0_capability.__file__)!=pin(rows[str(root/'act0_capability.py')]):raise ValueError('IMPORTED_SUBJECT')
    admission=json.loads(pin(d['bootstrap']),object_pairs_hook=pairs)
    from act0_admission import producer
    r={'path':sys.argv[1],'bytes':int(sys.argv[2]),'sha256':sys.argv[3]}
    return act0_capability.run(d['config'],admission,read_file,producer(r,d,admission))

if __name__=='__main__':raise SystemExit(main())
