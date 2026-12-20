"""A fixture-owned, independently durable fictional handoff receipt store.

Only the future governed performer may interpret database authority. This fake
validates its closed payload/receipt protocol, not a claimed epoch's authority,
a witnessed session, institutional ratification or actual delivery. SQLite's
rollback journal and FULL synchronization support the named process-exit
model, not hostile-host, power-loss or external-provider guarantees: a commit
returns only once the receipt is in the store's own file, so a process that
dies after it leaves no log that the receipt depends on. A callback budget
cannot preempt a stuck filesystem. No network, credentials or factory.

Enrollment (ruling 222): setup mints the store's UUID and records the store's
identity (UUID, path, device, inode) in an enrollment record whose folder is,
by identity, neither the fixture directory nor inside it; setup refuses a
record the fake would refuse to read. The record's file mode protects it from
nobody who can write its folder. A different file at the store's path is
refused, before the open and again right after it, when its device and inode
differ from the record; this holds across a process restart on the same
mount. A named pipe at the record's path is refused without waiting. Never
delete the enrolled file; move it only together with its -journal, if one is
there.

Sibling files: right after the second check, before its first statement, the
fake looks at the store's -journal, -wal and -shm with lstat alone, opening
none of them, and refuses (one fixed warning, then `unavailable`) a -wal or a
-shm of any kind, which this store never writes, and a -journal that is not a
regular file (a named pipe, a directory, a device, a socket, a symlink).

Not detected:
- a regular -journal beside the enrolled file that its store did not write:
  when no live writer holds the store, SQLite takes it for a dead writer's
  journal and plays it back into the enrolled file, which can remove
  receipts; the store's own journal (a live writer's, or a dead writer's
  whose transaction never committed) is a regular file at the same path,
  and nothing here tells the two apart;
- a sibling file put beside the store, or a swap at the store's path, by
  whoever can write the fixture folder, after the fake's last look and
  before or during its statements (SQLite opens -journal and -wal by name as
  each read begins; the fake then reads "not seen" from what it finds, or
  writes a receipt into a substitute, and the enrolled store then answers
  "not seen" for that contact), or a swap and swap-back between the two
  checks (the connection keeps the file it opened);
- a copy restored after the original was deleted (the inode can be reused), an
  in-place content rollback, enrollment rollback or re-declaration, a remount
  or host reboot that changes the device number, a hostile host, power loss,
  a real provider.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import logging
import os
from pathlib import Path
import re
import sqlite3
import stat
from uuid import UUID, uuid4

from packages.spine.notify.sms import SendRefused

SCHEMA = "emergency-handoff/v1"
_REQUEST_KEYS = frozenset({"schema", "tenant_id", "episode_id", "attempt_id",
    "contact_index", "artifact_id", "artifact_sha256", "contact_ref", "endpoint",
    "rendered_text", "rendered_sha256"})
_ENTRY_KEYS = frozenset({"entry_at_db", "first_due_at_db", "permit_id",
                        "lease_generation", "entry_epoch"})
_UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
_RENDERED = re.compile(r"Fictional emergency handoff for card (" + _UUID +
    r"); report (" + _UUID + r")\. Use the campus manual safety protocol\.")
_REF = re.compile(r"[!-~]{1,200}")
_TIME = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?Z")
_TABLES = frozenset({"store", "receipts", "calls"})
_TRIGGERS = frozenset(f"{table}_{act}_refused" for table in _TABLES
                      for act in ("update", "delete"))
_PATH_TYPE = type(Path())
ENROLLMENT_SCHEMA = "emergency-handoff-enrollment/v1"
_ENROLLMENT_KEYS = frozenset({"schema", "store_uuid", "path", "device", "inode"})
_ENROLLMENT_BOUND = 1024   # bytes: no record larger is written or read
_WIDEST_ID = 2 ** 64 - 1   # setup's check before it creates: the widest device or inode
_SIBLINGS = ("-journal", "-wal", "-shm")
_log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Lookup:
    status: str
    receipt: dict | None = None
    replay: bool = False


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(_):
    raise ValueError("nonfinite JSON scalar")


def _tree(value, depth=0):
    if depth > 20:
        raise ValueError("JSON nesting exceeds the finite protocol")
    t = type(value)
    if t is dict:
        for key, child in value.items():
            if type(key) is not str:
                raise ValueError("JSON keys must be strings")
            key.encode("utf-8")  # Unpaired surrogate is not storable text.
            _tree(child, depth + 1)
    elif t is list:
        for child in value:
            _tree(child, depth + 1)
    elif t is str:
        value.encode("utf-8")  # Unpaired surrogate is not storable text.
    elif t is not int and t is not bool and value is not None:
        raise ValueError("unsupported JSON scalar")


def _json(raw):
    if type(raw) is not bytes or len(raw) > 65536:
        raise ValueError("bounded UTF-8 JSON bytes required")
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs,
                           parse_constant=_reject_constant)
    except RecursionError:
        raise ValueError("JSON nesting exceeds the finite protocol") from None
    _tree(value)
    if type(value) is not dict:
        raise ValueError("JSON object required")
    return value


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("utf-8")


def _uuid(value):
    if type(value) is not str or str(UUID(value)) != value:
        raise ValueError("canonical UUID required")


def _hash(value):
    if type(value) is not str or not re.fullmatch(r"[0-9a-f]{64}", value):
        raise ValueError("canonical SHA256 required")


def _time(value):
    if type(value) is not str or not _TIME.fullmatch(value):
        raise ValueError("RFC3339 UTC timestamp required")
    datetime.fromisoformat(value.replace("Z", "+00:00"))


def canonical_request(raw: bytes) -> bytes:
    value = _json(raw)
    if value.keys() != _REQUEST_KEYS or value["schema"] != SCHEMA:
        raise ValueError("unknown handoff request shape")
    for name in ("tenant_id", "episode_id", "attempt_id", "artifact_id"):
        _uuid(value[name])
    for name in ("artifact_sha256", "rendered_sha256"):
        _hash(value[name])
    index = value["contact_index"]
    if type(index) is not int or not 0 <= index <= 3:
        raise ValueError("finite contact index required")
    if type(value["contact_ref"]) is not str or not _REF.fullmatch(value["contact_ref"]):
        raise ValueError("bounded visible fictional contact reference required")
    if type(value["endpoint"]) is not str or not re.fullmatch(r"555-01[0-9]{2}", value["endpoint"]):
        raise ValueError("reserved fictional endpoint required")
    rendered = value["rendered_text"]
    if type(rendered) is not str or not _RENDERED.fullmatch(rendered):
        raise ValueError("fixed fictional reference-only template required")
    if hashlib.sha256(rendered.encode()).hexdigest() != value["rendered_sha256"]:
        raise ValueError("rendered content hash mismatch")
    result = _canonical(value)
    if len(result) > 4096:
        raise ValueError("request exceeds the finite receipt protocol")
    return result


def canonical_entry(raw: bytes) -> bytes:
    value = _json(raw)
    if value.keys() != _ENTRY_KEYS:
        raise ValueError("unknown entry metadata shape")
    _time(value["entry_at_db"])
    _time(value["first_due_at_db"])
    _uuid(value["permit_id"])
    if type(value["lease_generation"]) is not int or value["lease_generation"] < 1:
        raise ValueError("positive integer lease generation required")
    if type(value["entry_epoch"]) is not dict or not value["entry_epoch"]:
        raise ValueError("declared entry epoch required")
    # This store cannot certify that a database epoch was lawful. The performer
    # must enforce its exact semantic fields under the actual database fence.
    result = _canonical(value)
    if len(result) > 8192:
        raise ValueError("entry metadata exceeds the finite receipt protocol")
    return result


def _regular_path(path):
    if not path.is_absolute() or path.parent.is_symlink() or path.is_symlink():
        raise ValueError("absolute nonsymlink fixture path required")
    if path.resolve() != path or not stat.S_ISREG(path.stat().st_mode):
        raise ValueError("existing regular fixture file required")


def _new_store_uuid():
    return str(uuid4())


def _enrollment_path(enrollment, directory):
    """A canonical, absent path whose parent is, by identity (device and
    inode, whatever its spelling), neither the fixture nor inside it."""
    if not isinstance(enrollment, (str, os.PathLike)):
        raise ValueError("enrollment path required")
    enrollment = Path(enrollment)
    parent = enrollment.parent
    try:
        if (not enrollment.is_absolute() or enrollment.name in ("", ".", "..")
                or parent.is_symlink() or not parent.is_dir()
                or parent.resolve(strict=True) != parent
                or os.path.lexists(enrollment)
                or any(os.path.samefile(folder, directory) for folder in (parent, *parent.parents))):
            raise ValueError("absent canonical enrollment path outside the fixture required")
    except OSError:
        raise ValueError("absent canonical enrollment path outside the fixture required") from None
    return enrollment


def _enrollment_bytes(record):
    """The record's canonical bytes, or ValueError for a record the fake
    refuses whatever it names: setup and the fake both use this one check."""
    if (type(record) is not dict or record.keys() != _ENROLLMENT_KEYS
            or record["schema"] != ENROLLMENT_SCHEMA
            or any(type(record[k]) is not int or record[k] < 0 for k in ("device", "inode"))):
        raise ValueError("enrollment record shape required")
    raw = _canonical(record)
    if len(raw) > _ENROLLMENT_BOUND:
        raise ValueError("enrollment record exceeds its bound")
    return raw


def _write_enrollment(enrollment, record):
    raw = _enrollment_bytes(record)
    descriptor = os.open(enrollment, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o400)
    try:
        view = memoryview(raw)
        while view:
            view = view[os.write(descriptor, view):]
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    parent = os.open(enrollment.parent, os.O_RDONLY)
    try:
        os.fsync(parent)
    finally:
        os.close(parent)


def initialize_fake_store(directory: Path, *, enrollment: Path,
                          refused_contact_refs: tuple[str, ...] = ()) -> tuple[Path, str]:
    """Explicit fixture setup only, before any worker exists; never overwrite.
    Mints the store's UUID and enrolls the store; returns (path, store_uuid)."""
    directory = Path(directory)
    if (not directory.is_absolute() or directory.is_symlink()
            or directory.resolve() != directory or not directory.is_dir()
            or any(directory.iterdir())):
        raise ValueError("fresh empty absolute fixture directory required")
    if (type(refused_contact_refs) is not tuple
            and type(refused_contact_refs) is not list):
        raise ValueError("unique fictional refusal references required")
    refs = list(refused_contact_refs)
    if (any(type(v) is not str or not _REF.fullmatch(v) for v in refs)
            or len(set(refs)) != len(refs)):
        raise ValueError("unique fictional refusal references required")
    if len(_canonical(refs)) > 65536:
        raise ValueError("refusal configuration exceeds the finite receipt protocol")
    enrollment = _enrollment_path(enrollment, directory)
    store_uuid = _new_store_uuid()
    path = directory / "handoff-receipts.sqlite3"
    record = {"schema": ENROLLMENT_SCHEMA, "store_uuid": store_uuid, "path": str(path),
              "device": _WIDEST_ID, "inode": _WIDEST_ID}
    _enrollment_bytes(record)   # a record the fake would refuse: refused before anything exists
    descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
    try:
        _create_schema(path, store_uuid, refs)
        held, named = os.fstat(descriptor), os.lstat(path)
        if (held.st_dev, held.st_ino) != (named.st_dev, named.st_ino):
            raise ValueError("fixture file replaced during setup")
    finally:
        os.close(descriptor)
    # A failure from here on leaves the committed store without an
    # enrollment, which no fake opens.
    _write_enrollment(enrollment, dict(record, device=named.st_dev, inode=named.st_ino))
    return path, store_uuid


