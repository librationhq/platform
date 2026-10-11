"""R4 host-transport witness (maker 4934). It stops before the first baseline.

Run it with the launcher's literal environment:
  env -i PATH=/usr/bin:/bin LANG=C LC_ALL=C /opt/homebrew/bin/python3 -I -S -B \
    transport_witness.py BACKEND SCRATCH EXPECTED_CODE
BACKEND is R4 for the green run, or a sabotaged scratch copy for the red run.
SCRATCH must not exist and must lie outside this repository. The committed
CONFIG.json and its PREPARED_PENDING_DOOR admissions are only read, never written.
The accepting copies are derived into SCRATCH alone, and each names the committed
pending admission as its review_ref. Neither the witness nor this file is a door.

The run goes through R4's own start(): the volume, init, the network, the server,
readiness, the Ports assertion and the host connection. The first BASELINE_
command is refused before it fires, so R4's failure path runs its own stop().
The witness then proves that all four exact names are absent. No baseline,
preinstall, R2 or postcheck runs.
"""
import hashlib,json,sys,types,uuid
from pathlib import Path
HERE=Path(__file__).resolve().parent

def save(path,value):
    data=json.dumps(value,sort_keys=True,indent=2).encode()+b'\n';path.write_bytes(data)
    return {'path':str(path),'sha256':hashlib.sha256(data).hexdigest()}

def main(backend_path,scratch,expected):
    backend_path=Path(backend_path);scratch=Path(scratch)
    if not scratch.is_absolute() or scratch.exists() or HERE.parents[1] in scratch.parents:raise SystemExit('WITNESS_SCRATCH')
    scratch.mkdir(mode=0o700)
    source=backend_path.read_bytes();source_sha=hashlib.sha256(source).hexdigest()
    config=json.loads((HERE/'CONFIG.json').read_bytes())
    for name in ('backend_qualification','installer_qualification'):
        committed=Path(config[name]['path']);admission=json.loads(committed.read_bytes())
        if admission['verdict']!='PREPARED_PENDING_DOOR':raise SystemExit('WITNESS_COMMITTED_ADMISSION_NOT_PENDING')
        admission.update(verdict='SOURCE_READY_FOR_NATIVE_QUALIFICATION',review_ref=config[name])
        if name=='backend_qualification':admission['source_sha256']=source_sha
        config[name]=save(scratch/('SCRATCH-'+committed.name),admission)
    config.update(instance_id=str(uuid.uuid4()),output_dir=str(scratch/'output'))
    config_ref=save(scratch/'SCRATCH-CONFIG.json',config)
    module=types.ModuleType('_ret1_transport_witness_backend');module.__file__=str(backend_path);module.__package__=''
    exec(compile(source,str(backend_path),'exec',dont_inherit=True),module.__dict__)
    owner=module.OwnedBackend(config_path=config_ref['path'],config_sha256=config_ref['sha256'],
                              worker=config['worker'],source_sha256=source_sha)
    real=owner._run
    def run(*args,**kw):
        phase=kw.get('phase','DOCKER')
        if phase.startswith('BASELINE_'):raise module.BackendFailure('RET1_WITNESS_STOP_BEFORE_FIRST_BASELINE')
        result=real(*args,**kw)
        if phase=='HOST_PORTS':   # the request, beside the effective map R4 just read
            real('container','inspect',args[2],'--format','{{json .HostConfig.PortBindings}}',phase='WITNESS_REQUESTED_PORTS')
        return result
    owner._run=run
    code=None
    try:owner.start()
    except module.BackendFailure as error:code=str(error)
    absence=[]
    for kind,name in (('container',owner.name),('container',owner.name+'-init'),('volume',owner.volume),('network',owner.network)):
        try:owner._absent(kind,name);absence.append([kind,name,'ABSENT'])
        except BaseException as error:absence.append([kind,name,type(error).__name__+':'+str(error)])
    def stdout(phase):return [owner.capture_buffers[r['sequence']][0].decode().strip() for r in owner.native if r['phase']==phase]
    result={'backend_sha256':source_sha,'scratch_config':config_ref,'instance_id':owner.token,'worker':owner.worker,'port':owner.port,
            'code':code,'installation_phase':owner.installation_phase,'failure_history':owner.failure_history,
            'requested_ports':stdout('WITNESS_REQUESTED_PORTS'),'effective_ports':stdout('HOST_PORTS'),
            'host_identity':getattr(owner,'host_identity',None),
            'baseline_commands_fired':sum(r['phase'].startswith('BASELINE_') for r in owner.native),
            'native':[[r['sequence'],r['phase'],r['argv'][5:7] if r['argv'][0].endswith('/docker') else r['argv'][:4],r['outcome'],r['returncode']] for r in owner.native],
            'remaining_resources':owner.resources,'final_absence':absence}
    save(scratch/'WITNESS-RESULT.json',result);print(json.dumps(result,indent=1))
    clean=owner.resources==[] and all(a[2]=='ABSENT' for a in absence) and [f['phase'] for f in owner.failure_history]==['START']
    return 0 if code==expected and clean and result['baseline_commands_fired']==0 else 1

if __name__=='__main__':raise SystemExit(main(*sys.argv[1:4]))
