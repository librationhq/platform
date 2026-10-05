"""Owned FD process restart and PostgreSQL image source. All native acts UNRUN.

The exact executable, startup closure, private connection inputs, database
ownership and bounds need independent admission before these methods may run.
No ambient libpq configuration or automatic retry/forced retirement is used.
"""
from __future__ import annotations
import dataclasses
import hashlib
import json
import os
import signal
import stat
import subprocess
import time
from pathlib import Path
from uuid import uuid4
from .contracts import ApparatusFailure, FilePin, WAIT, JOIN, POLL
from .native_records import fixed_file, encoded

def checked(pin):
    path = Path(pin.path)
    st = path.lstat()
    if (not stat.S_ISREG(st.st_mode) or st.st_uid != os.getuid()
            or st.st_nlink != 1):
        raise ApparatusFailure("recovery source/input is not a real owned regular file")
    raw = path.read_bytes()
    if (len(raw),hashlib.sha256(raw).hexdigest()) != (pin.size,pin.digest):
        raise ApparatusFailure("recovery source/input pin differs")
    return raw

def pin_row(pin):
    return {"path":str(pin.path),"size":pin.size,"digest":pin.digest}

def private_parent(path):
    path = Path(path)
    st = path.lstat()
    if (not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid()
            or stat.S_IMODE(st.st_mode) != 0o700):
        raise ApparatusFailure("recovery parent is not real owner0700")
    return path

def empty_stream(path):
    fd = os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    return os.fdopen(fd,"wb")

class NativeCommand:
    """One retained Popen and complete owner-only streams; no kill fallback."""
    def __init__(self, records, executable, argv, env, cwd, bound):
        checked(executable)
        private_parent(cwd)
        if type(bound) not in (int,float) or bound <= 0:
            raise ApparatusFailure("independently registered native bound absent")
        self.records, self.bound = records, bound
        self.home = records.home
        stem = "process-" + uuid4().hex
        self.out_path, self.err_path = self.home/(stem+".stdout"),self.home/(stem+".stderr")
        self.out,self.err = empty_stream(self.out_path),empty_stream(self.err_path)
        self.handle = None
        self.quarantined = False
        # Prelaunch is exclusive and inspected before Popen. No credential
        # values/DSN are duplicated into command records.
        self.prelaunch = fixed_file(self.home/(stem+".prelaunch.json"),
            encoded({"executable":pin_row(executable),"argv":argv,
                "env_keys":sorted(env),"cwd":str(cwd),"bound":bound}))
        checked(self.prelaunch)
        self.started_ns = time.monotonic_ns()
        try:
            self.handle = subprocess.Popen([str(executable.path),*argv],
                env=dict(env),cwd=cwd,stdin=subprocess.DEVNULL,
                stdout=self.out,stderr=self.err,close_fds=True)
        except BaseException:
            self.out.close(); self.err.close()
            raise

    def wait(self):
        try:
            code = self.handle.wait(timeout=self.bound)
        except BaseException:
            self.quarantined = True
            # Retain actual handle and open streams. No automatic TERM/KILL,
            # resource cleanup, close-as-terminal or successor attempt.
            raise
        for stream in (self.out,self.err):
            stream.flush(); os.fsync(stream.fileno()); stream.close()
        ended = time.monotonic_ns()
        pins = []
        for path in (self.out_path,self.err_path):
            st = path.lstat()
            if (not stat.S_ISREG(st.st_mode) or st.st_nlink!=1
                    or stat.S_IMODE(st.st_mode)!=0o600):
                raise ApparatusFailure("native terminal stream custody differs")
            raw = path.read_bytes()
            pins.append(FilePin(path,len(raw),hashlib.sha256(raw).hexdigest()))
        self.stream_pins = tuple(pins)
        event = self.records.actual("subprocess.Popen.wait",
            {"prelaunch":pin_row(self.prelaunch),"pid":self.handle.pid},
            {"returncode":code,"reaped":self.handle.returncode is not None,
             "elapsed_ns":ended-self.started_ns,
             "streams":[pin_row(p) for p in pins]})
        if code != 0:
            raise ApparatusFailure("original recovery child exited nonzero; streams retained")
        return event

@dataclasses.dataclass(frozen=True)
class DatabaseImageSpec:
    dump_pin: FilePin
    restore_pin: FilePin
    env: dict
    database_name: str
    database_oid: int
    server_identifier: str
    admission_pin: FilePin
    bound: float

    def for_fixture(self, fixture):
        return OwnedDatabaseImage(
            fixture,dump_pin=self.dump_pin,restore_pin=self.restore_pin,
            env=self.env,database_name=self.database_name,database_oid=self.database_oid,
            server_identifier=self.server_identifier,admission_pin=self.admission_pin,bound=self.bound)