def _create_schema(path, store_uuid, refused_contact_refs):
    # A setup failure leaves its owned incomplete file visible. Construction
    # never replaces it with an empty successful history.
    conn = sqlite3.connect(path, isolation_level=None)
    try:
        conn.execute("PRAGMA journal_mode=DELETE")
        conn.execute("PRAGMA synchronous=FULL")
        conn.execute("PRAGMA busy_timeout=100")
        conn.executescript("""
            BEGIN IMMEDIATE;
            CREATE TABLE store (singleton INTEGER PRIMARY KEY CHECK(singleton=1),
                version INTEGER NOT NULL CHECK(version=1), store_uuid TEXT NOT NULL,
                refused_refs BLOB NOT NULL);
            CREATE TABLE receipts (store_uuid TEXT NOT NULL, tenant_id TEXT NOT NULL,
                attempt_id TEXT NOT NULL, request_sha256 TEXT NOT NULL,
                request BLOB NOT NULL, receipt BLOB NOT NULL,
                PRIMARY KEY(store_uuid,tenant_id,attempt_id));
            CREATE TABLE calls (call_id INTEGER PRIMARY KEY, store_uuid TEXT NOT NULL,
                tenant_id TEXT NOT NULL, attempt_id TEXT NOT NULL,
                observation TEXT NOT NULL CHECK(observation IN ('accepted','refused','replay')));
        """)
        conn.execute("INSERT INTO store VALUES (1,1,?,?)",
                     (store_uuid, _canonical(list(refused_contact_refs))))
        for table in sorted(_TABLES):
            for act in ("update", "delete"):
                conn.execute(f"CREATE TRIGGER {table}_{act}_refused BEFORE {act.upper()} "
                             f"ON {table} BEGIN SELECT RAISE(ABORT,'immutable fake history'); END")
        conn.execute("COMMIT")
    finally:
        conn.close()


