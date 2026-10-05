"""Fixed FD fresh-interpreter bootstrap; source only, never imported by reviewers.

The caller must separately qualify the complete normal-app eager closure.
Configuration is exclusively private; stdout/records never print DSNs or keys.
"""
from __future__ import annotations
import hashlib
import json
import os
import stat
import sys
import threading
import time
import importlib.util
from pathlib import Path

def read_owned(path, digest=None):
    path=Path(path)
    st=path.lstat()
    if (not stat.S_ISREG(st.st_mode) or st.st_uid!=os.getuid()
            or st.st_nlink!=1 or stat.S_IMODE(st.st_mode)!=0o600):
        raise RuntimeError("fresh-child private input custody differs")
    raw=path.read_bytes()
    if digest is not None and hashlib.sha256(raw).hexdigest()!=digest:
        raise RuntimeError("fresh-child private input pin differs")
    return raw

def main():
    if len(sys.argv)!=3 or not (sys.flags.isolated and sys.flags.no_site
                               and sys.flags.dont_write_bytecode):
        raise RuntimeError("exact isolated bootstrap invocation absent")
    config=json.loads(read_owned(sys.argv[1],sys.argv[2]))
    pins=config["source_pins"]
    for pin in pins:
        path=Path(pin["path"])
        st=path.lstat()
        if not stat.S_ISREG(st.st_mode) or st.st_nlink!=1:
            raise RuntimeError("fresh-child admitted source custody differs")
        raw=path.read_bytes()
        if (len(raw),hashlib.sha256(raw).hexdigest())!=(pin["size"],pin["digest"]):
            raise RuntimeError("fresh-child actual source pin changed")
    generation=json.loads(read_owned(config["generation_file"]))["generation_id"]
    if generation!=config["generation"]:
        raise RuntimeError("external generation changed before actual child admission")
    # Explicit qualified roots replace import lookup. -S excludes site/.pth
    # execution; every source/extension used by this closure needs admission.
    product=Path(config["product_root"])
    sys.path[:]=[str(product),*config["runtime_paths"]]
    package=Path(config["witness_package"])
    spec=importlib.util.spec_from_file_location("fd1c_owned_fixture",
        package/"__init__.py",submodule_search_locations=[str(package)])
    module=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=module
    spec.loader.exec_module(module)
    from fd1c_owned_fixture.native_records import Records,Connection,require_sql_connection,encoded,fixed_file
    from fd1c_owned_fixture.native_lifecycle import PolicyOwners
    from packages.spine.api import app,member_front_door as front
    from packages.spine.intake import web_attempts as api,damper
    import psycopg
    import uvicorn
    if (app._member_web_context is not None or
        api.AUTHORITY is not front.attempts.AUTHORITY or
        damper.ordinary_receipt_transaction is not api.ordinary_receipt_transaction):
        raise RuntimeError("fresh child normal namespace/Authority join differs")
    records=Records(Path(config["capture_home"]),())
    original_connect=psycopg.connect
    connections=[]
    def connect_role(name):
        actual=original_connect(config["connections"][name],autocommit=True)
        connection=Connection(actual,records,psycopg)
        connections.append(connection)
        connection.execute("SELECT set_config('app.tenant_id',%s,false)",(config["tenant"],))
        require_sql_connection(connection,config["tenant"],config["role_names"][name],
                               bypass=name=="owner")
        return connection
    owner=connect_role("owner")
    profile=api.PolicyProfile(**config["profile"])
    owners=PolicyOwners(api,config["tenant"],profile,owner)
    authority=api.AUTHORITY
    authority.bind(profile=profile,generation=generation,
        key_id=config["key_id"],signing_key=bytes.fromhex(config["signing_key"]),
        source_owner=owners.source,read_owner=owners.read,
        cleanup_owner=owners.cleanup,worker_ready=owners.ready)
    if not owners.ready(owner.cursor(),config["tenant"]):
        raise RuntimeError("actual child worker schema readiness absent")
    class DriverNamespace:
        @staticmethod
        def connect(dsn,*,autocommit):
            if dsn!=config["connections"]["application"] or autocommit is not True:
                raise RuntimeError("normal child's actual connection arguments differ")
            return connect_role("application")
    app.psycopg=DriverNamespace
    app.bind_member_web_context(front.TrustedCampusContext(
        config["tenant"],config["origin"],"Fictional example.edu",
        tuple(config["expected_help"]),authority))
    server=uvicorn.Server(uvicorn.Config(app.app,host=config["host"],port=config["port"],
        ssl_certfile=config["certificate"],ssl_keyfile=config["key"],
        access_log=True,log_config=None))
    failures=[]
    def ready():
        try:
            # WAIT is the existing separately registered diagnostic readiness
            # proposal, not a production serving deadline.
            from fd1c_owned_fixture.contracts import WAIT,POLL
            deadline=time.monotonic()+WAIT
            while not server.started:
                if time.monotonic()>=deadline:
                    raise RuntimeError("fresh child actual server readiness expired")
                time.sleep(POLL)
            fixed_file(Path(config["ready_file"]),encoded({
                "pid":os.getpid(),"generation":generation,"key_id":authority._key_id,
                "same_authority":api.AUTHORITY is front.attempts.AUTHORITY,
                "source_pins":pins,"owner_backend_pid":owner.info.backend_pid}))
        except BaseException as error:
            failures.append(error)
            server.should_exit=True
    observer=threading.Thread(target=ready,name="fd1c-fresh-ready",daemon=False)
    observer.start()
    try:
        server.run()
    finally:
        # Native process termination remains nonzero/UNKNOWN if active
        # participants or transactions cannot earn normal retirement.
        authority.stop_and_wait()
        observer.join()
        for connection in connections:
            if not connection.actual.closed:
                if connection.info.transaction_status.name!="IDLE":
                    raise RuntimeError("fresh child transaction remains live")
                connection.close()
    if failures:
        raise failures[0]
    if not server.started:
        raise RuntimeError("fresh child's normal serving loop never started")

if __name__=="__main__":
    main()