class OwnedDatabaseImage:
    """Real pg_dump/pg_restore against one independently owned dedicated DB.

    A custom archive covers the whole dedicated database, including unchanged
    ownership/ACLs; globals/roles live outside this snapshot. External generation
    files and process keys are never included. Restore uses the existing database,
    one transaction and original owners/ACLs. Never DROP DATABASE or adopt a DB.
    """
    def __init__(self, fixture, *, dump_pin, restore_pin, env, database_name,
                 database_oid, server_identifier, admission_pin, bound):
        self.f = fixture
        self.dump_pin,self.restore_pin = dump_pin,restore_pin
        self.env,self.name = dict(env),database_name
        self.oid,self.server = database_oid,str(server_identifier)
        self.admission_pin,self.bound = admission_pin,bound
        self.commands = []
        admission = json.loads(checked(admission_pin))
        if (admission.get("database_name")!=self.name
                or admission.get("database_oid")!=self.oid
                or str(admission.get("server_identifier"))!=self.server
                or admission.get("purpose")!="fd1c-owned-dedicated-fixture"):
            raise ApparatusFailure("actual installer ownership receipt differs")
        # Operator supplies finite libpq transport/auth explicitly. Do not fall
        # back to .pgpass, service files, ambient PGPASSWORD or default sockets.
        if set(self.env) != {"PATH","LC_ALL","PGHOST","PGPORT","PGDATABASE",
                             "PGUSER","PGPASSFILE","PGSSLMODE","PGSSLROOTCERT"}:
            raise ApparatusFailure("exact admitted libpq environment absent")
        if self.env["PGDATABASE"] != self.name:
            raise ApparatusFailure("dump target and admitted database differ")

    def _identity(self):
        self.f.server.quiesce_workers()
        for conn in self.f.runtime.owned_connections:
            if not conn.actual.closed and conn.info.transaction_status.name!="IDLE":
                raise ApparatusFailure("owned native connection is not quiescent")
        row = self.f.owner.execute(
            "SELECT current_database(),d.oid,c.system_identifier::text "
            "FROM pg_database d CROSS JOIN pg_control_system() c "
            "WHERE d.datname=current_database()").fetchone()
        if row!=(self.name,self.oid,self.server):
            raise ApparatusFailure("actual PostgreSQL fixture identity changed")
        # This image is not permitted to contain unrelated tenants.
        tenants = self.f.owner.execute("SELECT tenant_id::text FROM spine.tenants").fetchall()
        if tenants!=[(self.f.tenant_id,)]:
            raise ApparatusFailure("database is not the exclusive fictional schedule")
        return row

    def capture(self, records):
        if records is not self.f.records:
            raise ApparatusFailure("snapshot custody owner differs")
        identity = self._identity()
        # pg_dump --file requires an absent exclusive destination. Let stdout
        # carry the archive instead, preserving owner0600 from NativeCommand.
        command = NativeCommand(records,self.dump_pin,
            ["--format=custom","--no-password"],self.env,records.home,self.bound)
        self.commands.append(command)
        event = command.wait()
        archive = command.stream_pins[0]
        if archive.size<=0:
            raise ApparatusFailure("actual custom database image empty")
        token = {"path":str(archive.path),"size":archive.size,"digest":archive.digest,
                 "database_identity":list(identity),"source_event":event}
        return token,event

    def restore(self, token, records):
        if records is not self.f.records or token.get("database_identity")!=list(self._identity()):
            raise ApparatusFailure("restore image/fixture ownership differs")
        pin = FilePin(Path(token["path"]),token["size"],token["digest"])
        raw = checked(pin)
        if not raw.startswith(b"PGDMP"):
            raise ApparatusFailure("captured image is not a native custom archive")
        # Admission of restore is separate from source authorship. This cleans
        # only objects named by our complete dedicated image; original role ACLs
        # and owners must exist and remain independently verified afterward.
        command = NativeCommand(records,self.restore_pin,
            ["--clean","--if-exists","--exit-on-error","--single-transaction",
             "--no-password","--dbname",self.name,str(pin.path)],
            self.env,records.home,self.bound)
        self.commands.append(command)
        event = command.wait()
        self._identity()
        return event

