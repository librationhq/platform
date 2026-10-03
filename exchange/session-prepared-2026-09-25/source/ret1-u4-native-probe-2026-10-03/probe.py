"""Prepared one-shot native-library probe. Run only under a separate dispatch."""
from datetime import datetime,timezone
import hashlib,json,os,re,subprocess,time
from pathlib import Path

IMAGE='sha256:be00fbbf7442f37197c6ae60ac62ba55782987850b884fc4190c2af98be030bd'
TASK=Path('/private/tmp/libration-ret1-u4-native-probe-20261003')
NAME='ret1-native-probe-7f5962a13b594a98af1cbe7cd675aeba'
LABEL='libration.ret1.native-probe=7f5962a1-3b59-4a98-af1c-be7cd675aeba'
SQL_SHA256='2373d7e0f06fa86506a55110f6397853ef1dc08da4826329fb89cb2c88285b1d'
SHELL='set -u\nstarted=0\nfinish() {\n primary=$?\n trap - EXIT\n shutdown=0\n if [ "$started" = 1 ]; then\n  /usr/local/bin/pg_ctl -D /var/lib/postgresql/18/docker -w -t 15 -m fast stop\n  shutdown=$?\n fi\n printf \'\\nPROBE_SHUTDOWN_EXIT=%s\\nPROBE_SERVER_LOG_BEGIN\\n\' "$shutdown"\n log_status=0\n if [ -f /tmp/server.log ]; then cat /tmp/server.log; log_status=$?; else log_status=1; fi\n printf \'\\nPROBE_SERVER_LOG_END\\nPROBE_LOG_EXIT=%s\\nPROBE_PRIMARY_EXIT=%s\\n\' "$log_status" "$primary"\n if [ "$primary" != 0 ]; then exit "$primary"; fi\n if [ "$shutdown" != 0 ]; then exit "$shutdown"; fi\n if [ "$log_status" != 0 ]; then exit "$log_status"; fi\n exit 0\n}\ntrap finish EXIT\n[ "$(id -u)" = 70 ] && [ "$(id -g)" = 70 ] || exit 70\n[ -O /var/lib/postgresql ] && [ -O /var/run/postgresql ] || exit 71\n[ ! -e /var/lib/postgresql/18/docker ] || exit 72\ncat > /tmp/probe.sql || exit 73\n/usr/local/bin/initdb -D /var/lib/postgresql/18/docker --username=postgres --encoding=UTF8 --locale=C --auth-local=trust --auth-host=reject\nstatus=$?; printf \'\\nPROBE_INITDB_EXIT=%s\\n\' "$status"\n[ "$status" = 0 ] || exit "$status"\n[ -O /var/lib/postgresql/18/docker ] && [ "$(cat /var/lib/postgresql/18/docker/PG_VERSION)" = 18 ] || exit 74\nforeign=$(find /var/lib/postgresql/18/docker -xdev \\( ! -user 70 -o ! -group 70 \\) -print)\nstatus=$?; [ "$status" = 0 ] || exit "$status"\n[ -z "$foreign" ] || exit 75\nstarted=1\n/usr/local/bin/pg_ctl -D /var/lib/postgresql/18/docker -l /tmp/server.log -w -t 20 -o \'-c listen_addresses= -c unix_socket_directories=/var/run/postgresql\' start\nstatus=$?; printf \'\\nPROBE_START_EXIT=%s\\n\' "$status"\n[ "$status" = 0 ] || exit "$status"\n/usr/local/bin/psql -X -h /var/run/postgresql -U postgres -d postgres -v ON_ERROR_STOP=1 -f /tmp/probe.sql\nstatus=$?; printf \'\\nPROBE_SQL_EXIT=%s\\n\' "$status"\nexit "$status"\n'
PREFIX=None
ENV=None
RECORDS=[]
BUFFERS={}
CUSTODY={'name':NAME,'label':LABEL,'identity':None,'state':'NOT_STARTED'}

class ProbeFailure(RuntimeError):pass

def utc():return datetime.now(timezone.utc).isoformat()

