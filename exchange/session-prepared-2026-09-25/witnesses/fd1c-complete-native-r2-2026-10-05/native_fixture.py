"""Concrete native fixture assembly. All calls are deferred until an exact dispatch.

The constructor consumes genuinely installed, separately admitted product/runtime
objects and owned connection factories. It cannot manufacture source approval,
migration acceptance, TLS credentials, browser observations or restore custody.
"""
from __future__ import annotations
import hashlib
import json
import os
import stat
import threading
from dataclasses import dataclass, fields
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4
from .contracts import (ApparatusFailure, BASIS, CaseFixture, FICTIONAL_POLICY,
                        FilePin, Qualification, JOIN)
from .native_records import Connection, Records, encoded, fixed_file, now, require_sql_connection
from .native_lifecycle import CLOCK_QUERY, Lifecycle, PolicyOwners
from .native_faults import Faults
from .normal_mount import NormalMount

PRODUCT_PINS = {
    "packages/spine/intake/web_attempts.py": (33779, "4c26f34d26d3299e8efabb9a73473397aeb72f8b0ca2f96400cb8f24e5f8ab61"),
    "packages/spine/intake/damper.py": (78847, "c6bb4756dfc72c9201a4db541d8e69bdea2cc980c4942b3147de98a5a56287d7"),
    "packages/spine/api/member_front_door.py": (20252, "2e0a40ac747630b1c68fdf0a778e3af232a50f2dbbec6af834f96ffec98f95b9"),
}
# No prefix/hash mismatch is accepted as an alternate source.

def pin_exact(pin):
    path = Path(pin.path)
    st = path.lstat()
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise ApparatusFailure("source pin is not one real regular file")
    raw = path.read_bytes()
    if (len(raw), hashlib.sha256(raw).hexdigest()) != (pin.size, pin.digest):
        raise ApparatusFailure("actual source/custody pin differs")
    return raw

class UnavailableAdapter:
    """Explicit unavailable capability: never an abstract pass or silent skip."""
    def __init__(self, name):
        self.name = name
    def observe(self, *args, **kwargs):
        raise ApparatusFailure("actual supported browser/AT adapter unavailable")
    def safeguard(self, *args, **kwargs):
        raise ApparatusFailure("actual pinned variant/build/restoration adapter unavailable")
    def capture(self, *args, **kwargs):
        raise ApparatusFailure("actual owned database snapshot adapter unavailable")
    def restore(self, *args, **kwargs):
        raise ApparatusFailure("actual owned database restore adapter unavailable")