class FreshProcessHost:
    """Actual fresh normal FD interpreter for the two existing restart cases.

    The mounted child's web/default-drain paths share its actual AUTHORITY. The
    stopped parent's object remains observation-only; it must not do lifecycle
    mutation after this transfer. Restore/key/barrier cases use their fresh
    in-process fixtures separately. No remote fake Authority is manufactured.
    """
    def __init__(self, *, python_pin, bootstrap_pin, closure_pins, package_root,
                 runtime_paths, env, connections, role_names, admission_pin):
        self.python_pin,self.bootstrap_pin = python_pin,bootstrap_pin
        self.closure = tuple(closure_pins)
        self.package_root,self.runtime_paths = str(package_root),tuple(runtime_paths)
        if set(env)!={"PATH","LC_ALL","TMPDIR"}:
            raise ApparatusFailure("fresh process requires exact supplied environment")
        self.env = dict(env)
        self.connections,self.role_names = dict(connections),dict(role_names)
        self.admission_pin = admission_pin
        self.child = None
        self.ready_pin = None
        self.terminal = False

    def child_live(self):
        return self.child is not None and self.child.handle.poll() is None

    def restart_normal_server(self, fixture, records):
        if self.child is not None:
            raise ApparatusFailure("a fresh process was already used in this schedule")
        if fixture.schedule not in {"ordinary-restart","response-loss"}:
            raise ApparatusFailure("cross-process lifecycle interface not selected")
        admission=json.loads(checked(self.admission_pin))
        from .contracts import BASIS
        if (admission.get("purpose")!="fd1c-fresh-normal-startup"
                or admission.get("source_basis")!=BASIS
                or admission.get("source_pins")!=[pin_row(p) for p in self.closure]
                or admission.get("runtime_paths")!=list(self.runtime_paths)):
            raise ApparatusFailure("purpose-specific actual startup admission differs")
        for pin in (self.python_pin,self.bootstrap_pin,*self.closure):
            checked(pin)
        required={str(fixture.server.module.__file__),
            str(fixture.api.__file__),str(fixture.damper.__file__),
            str(fixture.server.front.__file__),str(self.bootstrap_pin.path)}
        if not required <= {str(p.path) for p in self.closure}:
            raise ApparatusFailure("actual fresh FD app/Authority/bootstrap source absent from closure")
        fixture.server.quiesce_workers()
        fixture.authority.stop_and_wait()
        fixture.server.stop()
        generation=fixture.generation()
        if len(fixture.signing_keys)!=1:
            raise ApparatusFailure("restart key-ring overlap requires a separate actual adapter")
        key_id=fixture.authority._key_id
        child_home=records.home/("fresh-app-"+uuid4().hex)
        child_home.mkdir(mode=0o700)
        ready=child_home/"READY.json"
        config = {
            "product_root":str(fixture.server.module.__file__).rsplit("/packages/",1)[0],
            "witness_package":self.package_root,"runtime_paths":list(self.runtime_paths),
            "source_pins":[pin_row(p) for p in self.closure],
            "tenant":fixture.tenant_id,"generation":generation,
            "generation_file":str(fixture.generation_file),
            "profile":dataclasses.asdict(fixture.runtime.owners.profile),
            "key_id":key_id,"signing_key":fixture.signing_keys[key_id].hex(),
            "connections":self.connections,"role_names":self.role_names,
            "origin":fixture.origin,"expected_help":list(fixture.expected_help),
            "certificate":str(fixture.server.cert_path),"key":str(fixture.server.key_path),
            "host":fixture.server.host,"port":fixture.server.port,
            "capture_home":str(child_home),"ready_file":str(ready),
        }
        config_pin=fixed_file(child_home/"CONFIG.json",encoded(config))
        checked(config_pin)
        # Actual app _dsn reads this explicitly supplied private value. Nothing
        # is inherited from the parent process or ambient configuration.
        env=dict(self.env)
        env["SPINE_DATABASE_URL"]=self.connections["application"]
        self.child=NativeCommand(records,self.python_pin,
            ["-I","-S","-B",str(self.bootstrap_pin.path),str(config_pin.path),
             config_pin.digest],env,child_home,JOIN)
        deadline=time.monotonic()+WAIT
        while not ready.exists():
            if self.child.handle.poll() is not None:
                self.child.wait()
                raise ApparatusFailure("fresh app exited without earned readiness")
            if time.monotonic()>=deadline:
                self.child.quarantined=True
                raise ApparatusFailure("fresh app readiness bound expired; retain live handle")
            time.sleep(POLL)
        st=ready.lstat()
        if (not stat.S_ISREG(st.st_mode) or st.st_uid!=os.getuid()
                or stat.S_IMODE(st.st_mode)!=0o600 or st.st_nlink!=1):
            raise ApparatusFailure("fresh child readiness custody differs")
        raw=ready.read_bytes()
        self.ready_pin=FilePin(ready,len(raw),hashlib.sha256(raw).hexdigest())
        observed=json.loads(raw)
        if (observed["pid"]!=self.child.handle.pid or observed["generation"]!=generation
                or observed["key_id"]!=key_id or not observed["same_authority"]
                or observed["source_pins"]!=config["source_pins"]
                or self.child.handle.poll() is not None):
            raise ApparatusFailure("actual fresh app source/Authority/generation join differs")
        fixture.runtime.process_transfer=True
        return records.actual("fresh-normal-app-ready",
            {"prelaunch":pin_row(self.child.prelaunch)},
            {"pid":self.child.handle.pid,"ready":pin_row(self.ready_pin),
             "generation":generation,"same_child_authority":True,
             "parent_lifecycle_mutation_forbidden":True})

    def stop_child(self, records):
        if self.child is None:
            raise ApparatusFailure("owned fresh child handle absent")
        if self.child_live():
            # SIGTERM is the actual uvicorn graceful-exit route. No forced kill.
            self.child.handle.send_signal(signal.SIGTERM)
        result=self.child.wait()
        self.terminal=True
        return result