def write_new(path,data):
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'wb') as stream:
        stream.write(data);stream.flush();os.fsync(stream.fileno())

def run(args,*,timeout=30,input=None,creation=False):
    sequence=len(RECORDS);argv=PREFIX+tuple(args)
    row={'sequence':sequence,'argv':list(argv),'utc_start':utc(),'utc_end':None,
         'duration_seconds':None,'timeout_seconds':timeout,'returncode':None,
         'outcome':'NOT_STARTED','capture_outcome':'PENDING'}
    RECORDS.append(row)
    if creation:CUSTODY['state']='UNRESOLVED'
    write_new(TASK/f'{sequence:02d}.intent.json',json.dumps({'command':row,'custody':CUSTODY},indent=2).encode()+b'\n')
    begun=time.monotonic();stdout=b'';stderr=b'';result=None
    try:
        result=subprocess.run(argv,input=input,capture_output=True,timeout=timeout,env=dict(ENV))
        stdout=result.stdout;stderr=result.stderr
        row.update(outcome='EXITED',returncode=result.returncode,streams_complete=True)
    except subprocess.TimeoutExpired as error:
        stdout=error.stdout or b'';stderr=error.stderr or b''
        row.update(outcome='TIMEOUT',streams_complete=False)
    except BaseException as error:
        row.update(outcome='SPAWN_OR_COMMUNICATION_FAILURE',failure_type=type(error).__name__,streams_complete=False)
    row.update(utc_end=utc(),duration_seconds=time.monotonic()-begun)
    BUFFERS[sequence]=(stdout,stderr)
    if creation and result is not None and result.returncode==0:
        identity=stdout.decode('ascii',errors='replace').strip()
        if re.fullmatch('[0-9a-f]{64}',identity):CUSTODY.update(identity=identity,state='ACKNOWLEDGED')
        else:row['outcome']='INVALID_CREATION_ACK'
    row.update(stdout_bytes=len(stdout),stderr_bytes=len(stderr),
               stdout_sha256=hashlib.sha256(stdout).hexdigest(),stderr_sha256=hashlib.sha256(stderr).hexdigest())
    failures=[]
    for name,data in (('stdout',stdout),('stderr',stderr)):
        try:write_new(TASK/f'{sequence:02d}.{name}',data)
        except BaseException as error:failures.append({'part':name,'type':type(error).__name__})
    row['capture_outcome']='FAILED' if failures else 'SAVED';row['capture_failures']=failures
    try:write_new(TASK/f'{sequence:02d}.result.json',json.dumps(row,indent=2).encode()+b'\n')
    except BaseException as error:
        row['capture_outcome']='FAILED';failures.append({'part':'receipt','type':type(error).__name__})
    if failures:raise ProbeFailure('PROBE_CAPTURE_FAILURE')
    if row['outcome']!='EXITED':raise ProbeFailure('PROBE_'+row['outcome'])
    return result

def require_zero(result):
    if result.returncode!=0:raise ProbeFailure('PROBE_NATIVE_FAILURE')
    return result

def exact_listing():
    result=require_zero(run(('container','ls','-a','--no-trunc','--filter','name=^/'+NAME+'$', '--format','{{.ID}}')))
    lines=result.stdout.decode('ascii').splitlines()
    if len(lines)>1 or any(re.fullmatch('[0-9a-f]{64}',line) is None for line in lines):
        raise ProbeFailure('PROBE_CUSTODY_UNRESOLVED')
    return lines

def label(identity):
    result=require_zero(run(('container','inspect',identity,'--format','{{index .Config.Labels "libration.ret1.native-probe"}}')))
    if result.stdout.decode().strip()!=LABEL.split('=',1)[1]:raise ProbeFailure('PROBE_FOREIGN_CUSTODY')

def cleanup():
    if CUSTODY['state'] in ('NOT_STARTED','PROVED_ABSENT'):return
    if CUSTODY['identity'] is None:
        ids=exact_listing()
        if not ids:CUSTODY['state']='PROVED_ABSENT';return
        label(ids[0]);CUSTODY.update(identity=ids[0],state='RECONCILED')
    identity=CUSTODY['identity'];label(identity)
    # Native removal preserves forced-exit and cleanup evidence separately.
    require_zero(run(('container','rm','-f',identity),timeout=15))
    if exact_listing():raise ProbeFailure('PROBE_REMOVAL_UNPROVED')
    CUSTODY['state']='REMOVED'