def _validate_path_text(raw: str, *, label: str) -> None:
    if "\x00" in raw or any(0xD800 <= ord(ch) <= 0xDFFF for ch in raw):
        raise ValueError(f"{label} path required")


def _coerce_path(value, *, label: str) -> Path:
    if type(value) is _PATH_TYPE:
        _validate_path_text(str(value), label=label)
        return value
    if type(value) is str:
        _validate_path_text(value, label=label)
        return Path(value)
    if issubclass(type(value), os.PathLike):
        try:
            raw = os.fspath(value)
        except Exception as exc:
            raise ValueError(f"{label} path required") from exc
        if type(raw) is str:
            _validate_path_text(raw, label=label)
            return Path(raw)
    raise ValueError(f"{label} path required")


class GovernedHandoffFake:
    """Only a specific preinitialized, enrolled fixture; no implicit creation
    or egress."""
    wire = "governed_handoff_fake"

    def __init__(self, path: Path, *, store_uuid: str, enrollment: Path):
        resolved_path = _coerce_path(path, label="fixture")
        _uuid(store_uuid)
        resolved_enrollment = _coerce_path(enrollment, label="enrollment")
        self.path = resolved_path
        self.store_uuid = store_uuid
        self.enrollment = resolved_enrollment

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        raise SendRefused("This fictional handoff store cannot send ordinary SMS.")

    def _enrolled(self):
        """(device, inode) from the enrollment record, or ValueError."""
        try:
            # O_NONBLOCK: a named pipe at the path opens at once, and the
            # regular-file check below refuses it; a regular file reads as
            # without it.
            descriptor = os.open(self.enrollment, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            try:
                info = os.fstat(descriptor)
                if not stat.S_ISREG(info.st_mode) or info.st_size > _ENROLLMENT_BOUND:
                    raise ValueError("bounded regular enrollment file required")
                raw = os.read(descriptor, _ENROLLMENT_BOUND + 1)
            finally:
                os.close(descriptor)
            record = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs,
                                parse_constant=_reject_constant)
            if (_enrollment_bytes(record) != raw
                    or record["store_uuid"] != self.store_uuid
                    or record["path"] != str(self.path)):
                raise ValueError("enrollment does not name this fixture")
            return record["device"], record["inode"]
        # RecursionError: kept as a catch only; within the record's bound no
        # input reaches it on Python 3.12 or 3.14 (deep nesting is a decode
        # error there).
        except (OSError, ValueError, RecursionError, UnicodeError, KeyError, TypeError, AttributeError):
            _log.warning("fixture enrollment unavailable")
            raise ValueError("fixture enrollment unavailable") from None

    def _is_enrolled_file(self, identity):
        named = os.lstat(self.path)
        if (named.st_dev, named.st_ino) != identity:
            _log.warning("fixture file is not the enrolled store")
            raise ValueError("fixture file is not the enrolled store")

    def _siblings_are_the_stores(self):
        """lstat alone, so nothing here can wait: no -wal and no -shm (this
        store keeps a rollback journal and never writes either), and a
        -journal only as a regular file."""
        for suffix in _SIBLINGS:
            try:
                info = os.lstat(f"{self.path}{suffix}")
            except FileNotFoundError:
                continue
            if suffix != "-journal" or not stat.S_ISREG(info.st_mode):
                _log.warning("fixture file is not the enrolled store")
                raise ValueError("fixture file is not the enrolled store")

    def _connect(self):
        _uuid(self.store_uuid)
        if type(self.path) is not _PATH_TYPE or type(self.enrollment) is not _PATH_TYPE:
            raise ValueError("concrete fixture path required")
        _regular_path(self.path)
        identity = self._enrolled()
        self._is_enrolled_file(identity)
        conn = sqlite3.connect(self.path.as_uri() + "?mode=rw", uri=True,
                               timeout=0.1, isolation_level=None)
        try:
            # Before any statement, the file at the path is still the
            # enrolled one (a swap and swap-back between the two stats is a
            # stated limit).
            self._is_enrolled_file(identity)
            self._siblings_are_the_stores()
            conn.execute("PRAGMA busy_timeout=100")
            conn.execute("PRAGMA synchronous=FULL")
            if conn.execute("PRAGMA journal_mode").fetchone()[0] != "delete":
                raise ValueError("fixture is not the initialized rollback-journal store")
            tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            triggers = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='trigger'")}
            if tables != _TABLES or triggers != _TRIGGERS:
                raise ValueError("fixture schema unavailable")
            rows = conn.execute("SELECT version,store_uuid,refused_refs FROM store").fetchall()
            if len(rows) != 1 or rows[0][:2] != (1, self.store_uuid):
                raise ValueError("fixture identity unavailable")
            raw_refs = rows[0][2]
            if type(raw_refs) is not bytes or len(raw_refs) > 65536:
                raise ValueError("fixture refusal configuration unavailable")
            try:
                refs = json.loads(raw_refs.decode("utf-8"), object_pairs_hook=_pairs,
                                  parse_constant=_reject_constant)
            except RecursionError:
                raise ValueError("fixture refusal configuration unavailable") from None
            if (type(refs) is not list or any(type(v) is not str or not _REF.fullmatch(v) for v in refs)
                    or len(set(refs)) != len(refs) or _canonical(refs) != raw_refs):
                raise ValueError("fixture refusal configuration unavailable")
            return conn, frozenset(refs)
        except BaseException:
            conn.close()
            raise

    def _existing(self, conn, tenant_id, attempt_id, request_sha256):
        row = conn.execute("SELECT request_sha256,request,receipt FROM receipts "
                           "WHERE store_uuid=? AND tenant_id=? AND attempt_id=?",
                           (self.store_uuid, tenant_id, attempt_id)).fetchone()
        if row is None:
            return Lookup("not_seen")
        try:
            if (type(row[0]) is not str or row[0] != request_sha256
                    or type(row[1]) is not bytes or type(row[2]) is not bytes):
                return Lookup("conflict")
            request_bytes = canonical_request(row[1])
            if request_bytes != row[1] or hashlib.sha256(request_bytes).hexdigest() != row[0]:
                return Lookup("conflict")
            receipt = _json(row[2])
            if set(receipt) != {"store_uuid", "request", "request_sha256", "outcome",
                                "accepted_at_fake", "decided_at_fake", "entry", "receipt_sha256"}:
                return Lookup("conflict")
            bare = dict(receipt)
            digest = bare.pop("receipt_sha256")
            if (type(receipt["request"]) is not dict
                    or hashlib.sha256(_canonical(bare)).hexdigest() != digest
                    or _canonical(receipt) != row[2]
                    or receipt["store_uuid"] != self.store_uuid
                    or _canonical(receipt["request"]) != request_bytes
                    or receipt["request_sha256"] != row[0]
                    or receipt["request"]["tenant_id"] != tenant_id
                    or receipt["request"]["attempt_id"] != attempt_id
                    or receipt["outcome"] not in ("accepted", "refused")):
                return Lookup("conflict")
            _time(receipt["decided_at_fake"])
            expected_time = receipt["decided_at_fake"] if receipt["outcome"] == "accepted" else None
            if receipt["accepted_at_fake"] != expected_time:
                return Lookup("conflict")
            if type(receipt["entry"]) is not dict:
                return Lookup("conflict")
            entry = dict(receipt["entry"])
            if entry.pop("backend_decided_at") != receipt["decided_at_fake"]:
                return Lookup("conflict")
            canonical_entry(_canonical(entry))
            return Lookup(receipt["outcome"], receipt)
        except (ValueError, TypeError, KeyError, UnicodeError, RecursionError):
            return Lookup("conflict")

    def lookup(self, *, tenant_id: str, attempt_id: str, request_sha256: str) -> Lookup:
        try:
            _uuid(tenant_id)
            _uuid(attempt_id)
            _hash(request_sha256)
        except (ValueError, TypeError, AttributeError):
            return Lookup("conflict")
        conn = None
        try:
            conn, _ = self._connect()
            return self._existing(conn, tenant_id, attempt_id, request_sha256)
        except (OSError, sqlite3.Error, ValueError, TypeError, AttributeError, RecursionError):
            return Lookup("unavailable")
        finally:
            if conn is not None:
                conn.close()

    def accept(self, request: bytes, *, entry: bytes) -> Lookup:
        try:
            request_bytes = canonical_request(request)
            entry_bytes = canonical_entry(entry)
        except (ValueError, TypeError, AttributeError, UnicodeError, RecursionError):
            return Lookup("conflict")
        body = _json(request_bytes)
        digest = hashlib.sha256(request_bytes).hexdigest()
        conn = None
        try:
            conn, refused = self._connect()
            conn.execute("BEGIN IMMEDIATE")
            existing = self._existing(conn, body["tenant_id"], body["attempt_id"], digest)
            if existing.status == "conflict":
                conn.execute("ROLLBACK")
                return existing
            if existing.status in ("accepted", "refused"):
                # Hash equality alone never substitutes different canonical bytes.
                if _canonical(existing.receipt["request"]) != request_bytes:
                    conn.execute("ROLLBACK")
                    return Lookup("conflict")
                receipt, observation, replay = existing.receipt, "replay", True
            else:
                decided = datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")
                outcome = "refused" if body["contact_ref"] in refused else "accepted"
                metadata = _json(entry_bytes)
                metadata["backend_decided_at"] = decided
                receipt = {"store_uuid": self.store_uuid, "request": body,
                    "request_sha256": digest, "outcome": outcome,
                    "accepted_at_fake": decided if outcome == "accepted" else None,
                    "decided_at_fake": decided, "entry": metadata}
                receipt["receipt_sha256"] = hashlib.sha256(_canonical(receipt)).hexdigest()
                conn.execute("INSERT INTO receipts VALUES (?,?,?,?,?,?)", (
                    self.store_uuid, body["tenant_id"], body["attempt_id"], digest,
                    request_bytes, _canonical(receipt)))
                observation, replay = outcome, False
            conn.execute("INSERT INTO calls (store_uuid,tenant_id,attempt_id,observation) VALUES (?,?,?,?)",
                         (self.store_uuid, body["tenant_id"], body["attempt_id"], observation))
            conn.execute("COMMIT")
            return Lookup(receipt["outcome"], receipt, replay)
        except (OSError, sqlite3.Error, ValueError, TypeError, AttributeError, RecursionError):
            # A failed commit acknowledgement does not assert that nothing was
            # accepted. Caller must reconcile the same identity through lookup.
            return Lookup("unavailable")
        finally:
            if conn is not None:
                conn.close()