@dataclass(frozen=True)
class NativeFixture(CaseFixture):
    runtime: object

    def __getattr__(self, name):
        return getattr(self.runtime, name)

    def select_attempt(self, attempt):
        self.runtime.selected_attempt = str(attempt)

    def generation(self):
        pin = self.runtime.generation_pin
        value = json.loads(pin_exact(pin))
        generation = value.get("generation_id")
        if generation != self.runtime.authority._generation:
            raise ApparatusFailure("external generation and actual owner differ")
        return generation

    def live_workers(self):
        return [worker for worker in self.runtime.workers if worker.is_alive()]

    def worker_join_count(self):
        return sum(not worker.is_alive() for worker in self.runtime.workers)

    def register_worker(self, worker):
        if not isinstance(worker, threading.Thread):
            raise ApparatusFailure("actual owned thread handle absent")
        self.runtime.workers.append(worker)

    def retire(self):
        # This is bounded fixture-owned retirement. Live/failed transactions
        # retain their handles and prevent server/driver destruction.
        for worker in self.runtime.workers:
            if worker.is_alive():
                worker.join(JOIN)
        if self.live_workers():
            self.runtime.quarantined=True
            raise ApparatusFailure("fixture actors remain live; no native cleanup")
        with self.runtime.authority._condition:
            if self.runtime.authority._active:
                self.runtime.quarantined=True
                raise ApparatusFailure("fixture owner still has native participation")
        if self.runtime.quarantined:
            raise ApparatusFailure("prior uncertain fixture custody retained; no automatic cleanup")
        self.runtime.authority.stop_and_wait()
        self.runtime.server.stop()
        for connection in self.runtime.owned_connections:
            if not connection.actual.closed and connection.info.transaction_status.name!="IDLE":
                self.runtime.quarantined=True
                raise ApparatusFailure("fixture transaction remains live; retain owned native handles")
        try:
            self.faults.retire_pending()
            if self.runtime.records.capture_failures:
                raise ApparatusFailure("incomplete error capture forbids successful fixture retirement")
        except BaseException:
            self.runtime.quarantined = True
            raise
        for connection in self.runtime.owned_connections:
            if not connection.actual.closed:
                connection.close()
        return self.runtime.records.actual("owned-fixture-retirement",
            {"actor_count":len(self.runtime.workers),"connection_count":len(self.runtime.owned_connections)},
            {"live_actors":len(self.live_workers()),"owned_connections_closed":
                all(c.actual.closed for c in self.runtime.owned_connections)})

    def rebind(self, generation, *, key_id=None, signing_key=None):
        if getattr(self.runtime,"process_transfer",False):
            raise ApparatusFailure("parent Authority cannot mutate fresh child serving")
        authority = self.runtime.authority
        if generation == authority._generation:
            raise ApparatusFailure("same generation cannot restore admission")
        key_id = key_id or authority._key_id
        signing_key = signing_key or self.signing_keys[key_id]
        authority.bind(profile=self.runtime.owners.profile, generation=generation,
            key_id=key_id, signing_key=signing_key, source_owner=self.runtime.owners.source,
            read_owner=self.runtime.owners.read, cleanup_owner=self.runtime.owners.cleanup,
            worker_ready=self.runtime.owners.ready)

    def write_generation(self, generation):
        if self.live_workers():
            raise ApparatusFailure("generation mutation with owned workers live")
        # Preserve every epoch as a fresh owner-only file outside the restored DB.
        pin = fixed_file(self.runtime.generation_home / ("generation-" + generation + ".json"),
                         encoded({"generation_id": generation, "completed_utc": now().isoformat()}))
        self.runtime.generation_pin = pin
        object.__setattr__(self, "generation_file", pin.path)
        return pin