def main():
    global PREFIX,ENV
    sql_path=Path(__file__).resolve().with_name('probe.sql')
    data=sql_path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=SQL_SHA256:raise ProbeFailure('PROBE_SQL_PIN')
    TASK.mkdir(mode=0o700)
    config=TASK/'docker-config';config.mkdir(mode=0o700)
    PREFIX=('/usr/local/bin/docker','--config',str(config),'--host','unix:///var/run/docker.sock')
    ENV={'PATH':'/usr/bin:/bin','LANG':'C','LC_ALL':'C','DOCKER_CONFIG':str(config)}
    failures=[];passed=False
    try:
        if exact_listing():raise ProbeFailure('PROBE_NAME_NOT_ABSENT')
        image=require_zero(run(('image','inspect',IMAGE,'--format','{{json .Id}} {{json .Architecture}} {{json .Os}} {{json .Config.User}} {{json .Config.Entrypoint}}')))
        expected='"'+IMAGE+'" "arm64" "linux" "70:70" ["/usr/local/bin/postgres"]'
        if image.stdout.decode().strip()!=expected:raise ProbeFailure('PROBE_IMAGE_IDENTITY')
        require_zero(run(('create','--pull','never','--name',NAME,'--label',LABEL,'--network','none',
         '--read-only','--cap-drop','ALL','--security-opt','no-new-privileges','--user','70:70','--workdir','/',
         '--tmpfs','/var/lib/postgresql:rw,nosuid,nodev,noexec,uid=70,gid=70,mode=0700',
         '--tmpfs','/var/run/postgresql:rw,nosuid,nodev,noexec,uid=70,gid=70,mode=0700',
         '--tmpfs','/tmp:rw,nosuid,nodev,noexec,uid=70,gid=70,mode=0700',
         '--entrypoint','/bin/sh','-i',IMAGE,'-c',SHELL),creation=True))
        identity=CUSTODY['identity'];label(identity)
        require_zero(run(('start','-a','-i',identity),input=data,timeout=120))
        state=require_zero(run(('container','inspect',identity,'--format','{{.State.ExitCode}} {{.State.Running}}')))
        if state.stdout.strip()!=b'0 false':raise ProbeFailure('PROBE_CONTAINER_EXIT')
        passed=True
    except BaseException as error:
        failures.append({'phase':'PROBE','type':type(error).__name__,
                         'code':str(error) if isinstance(error,ProbeFailure) else 'PROBE_SETUP_OR_CAPTURE_FAILURE'})
        # On an attached-client timeout, retain the exact live log if available.
        # Failure here is captured; it cannot become a success or a retry.
        if CUSTODY['identity'] is not None:
            try:
                label(CUSTODY['identity'])
                require_zero(run(('exec',CUSTODY['identity'],'/bin/sh','-c','cat /tmp/server.log'),timeout=15))
            except BaseException as log_error:failures.append({'phase':'LOG_RECOVERY','type':type(log_error).__name__})
    finally:
        try:cleanup()
        except BaseException as error:failures.append({'phase':'CLEANUP','type':type(error).__name__})
        result={'source_sql_sha256':SQL_SHA256,'image_id':IMAGE,'commands':RECORDS,
                'custody':CUSTODY,'failures':failures,'probe_native_pass':passed,
                'complete_pass':passed and not failures and CUSTODY['state']=='REMOVED',
                'product_or_fixture_acceptance':False}
        try:write_new(TASK/'RESULT.json',json.dumps(result,indent=2).encode()+b'\n')
        except BaseException:
            # Results and exact buffers remain in memory; no clean capture claim.
            result['result_capture_failed']=True
            return 2
    return 0 if result['complete_pass'] else 1

if __name__=='__main__':raise SystemExit(main())