class Constructor:
    """Build one fresh fictional schedule against the real product and driver.

    Supplied connection_factory creates genuine autocommit handles using only
    the separately admitted private operation inputs. All role/tenant/catalog
    predicates below are earned from PostgreSQL before the fixture can return.
    No driver, product or server is imported by this module at source review.
    """
    def __init__(self, *, product_root, api, damper, front, app, envelope, driver,
                 uvicorn, connection_factory, role_names, admission_pins,
                 source_pins, capture_home, generation_home, tls, origin,
                 actor, expected_help, expected_words_pin, field_messages,
                 legacy_headers, projection_probe, host, database_image=None,
                 browser=None, controls=None, peer=None):
        self.arguments = locals().copy()
        self.arguments.pop("self")
        self.partial = {"raw_connections": [], "connections": [], "mount": None, "quarantined": False, "authority": None, "fixture": None}

    def create(self, schedule):
        try:
            return self._create(schedule)
        except BaseException as primary:
            failures=[]
            mount=self.partial["mount"]
            authority=self.partial["authority"]
            try:
                if authority is not None:
                    authority.stop_and_wait()
                if mount is not None and mount.thread is not None:
                    mount.stop()
            except BaseException as cleanup:
                failures.append(cleanup)
            fixture=self.partial["fixture"]
            if not failures and fixture is not None:
                try:
                    fixture.faults.retire_pending()
                except BaseException as cleanup:
                    failures.append(cleanup)
            for connection in self.partial["connections"]:
                try:
                    if not connection.actual.closed:
                        if failures or connection.info.transaction_status.name!="IDLE":
                            raise ApparatusFailure("partial constructor native custody remains")
                        connection.close()
                except BaseException as cleanup:
                    failures.append(cleanup)
            # Do not delete persisted fictional rows/clocks or partial private
            # evidence. Native setup row writes below are one real transaction.
            for actual in self.partial["raw_connections"]:
                if any(c.actual is actual for c in self.partial["connections"]):
                    continue
                try:
                    if not actual.closed:
                        if failures or actual.info.transaction_status.name!="IDLE":
                            raise ApparatusFailure("partial raw driver handle remains uncertain")
                        actual.close()
                except BaseException as cleanup:
                    failures.append(cleanup)
            self.partial["quarantined"]=self.partial["quarantined"] or bool(failures)
            if failures:
                try:
                    primary.witness_cleanup_errors=tuple(failures)
                except BaseException:
                    pass
            raise

    def _create(self, schedule):
        a = self.arguments
        root = Path(a["product_root"])
        modules = dict(zip(PRODUCT_PINS,(a["api"],a["damper"],a["front"])))
        for relative, expected in PRODUCT_PINS.items():
            path = root / relative
            pin_exact(FilePin(path, *expected))
            if Path(modules[relative].__file__).resolve() != path.resolve():
                raise ApparatusFailure("injected module is not the pinned actual product file")
        if Path(a["app"].__file__).resolve() != (root/"packages/spine/api/app.py").resolve():
            raise ApparatusFailure("injected app is not the qualified normal application")
        if a["app"]._member_web_context is not None:
            raise ApparatusFailure("fresh normal application namespace required")
        if (a["api"].AUTHORITY is not a["front"].attempts.AUTHORITY
                or a["damper"].ordinary_receipt_transaction is not a["api"].ordinary_receipt_transaction):
            raise ApparatusFailure("web and ordinary drain do not share exact product authority/module")
        authority = a["api"].AUTHORITY
        if authority._serving or authority._active:
            raise ApparatusFailure("shared product authority is already occupied")
        self.partial["authority"]=authority
        for pin in (*a["source_pins"], *a["admission_pins"], a["expected_words_pin"]):
            pin_exact(pin)
        for home in (a["capture_home"], a["generation_home"]):
            st = Path(home).lstat()
            if (not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid()
                    or stat.S_IMODE(st.st_mode) != 0o700):
                raise ApparatusFailure("private fixture parent is not real owner0700")
        records = Records(a["capture_home"], a["source_pins"])
        tenant = str(uuid4())
        def captured_factory(dsn, name):
            actual = a["connection_factory"](dsn,name)
            if isinstance(actual,Connection):
                if actual.records is not records:
                    raise ApparatusFailure("connection bridge belongs to another custody owner")
                conn=actual
            else:
                if not isinstance(actual,a["driver"].Connection):
                    self.partial["quarantined"]=True
                    raise ApparatusFailure("factory returned unowned/non-native handle; not adopted")
                self.partial["raw_connections"].append(actual)
                conn=Connection(actual,records,a["driver"])
            self.partial["connections"].append(conn)
            conn.execute("SELECT set_config('app.tenant_id',%s,false)",(tenant,))
            require_sql_connection(conn,tenant,a["role_names"][name],bypass=name=="owner")
            return conn
        handles = {}
        for name in ("owner", "observer", "drainer", "cleanup", "blocker"):
            handles[name] = captured_factory(None,name)
        if len({h.info.backend_pid for h in handles.values()}) != len(handles):
            raise ApparatusFailure("fixture roles reused an actual backend")
        owner = handles["owner"]
        with owner.transaction():
            owner.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                "VALUES(%s,%s,'Fictional example.edu',true)", (tenant, "fd1c-" + uuid4().hex))
            clocks = [str(uuid4()), str(uuid4())]
            for clock, seconds in zip(clocks, (FICTIONAL_POLICY["issued_seconds"],
                                              FICTIONAL_POLICY["metadata_seconds"])):
                owner.execute("INSERT INTO spine.retention_clocks "
                    "(tenant_id,clock_id,subject_ref,data_class,policy_ref,expires_at) "
                    "VALUES(%s,%s,%s,'fd1c-fictional-metadata',%s,"
                    "clock_timestamp()+(%s * interval '1 second'))",
                    (tenant, clock, tenant, FICTIONAL_POLICY["policy_ref"], seconds))
            profile = a["api"].PolicyProfile(tenant, FICTIONAL_POLICY["policy_ref"], "1",
                FICTIONAL_POLICY["policy_ref"], "1", "physical-delete", "close-while-paused",
                FICTIONAL_POLICY["live_issued_limit"], *clocks)
            owners = PolicyOwners(a["api"], tenant, profile, owner)
            generation, key_id, key = str(uuid4()), "fictional-v2", os.urandom(32)
            authority.bind(profile=profile, generation=generation, key_id=key_id,
                signing_key=key, source_owner=owners.source, read_owner=owners.read,
                cleanup_owner=owners.cleanup, worker_ready=owners.ready)
            gp = fixed_file(Path(a["generation_home"]) / ("generation-" + generation + ".json"),
                            encoded({"generation_id": generation}))
        state = SimpleNamespace(records=records, api=a["api"], authority=authority,
            owners=owners, blocker=handles["blocker"], selected_attempt=None,
            workers=[], quarantined=False, generation_pin=gp, generation_home=Path(a["generation_home"]), host=a["host"])
        context = a["front"].TrustedCampusContext(tenant,a["origin"],
            "Fictional example.edu",tuple(a["expected_help"]),authority)
        state.context = context
        # The qualification receipt is derived from real setup records. It does
        # not claim that the separately supplied admission documents approve us.
        setup = records.receipt("fixture-construction",0,
            [{"phase":"native-role-clock-source-assembly",
              "absolute_native_record_index":owner.last_event}],owner.info.backend_pid)
        qualification = Qualification("future",BASIS,tuple(a["source_pins"]),
            tuple(a["admission_pins"]),setup.actual_pin,now(),a["actor"],
            a["driver"].__version__,a["origin"],"fresh-owned-normal-app")
        values = dict(qualification=qualification,mode="future",tenant_id=tenant,
            origin=a["origin"],ssl_context=a["tls"]["context"],driver=a["driver"],
            owner=owner,observer=handles["observer"],drainer=handles["drainer"],
            damper=a["damper"],creator=a["role_names"]["owner"],
            runtime_role=a["role_names"]["drainer"],lifecycle=None,browser=None,
            faults=None,controls=None,peer=a["peer"],expected_help=tuple(a["expected_help"]),
            expected_field_messages=a["field_messages"],expected_words_pin=a["expected_words_pin"],
            expected_profile=FICTIONAL_POLICY.copy(),signing_keys={key_id:key},
            request_pid=None,legacy_headers=a["legacy_headers"],mounted_entry="/report",
            schedule=schedule,logs=None,clock_query=CLOCK_QUERY,generation_file=gp.path,
            control_hunks={} if a["controls"] is None else a["controls"].hunks,
            expected_browser_backend="unbound-actual-browser" if a["browser"] is None else a["browser"].backend,
            projection_probe=a["projection_probe"],incumbent_document_pin=None,runtime=state)
        fixture = NativeFixture(**values)
        mount = NormalMount(fixture,a["app"],a["uvicorn"],a["front"],
            captured_factory,a["tls"]["host"],a["tls"]["port"],
            a["tls"]["certificate"],a["tls"]["key"])
        state.owned_connections = self.partial["connections"]
        state.server = mount
        self.partial["mount"] = mount
        faults = Faults(fixture,a["api"],a["app"])
        image = a["database_image"] or UnavailableAdapter("database-image")
        if hasattr(image,"for_fixture"):
            image=image.for_fixture(fixture)

        lifecycle = Lifecycle(fixture,a["api"],authority,owners,handles["cleanup"],
                              a["envelope"],mount,image)
        for name,value in {"faults":faults,"lifecycle":lifecycle,"logs":mount.logs,
            "request_pid":mount.request_pid,
            "browser":a["browser"] or UnavailableAdapter("browser-AT"),
            "controls":a["controls"] or UnavailableAdapter("source-variants")}.items():
            object.__setattr__(fixture,name,value)
        self.partial["fixture"]=fixture
        mount.start()
        return fixture
