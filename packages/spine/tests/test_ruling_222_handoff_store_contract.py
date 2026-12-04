"""Contract witnesses for Ruling 222 — governed emergency handoff receipt store.

Drives `packages.spine.triage.handoff_fake` through its public entry points
(`initialize_fake_store`, `GovernedHandoffFake`, `canonical_request`,
`canonical_entry`, `Lookup`) with zero database dependency and
strictly fictional (`555-01xx`) data.

Named failure modes witnessed (F1-F7):
- F1: Enrollment placement outside fixture dir, symlink bypass, overwrite
      refusal, and non-empty / relative fixture directory refusal (Ruling 222).
- F2: Store-file substitution refusal via `(st_dev, st_ino)` identity binding,
      including copied and freshly re-initialized substitutes bearing the exact
      same `store_uuid` (Ruling 222).
- F3: POSIX FIFO hang immunity at both the enrollment path and `-journal` /
      `-wal` / `-shm` sibling paths (`Lookup("unavailable")` without blocking).
- F4: Hostile sibling-file injection (`-wal`, `-shm`, symlink or directory
      `-journal`) and SQLite `journal_mode=WAL` downgrade refusal.
- F5: Fictional-only `555-01xx` egress gate (`send()` raises `SendRefused`) and
      closed request/entry JSON protocol validation.
- F6: Idempotent replay (`replay=True`, `calls.observation == 'replay'`) vs
      conflicting-payload `Lookup("conflict")` without overwriting, plus
      `lookup()` `request_sha256` mismatch refusal.
- F7: Refused contact refs (`accepted_at_fake is None` vs `decided_at_fake`)
      and SQLite immutability triggers (`UPDATE`/`DELETE` refused; dropped
      trigger or added table causes `Lookup("unavailable")`).

Declared scope limit (Ruling 223):
  `handoff_fake.py` currently reports `Lookup("conflict")` for conflicting or
  damaged receipt/entry evidence; Ruling 223's distinct `backend_conflict`
  observation is not yet implemented in product code and is intentionally left
  outside this witness.
"""
from __future__ import annotations

from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import stat
import tempfile
import threading
import unittest
from uuid import uuid4

from packages.spine.notify.sms import SendRefused
from packages.spine.triage import handoff_fake as hf

FAKE_LOG = "packages.spine.triage.handoff_fake"


# ── Module-level helpers (SQLite inspection/tamper stays outside TestCase) ───

def _encode(value: object) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=True, allow_nan=False,
    ).encode("utf-8")


def _build_request(
    *,
    tenant_id: str | None = None,
    episode_id: str | None = None,
    attempt_id: str | None = None,
    contact_index: int = 0,
    contact_ref: str = "fictional-safety-desk",
    endpoint: str | None = None,
    card_id: str | None = None,
    report_id: str | None = None,
    rendered_text: str | None = None,
    rendered_sha256: str | None = None,
) -> dict:
    card = card_id or str(uuid4())
    report = report_id or str(uuid4())
    text = (
        rendered_text if rendered_text is not None else
        f"Fictional emergency handoff for card {card}; report {report}. "
        "Use the campus manual safety protocol."
    )
    digest = (
        rendered_sha256 if rendered_sha256 is not None else
        hashlib.sha256(text.encode("utf-8")).hexdigest()
    )
    req = {
        "schema": hf.SCHEMA,
        "tenant_id": tenant_id or str(uuid4()),
        "episode_id": episode_id or str(uuid4()),
        "attempt_id": attempt_id or str(uuid4()),
        "contact_index": contact_index,
        "artifact_id": str(uuid4()),
        "artifact_sha256": hashlib.sha256(b"fictional-artifact-v1").hexdigest(),
        "contact_ref": contact_ref,
        "endpoint": "555-0142",
        "rendered_text": text,
        "rendered_sha256": digest,
    }
    if endpoint is not None:
        req["endpoint"] = endpoint
    return req


def _build_entry(
    *,
    lease_generation: int = 1,
    entry_epoch: object = None,
) -> dict:
    return {
        "entry_at_db": "2026-01-01T00:00:00.000000Z",
        "first_due_at_db": "2026-01-01T00:01:00.000000Z",
        "permit_id": str(uuid4()),
        "lease_generation": lease_generation,
        "entry_epoch": (
            {"fixture": "fictional-rehearsal", "version": 1}
            if entry_epoch is None else entry_epoch
        ),
    }


def _request_sha256(req: dict) -> str:
    return hashlib.sha256(hf.canonical_request(_encode(req))).hexdigest()


def _read_store_rows(path: Path) -> tuple[list[tuple], list[tuple]]:
    """Read (receipts, calls) from an isolated copy so no sibling is created."""
    with tempfile.TemporaryDirectory(prefix="fictional-inspect-") as td:
        copy = Path(td).resolve() / "copy.sqlite3"
        shutil.copyfile(path, copy)
        with closing(sqlite3.connect(copy)) as conn:
            receipts = conn.execute(
                "SELECT store_uuid, tenant_id, attempt_id, request_sha256 "
                "FROM receipts ORDER BY attempt_id"
            ).fetchall()
            calls = conn.execute(
                "SELECT call_id, tenant_id, attempt_id, observation "
                "FROM calls ORDER BY call_id"
            ).fetchall()
        return receipts, calls


def _read_store_uuid(path: Path) -> str:
    with tempfile.TemporaryDirectory(prefix="fictional-uuid-") as td:
        copy = Path(td).resolve() / "copy.sqlite3"
        shutil.copyfile(path, copy)
        with closing(sqlite3.connect(copy)) as conn:
            return conn.execute("SELECT store_uuid FROM store").fetchone()[0]


def _sql_exec(path: Path, sql: str, params: tuple = ()) -> None:
    conn = sqlite3.connect(path, isolation_level=None)
    try:
        conn.execute(sql, params)
    finally:
        conn.close()


def _switch_to_wal_without_siblings(path: Path) -> str:
    """Switch the SQLite store header to WAL mode and close cleanly."""
    conn = sqlite3.connect(path, isolation_level=None)
    try:
        mode = conn.execute("PRAGMA journal_mode=WAL").fetchone()[0]
    finally:
        conn.close()
    # Remove any lingering -wal/-shm so the WAL downgrade check itself is exercised.
    for suffix in ("-wal", "-shm"):
        sibling = Path(f"{path}{suffix}")
        if os.path.lexists(sibling):
            sibling.unlink()
    return mode


def _unblock_fifo_reader(fifo: Path) -> None:
    """Open and immediately close the write end so a blocked reader gets EOF."""
    try:
        fd = os.open(fifo, os.O_WRONLY | os.O_NONBLOCK)
        os.close(fd)
    except OSError:
        pass


def _run_without_blocking(fn, fifo: Path, timeout: float = 2.0):
    """Run `fn()` in a daemon thread; if it blocks on `fifo`, unblock and report."""
    box: dict[str, object] = {}

    def target():
        try:
            box["result"] = fn()
        except BaseException as exc:  # pragma: no cover - surfaced by caller
            box["error"] = exc

    worker = threading.Thread(target=target, daemon=True)
    worker.start()
    worker.join(timeout)
    waited = worker.is_alive()
    if waited:
        for _ in range(5):
            _unblock_fifo_reader(fifo)
            worker.join(0.2)
            if not worker.is_alive():
                break
    return waited, box


class _FixtureBase(unittest.TestCase):
    """Shared resolved-tempdir fixture setup (macOS `/var` -> `/private/var`)."""

    def make_workspace(self) -> tuple[Path, Path, Path]:
        td = tempfile.TemporaryDirectory(prefix="fictional-r222-")
        self.addCleanup(td.cleanup)
        base = Path(td.name).resolve()
        fixture_dir = base / "fixture"
        enroll_dir = base / "enroll"
        fixture_dir.mkdir()
        enroll_dir.mkdir()
        return base, fixture_dir, enroll_dir

    def make_store(
        self, *, refused_contact_refs: tuple[str, ...] = ()
    ) -> tuple[Path, Path, Path, Path, str, hf.GovernedHandoffFake]:
        base, fixture_dir, enroll_dir = self.make_workspace()
        enrollment = enroll_dir / "enrollment.json"
        path, store_uuid = hf.initialize_fake_store(
            fixture_dir,
            enrollment=enrollment,
            refused_contact_refs=refused_contact_refs,
        )
        fake = hf.GovernedHandoffFake(
            path, store_uuid=store_uuid, enrollment=enrollment
        )
        return base, fixture_dir, enrollment, path, store_uuid, fake


# ── F1: Enrollment placement & symlink bypass (Ruling 222) ───────────────────

class TestF1EnrollmentPlacementAndSymlinkBypass(_FixtureBase):
    def test_valid_enrollment_records_canonical_identity_and_readonly_mode(self):
        _, fixture_dir, enroll_dir = self.make_workspace()
        enrollment = enroll_dir / "enrollment.json"
        path, store_uuid = hf.initialize_fake_store(
            fixture_dir, enrollment=enrollment
        )
        self.assertEqual(path, fixture_dir / "handoff-receipts.sqlite3")
        self.assertTrue(path.is_file())
        self.assertEqual(stat.S_IMODE(os.lstat(enrollment).st_mode), 0o400)
        record = json.loads(enrollment.read_text(encoding="utf-8"))
        info = os.lstat(path)
        self.assertEqual(
            record,
            {
                "schema": hf.ENROLLMENT_SCHEMA,
                "store_uuid": store_uuid,
                "path": str(path),
                "device": info.st_dev,
                "inode": info.st_ino,
            },
        )

    def test_refuses_enrollment_directly_inside_fixture_directory(self):
        _, fixture_dir, _ = self.make_workspace()
        bad_enrollment = fixture_dir / "enrollment.json"
        with self.assertRaises(ValueError):
            hf.initialize_fake_store(fixture_dir, enrollment=bad_enrollment)
        self.assertEqual(list(fixture_dir.iterdir()), [])
        self.assertFalse(os.path.lexists(bad_enrollment))

    def test_refuses_enrollment_into_fixture_via_symlink_parent(self):
        base, fixture_dir, enroll_dir = self.make_workspace()
        fixture_alias = base / "fixture-link"
        os.symlink(fixture_dir, fixture_alias)
        with self.assertRaises(ValueError):
            hf.initialize_fake_store(
                fixture_dir, enrollment=fixture_alias / "enrollment.json"
            )
        self.assertEqual(list(fixture_dir.iterdir()), [])

        # Symlinked enrollment parent pointing even outside fixture is non-canonical.
        enroll_alias = base / "enroll-link"
        os.symlink(enroll_dir, enroll_alias)
        with self.assertRaises(ValueError):
            hf.initialize_fake_store(
                fixture_dir, enrollment=enroll_alias / "enrollment.json"
            )
        self.assertEqual(list(fixture_dir.iterdir()), [])
        self.assertEqual(list(enroll_dir.iterdir()), [])

    def test_refuses_overwriting_existing_enrollment_file_or_symlink(self):
        base, fixture_dir, enroll_dir = self.make_workspace()
        existing = enroll_dir / "existing.json"
        existing.write_bytes(b"preexisting-enrollment-record")
        with self.assertRaises(ValueError):
            hf.initialize_fake_store(fixture_dir, enrollment=existing)
        self.assertEqual(existing.read_bytes(), b"preexisting-enrollment-record")
        self.assertEqual(list(fixture_dir.iterdir()), [])

        # Dangling symlink at enrollment path is also refused without overwriting.
        dangling = enroll_dir / "dangling.json"
        os.symlink(base / "does-not-exist", dangling)
        with self.assertRaises(ValueError):
            hf.initialize_fake_store(fixture_dir, enrollment=dangling)
        self.assertTrue(dangling.is_symlink())
        self.assertEqual(list(fixture_dir.iterdir()), [])

    def test_refuses_second_store_reusing_existing_enrollment_record(self):
        base, fixture_dir, enroll_dir = self.make_workspace()
        enrollment = enroll_dir / "enrollment.json"
        hf.initialize_fake_store(fixture_dir, enrollment=enrollment)
        original_bytes = enrollment.read_bytes()

        second_fixture = base / "fixture-two"
        second_fixture.mkdir()
        with self.assertRaises(ValueError):
            hf.initialize_fake_store(second_fixture, enrollment=enrollment)
        self.assertEqual(enrollment.read_bytes(), original_bytes)
        self.assertEqual(list(second_fixture.iterdir()), [])

    def test_refuses_non_empty_or_relative_or_symlink_fixture_directory(self):
        base, fixture_dir, enroll_dir = self.make_workspace()
        enrollment = enroll_dir / "enrollment.json"

        # Non-empty fixture directory.
        (fixture_dir / "stray.txt").write_text("occupied", encoding="utf-8")
        with self.assertRaises(ValueError):
            hf.initialize_fake_store(fixture_dir, enrollment=enrollment)
        self.assertFalse(os.path.lexists(enrollment))

        # Relative fixture directory.
        with self.assertRaises(ValueError):
            hf.initialize_fake_store(Path("relative-fixture"), enrollment=enrollment)
        self.assertFalse(os.path.lexists(enrollment))

        # Symlinked fixture directory.
        empty_real = base / "empty-real"
        empty_real.mkdir()
        fixture_link = base / "empty-link"
        os.symlink(empty_real, fixture_link)
        with self.assertRaises(ValueError):
            hf.initialize_fake_store(fixture_link, enrollment=enrollment)
        self.assertFalse(os.path.lexists(enrollment))

        # Relative enrollment path.
        with self.assertRaises(ValueError):
            hf.initialize_fake_store(empty_real, enrollment=Path("enrollment.json"))
        self.assertEqual(list(empty_real.iterdir()), [])


# ── F2: Store-file substitution refusal (Ruling 222) ─────────────────────────

class TestF2StoreFileSubstitutionRefusal(_FixtureBase):
    def test_copied_substitute_with_same_store_uuid_is_refused(self):
        base, _, _, path, store_uuid, fake = self.make_store()
        req1 = _build_request()
        entry = _build_entry()
        first = fake.accept(_encode(req1), entry=_encode(entry))
        self.assertEqual(first.status, "accepted")

        # Keep original inode alive in a holding folder so copy cannot reuse it.
        hold = base / "hold"
        hold.mkdir()
        original_moved = hold / "original.sqlite3"
        orig_stat = os.lstat(path)
        os.rename(path, original_moved)
        shutil.copyfile(original_moved, path)

        sub_stat = os.lstat(path)
        self.assertNotEqual(
            (orig_stat.st_dev, orig_stat.st_ino),
            (sub_stat.st_dev, sub_stat.st_ino),
        )
        self.assertEqual(_read_store_uuid(path), store_uuid)

        before_receipts, before_calls = _read_store_rows(path)
        req2 = _build_request()
        with self.assertLogs(FAKE_LOG, "WARNING") as logs:
            look = fake.lookup(
                tenant_id=req1["tenant_id"],
                attempt_id=req1["attempt_id"],
                request_sha256=_request_sha256(req1),
            )
            acc1 = fake.accept(_encode(req1), entry=_encode(entry))
            acc2 = fake.accept(_encode(req2), entry=_encode(entry))

        self.assertEqual(look, hf.Lookup("unavailable"))
        self.assertEqual(acc1, hf.Lookup("unavailable"))
        self.assertEqual(acc2, hf.Lookup("unavailable"))
        self.assertTrue(
            any("fixture file is not the enrolled store" in m for m in logs.output)
        )
        self.assertEqual(_read_store_rows(path), (before_receipts, before_calls))

        # Restoring the enrolled inode brings back the original receipt cleanly.
        path.unlink()
        os.rename(original_moved, path)
        restored = fake.lookup(
            tenant_id=req1["tenant_id"],
            attempt_id=req1["attempt_id"],
            request_sha256=_request_sha256(req1),
        )
        self.assertEqual(restored.status, "accepted")
        self.assertEqual(
            restored.receipt["receipt_sha256"], first.receipt["receipt_sha256"]
        )

    def test_freshly_reinitialized_store_with_same_store_uuid_cannot_restart_attempt(self):
        base, _, _, path, store_uuid, fake = self.make_store()
        req = _build_request()
        entry = _build_entry()
        first = fake.accept(_encode(req), entry=_encode(entry))
        self.assertEqual(first.status, "accepted")

        # Hold original inode so fresh re-initialization gets a distinct inode.
        hold = base / "hold"
        hold.mkdir()
        os.rename(path, hold / "original.sqlite3")
        hf._create_schema(path, store_uuid, ())
        self.assertEqual(_read_store_uuid(path), store_uuid)

        with self.assertLogs(FAKE_LOG, "WARNING"):
            restarted = fake.accept(_encode(req), entry=_encode(entry))
            looked = fake.lookup(
                tenant_id=req["tenant_id"],
                attempt_id=req["attempt_id"],
                request_sha256=_request_sha256(req),
            )

        self.assertEqual(restarted, hf.Lookup("unavailable"))
        self.assertEqual(looked, hf.Lookup("unavailable"))
        receipts, calls = _read_store_rows(path)
        self.assertEqual(receipts, [])
        self.assertEqual(calls, [])

    def test_symlink_replacing_store_or_tampered_enrollment_record_is_refused(self):
        base, _, enrollment, path, _, fake = self.make_store()
        req = _build_request()
        entry = _build_entry()

        # Symlink pointing at the moved original store file is refused.
        hold = base / "hold"
        hold.mkdir()
        original_moved = hold / "original.sqlite3"
        os.rename(path, original_moved)
        os.symlink(original_moved, path)
        self.assertEqual(
            fake.lookup(
                tenant_id=req["tenant_id"],
                attempt_id=req["attempt_id"],
                request_sha256=_request_sha256(req),
            ),
            hf.Lookup("unavailable"),
        )
        self.assertEqual(
            fake.accept(_encode(req), entry=_encode(entry)),
            hf.Lookup("unavailable"),
        )

        # Restore original file, then tamper enrollment inode alone and device alone.
        path.unlink()
        os.rename(original_moved, path)
        original_record = json.loads(enrollment.read_text(encoding="utf-8"))
        for field in ("inode", "device"):
            with self.subTest(tampered_field=field):
                tampered = dict(original_record)
                tampered[field] += 1
                os.chmod(enrollment, 0o600)
                enrollment.write_bytes(_encode(tampered))
                os.chmod(enrollment, 0o400)
                with self.assertLogs(FAKE_LOG, "WARNING"):
                    self.assertEqual(
                        fake.lookup(
                            tenant_id=req["tenant_id"],
                            attempt_id=req["attempt_id"],
                            request_sha256=_request_sha256(req),
                        ),
                        hf.Lookup("unavailable"),
                    )
                    self.assertEqual(
                        fake.accept(_encode(req), entry=_encode(entry)),
                        hf.Lookup("unavailable"),
                    )
        self.assertEqual(_read_store_rows(path), ([], []))


# ── F3: POSIX FIFO hang refusal ──────────────────────────────────────────────

class TestF3PosixFifoHangRefusal(_FixtureBase):
    def test_fifo_at_enrollment_path_returns_unavailable_immediately(self):
        base, _, _, path, store_uuid, _ = self.make_store()
        fifo = base / "fifo-enrollment.json"
        os.mkfifo(fifo)
        fake = hf.GovernedHandoffFake(path, store_uuid=store_uuid, enrollment=fifo)
        req = _build_request()
        entry = _build_entry()
        before = _read_store_rows(path)

        def call_both():
            return (
                fake.lookup(
                    tenant_id=req["tenant_id"],
                    attempt_id=req["attempt_id"],
                    request_sha256=_request_sha256(req),
                ),
                fake.accept(_encode(req), entry=_encode(entry)),
            )

        with self.assertLogs(FAKE_LOG, "WARNING") as logs:
            waited, box = _run_without_blocking(call_both, fifo)

        self.assertFalse(waited, "fake blocked on POSIX FIFO at enrollment path")
        self.assertNotIn("error", box)
        self.assertEqual(
            box["result"], (hf.Lookup("unavailable"), hf.Lookup("unavailable"))
        )
        self.assertEqual(len(logs.output), 2)
        self.assertEqual(_read_store_rows(path), before)

    def test_fifo_as_journal_sibling_returns_unavailable_immediately(self):
        _, _, _, path, _, fake = self.make_store()
        journal_fifo = Path(f"{path}-journal")
        os.mkfifo(journal_fifo)
        req = _build_request()
        entry = _build_entry()
        before = _read_store_rows(path)

        def call_both():
            return (
                fake.lookup(
                    tenant_id=req["tenant_id"],
                    attempt_id=req["attempt_id"],
                    request_sha256=_request_sha256(req),
                ),
                fake.accept(_encode(req), entry=_encode(entry)),
            )

        with self.assertLogs(FAKE_LOG, "WARNING") as logs:
            waited, box = _run_without_blocking(call_both, journal_fifo)

        self.assertFalse(waited, "fake blocked on POSIX FIFO at -journal sibling")
        self.assertNotIn("error", box)
        self.assertEqual(
            box["result"], (hf.Lookup("unavailable"), hf.Lookup("unavailable"))
        )
        self.assertEqual(len(logs.output), 2)
        self.assertEqual(_read_store_rows(path), before)

    def test_fifo_as_wal_sibling_returns_unavailable_immediately(self):
        _, _, _, path, _, fake = self.make_store()
        wal_fifo = Path(f"{path}-wal")
        os.mkfifo(wal_fifo)
        req = _build_request()
        entry = _build_entry()

        def call_accept():
            return fake.accept(_encode(req), entry=_encode(entry))

        with self.assertLogs(FAKE_LOG, "WARNING"):
            waited, box = _run_without_blocking(call_accept, wal_fifo)

        self.assertFalse(waited, "fake blocked on POSIX FIFO at -wal sibling")
        self.assertNotIn("error", box)
        self.assertEqual(box["result"], hf.Lookup("unavailable"))

    def test_fifo_as_shm_sibling_returns_unavailable_immediately(self):
        _, _, _, path, _, fake = self.make_store()
        shm_fifo = Path(f"{path}-shm")
        os.mkfifo(shm_fifo)
        req = _build_request()
        entry = _build_entry()
        before = _read_store_rows(path)

        def call_both():
            return (
                fake.lookup(
                    tenant_id=req["tenant_id"],
                    attempt_id=req["attempt_id"],
                    request_sha256=_request_sha256(req),
                ),
                fake.accept(_encode(req), entry=_encode(entry)),
            )

        with self.assertLogs(FAKE_LOG, "WARNING") as logs:
            waited, box = _run_without_blocking(call_both, shm_fifo)

        self.assertFalse(waited, "fake blocked on POSIX FIFO at -shm sibling")
        self.assertNotIn("error", box)
        self.assertEqual(
            box["result"], (hf.Lookup("unavailable"), hf.Lookup("unavailable"))
        )
        self.assertEqual(len(logs.output), 2)
        self.assertEqual(_read_store_rows(path), before)


# ── F4: Hostile sibling-file injection & WAL downgrade refusal ───────────────

class TestF4HostileSiblingsAndWalDowngradeRefusal(_FixtureBase):
    def test_wal_and_shm_siblings_are_refused(self):
        for suffix in ("-wal", "-shm"):
            with self.subTest(sibling=suffix):
                _, _, _, path, _, fake = self.make_store()
                sibling = Path(f"{path}{suffix}")
                sibling.write_bytes(b"")
                req = _build_request()
                entry = _build_entry()

                with self.assertLogs(FAKE_LOG, "WARNING"):
                    look = fake.lookup(
                        tenant_id=req["tenant_id"],
                        attempt_id=req["attempt_id"],
                        request_sha256=_request_sha256(req),
                    )
                    acc = fake.accept(_encode(req), entry=_encode(entry))

                self.assertEqual(look, hf.Lookup("unavailable"))
                self.assertEqual(acc, hf.Lookup("unavailable"))
                self.assertEqual(_read_store_rows(path), ([], []))

    def test_symlink_and_directory_journal_siblings_are_refused(self):
        # Symlink to a real regular file: lstat must refuse even though stat sees S_ISREG.
        with self.subTest(journal_kind="symlink-to-regular-file"):
            base, _, _, path, _, fake = self.make_store()
            decoy = base / "decoy-journal"
            decoy.write_bytes(b"")
            os.symlink(decoy, f"{path}-journal")
            req = _build_request()
            entry = _build_entry()
            with self.assertLogs(FAKE_LOG, "WARNING"):
                self.assertEqual(
                    fake.lookup(
                        tenant_id=req["tenant_id"],
                        attempt_id=req["attempt_id"],
                        request_sha256=_request_sha256(req),
                    ),
                    hf.Lookup("unavailable"),
                )
                self.assertEqual(
                    fake.accept(_encode(req), entry=_encode(entry)),
                    hf.Lookup("unavailable"),
                )
            self.assertEqual(_read_store_rows(path), ([], []))

        with self.subTest(journal_kind="directory"):
            _, _, _, path, _, fake = self.make_store()
            os.mkdir(f"{path}-journal")
            req = _build_request()
            entry = _build_entry()
            with self.assertLogs(FAKE_LOG, "WARNING"):
                self.assertEqual(
                    fake.lookup(
                        tenant_id=req["tenant_id"],
                        attempt_id=req["attempt_id"],
                        request_sha256=_request_sha256(req),
                    ),
                    hf.Lookup("unavailable"),
                )
                self.assertEqual(
                    fake.accept(_encode(req), entry=_encode(entry)),
                    hf.Lookup("unavailable"),
                )
            self.assertEqual(_read_store_rows(path), ([], []))

    def test_sqlite_wal_mode_downgrade_refused_even_without_sibling_files(self):
        _, _, _, path, _, fake = self.make_store()
        mode = _switch_to_wal_without_siblings(path)
        self.assertEqual(mode, "wal")
        self.assertFalse(os.path.lexists(f"{path}-wal"))
        self.assertFalse(os.path.lexists(f"{path}-shm"))

        req = _build_request()
        entry = _build_entry()
        self.assertEqual(
            fake.lookup(
                tenant_id=req["tenant_id"],
                attempt_id=req["attempt_id"],
                request_sha256=_request_sha256(req),
            ),
            hf.Lookup("unavailable"),
        )
        self.assertEqual(
            fake.accept(_encode(req), entry=_encode(entry)),
            hf.Lookup("unavailable"),
        )
        self.assertEqual(_read_store_rows(path), ([], []))


# ── F5: Fictional-only egress & closed-protocol gate ─────────────────────────

class TestF5FictionalEgressAndClosedProtocolGate(_FixtureBase):
    def test_send_always_raises_send_refused(self):
        _, _, _, _, _, fake = self.make_store()
        self.assertEqual(fake.wire, "governed_handoff_fake")
        with self.assertRaises(SendRefused):
            fake.send(
                endpoint="555-0142",
                body="Fictional ordinary SMS attempt",
                client_ref="fictional-client-ref",
            )

    def test_fictional_endpoint_boundaries_and_rejections(self):
        _, _, _, path, _, fake = self.make_store()
        entry_bytes = _encode(_build_entry())

        # Positive controls at both ends of 555-01xx (handoff contact position).
        for req in (
            _build_request(endpoint="555-0100"),
            _build_request(endpoint="555-0199"),
        ):
            self.assertIsInstance(hf.canonical_request(_encode(req)), bytes)

        # Strictly fictional rejected endpoints (malformed phone shapes built at
        # run time per test_dialable_fictional_numbers; zero 10-digit numbers).
        rejected_endpoints = (
            "555-0200",
            "+1" + "555" + "0142",
            "555-" + "0142" + " ",
            " " + "555-" + "0142",
            "000-0000",
            "555-010",
            "555-01000",
            "",
        )
        for bad_endpoint in rejected_endpoints:
            with self.subTest(endpoint=bad_endpoint):
                req = _build_request(endpoint=bad_endpoint)
                raw = _encode(req)
                with self.assertRaises(ValueError):
                    hf.canonical_request(raw)
                self.assertEqual(
                    fake.accept(raw, entry=entry_bytes), hf.Lookup("conflict")
                )
        self.assertEqual(_read_store_rows(path), ([], []))

    def test_rendered_text_and_rendered_sha256_integrity(self):
        _, _, _, path, _, fake = self.make_store()
        entry_bytes = _encode(_build_entry())

        # Mismatched rendered_sha256.
        bad_hash_req = _build_request(
            rendered_sha256=hashlib.sha256(b"different-text").hexdigest()
        )
        with self.assertRaises(ValueError):
            hf.canonical_request(_encode(bad_hash_req))
        self.assertEqual(
            fake.accept(_encode(bad_hash_req), entry=entry_bytes),
            hf.Lookup("conflict"),
        )

        # Altered rendered_text even with matching rendered_sha256.
        card, report = str(uuid4()), str(uuid4())
        altered = (
            f"Fictional emergency handoff for card {card}; report {report}. "
            "Altered safety instructions."
        )
        altered_req = _build_request(rendered_text=altered)
        with self.assertRaises(ValueError):
            hf.canonical_request(_encode(altered_req))
        self.assertEqual(
            fake.accept(_encode(altered_req), entry=entry_bytes),
            hf.Lookup("conflict"),
        )

        # Uppercase UUID inside rendered_text breaks the fixed canonical template.
        upper_text = (
            f"Fictional emergency handoff for card {card.upper()}; "
            f"report {report}. Use the campus manual safety protocol."
        )
        upper_req = _build_request(rendered_text=upper_text)
        with self.assertRaises(ValueError):
            hf.canonical_request(_encode(upper_req))
        self.assertEqual(
            fake.accept(_encode(upper_req), entry=entry_bytes),
            hf.Lookup("conflict"),
        )
        self.assertEqual(_read_store_rows(path), ([], []))

    def test_contact_index_bounds_and_bool_rejection(self):
        _, _, _, path, _, fake = self.make_store()
        entry_bytes = _encode(_build_entry())

        for valid_index in (0, 1, 2, 3):
            req = _build_request(contact_index=valid_index)
            self.assertIsInstance(hf.canonical_request(_encode(req)), bytes)

        for bad_index in (-1, 4, True, False, 1.0, "0"):
            with self.subTest(contact_index=bad_index):
                req = _build_request()
                req["contact_index"] = bad_index
                raw = _encode(req)
                with self.assertRaises(ValueError):
                    hf.canonical_request(raw)
                self.assertEqual(
                    fake.accept(raw, entry=entry_bytes), hf.Lookup("conflict")
                )
        self.assertEqual(_read_store_rows(path), ([], []))

    def test_json_hygiene_duplicate_keys_nonfinite_nesting_and_shape(self):
        _, _, _, path, _, fake = self.make_store()
        base_req = _build_request()
        base_entry = _build_entry()
        valid_entry_bytes = _encode(base_entry)
        valid_req_bytes = _encode(base_req)

        # Duplicate JSON key in request.
        dup_req = valid_req_bytes[:-1] + b',"endpoint":"555-0142"}'
        with self.assertRaises(ValueError):
            hf.canonical_request(dup_req)
        self.assertEqual(
            fake.accept(dup_req, entry=valid_entry_bytes), hf.Lookup("conflict")
        )

        # Duplicate JSON key in entry.
        dup_entry = valid_entry_bytes[:-1] + b',"lease_generation":1}'
        with self.assertRaises(ValueError):
            hf.canonical_entry(dup_entry)
        self.assertEqual(
            fake.accept(valid_req_bytes, entry=dup_entry), hf.Lookup("conflict")
        )

        # NaN / Infinity / -Infinity scalars.
        for constant in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(nonfinite=constant):
                bad_req = valid_req_bytes.replace(
                    b'"contact_index":0',
                    f'"contact_index":{constant}'.encode("ascii"),
                )
                with self.assertRaises(ValueError):
                    hf.canonical_request(bad_req)
                self.assertEqual(
                    fake.accept(bad_req, entry=valid_entry_bytes),
                    hf.Lookup("conflict"),
                )
                bad_entry = valid_entry_bytes.replace(
                    b'"version":1',
                    f'"version":{constant}'.encode("ascii"),
                )
                with self.assertRaises(ValueError):
                    hf.canonical_entry(bad_entry)
                self.assertEqual(
                    fake.accept(valid_req_bytes, entry=bad_entry),
                    hf.Lookup("conflict"),
                )

        # Nesting boundary: root(0) -> entry_epoch(1) -> 19 dicts = depth 20 (allowed);
        # 20 dicts = depth 21 > 20 (rejected).
        nested_ok: dict = {"leaf": 1}
        for _ in range(18):
            nested_ok = {"n": nested_ok}
        self.assertIsInstance(
            hf.canonical_entry(_encode(_build_entry(entry_epoch=nested_ok))),
            bytes,
        )
        nested_deep = {"n": nested_ok}
        deep_entry = _encode(_build_entry(entry_epoch=nested_deep))
        with self.assertRaises(ValueError):
            hf.canonical_entry(deep_entry)
        self.assertEqual(
            fake.accept(valid_req_bytes, entry=deep_entry), hf.Lookup("conflict")
        )

        # Extra and missing request keys.
        extra_req = dict(base_req, unexpected="nope")
        with self.assertRaises(ValueError):
            hf.canonical_request(_encode(extra_req))
        self.assertEqual(
            fake.accept(_encode(extra_req), entry=valid_entry_bytes),
            hf.Lookup("conflict"),
        )

        missing_req = dict(base_req)
        missing_req.pop("endpoint")
        with self.assertRaises(ValueError):
            hf.canonical_request(_encode(missing_req))
        self.assertEqual(
            fake.accept(_encode(missing_req), entry=valid_entry_bytes),
            hf.Lookup("conflict"),
        )

        self.assertEqual(_read_store_rows(path), ([], []))

    def test_canonical_entry_rejects_bad_lease_generation_and_empty_epoch(self):
        _, _, _, path, _, fake = self.make_store()
        valid_req_bytes = _encode(_build_request())

        for bad_gen in (0, -1, True, False, 1.5, "1"):
            with self.subTest(lease_generation=bad_gen):
                entry = _build_entry()
                entry["lease_generation"] = bad_gen
                raw = _encode(entry)
                with self.assertRaises(ValueError):
                    hf.canonical_entry(raw)
                self.assertEqual(
                    fake.accept(valid_req_bytes, entry=raw), hf.Lookup("conflict")
                )

        for bad_epoch in ({}, [], "epoch", None):
            with self.subTest(entry_epoch=bad_epoch):
                entry = _build_entry()
                entry["entry_epoch"] = bad_epoch
                raw = _encode(entry)
                with self.assertRaises(ValueError):
                    hf.canonical_entry(raw)
                self.assertEqual(
                    fake.accept(valid_req_bytes, entry=raw), hf.Lookup("conflict")
                )

        self.assertEqual(_read_store_rows(path), ([], []))


# ── F6: Idempotent replay vs conflicting-payload conflict ────────────────────

class TestF6IdempotentReplayVsConflict(_FixtureBase):
    def test_idempotent_replay_returns_identical_receipt_and_records_replay_call(self):
        _, _, _, path, store_uuid, fake = self.make_store()
        req = _build_request()
        entry = _build_entry()
        req_digest = _request_sha256(req)

        self.assertEqual(
            fake.lookup(
                tenant_id=req["tenant_id"],
                attempt_id=req["attempt_id"],
                request_sha256=req_digest,
            ),
            hf.Lookup("not_seen"),
        )

        first = fake.accept(_encode(req), entry=_encode(entry))
        self.assertEqual(first.status, "accepted")
        self.assertFalse(first.replay)
        self.assertIsNotNone(first.receipt)
        self.assertEqual(first.receipt["store_uuid"], store_uuid)
        self.assertEqual(first.receipt["request_sha256"], req_digest)
        self.assertEqual(
            first.receipt["accepted_at_fake"], first.receipt["decided_at_fake"]
        )
        self.assertEqual(
            first.receipt["entry"]["backend_decided_at"],
            first.receipt["decided_at_fake"],
        )

        # Verify receipt_sha256 matches canonical bare receipt.
        bare = dict(first.receipt)
        claimed_sha = bare.pop("receipt_sha256")
        self.assertEqual(
            hashlib.sha256(_encode(bare)).hexdigest(), claimed_sha
        )

        # Re-submit identical logical request encoded with non-canonical spacing/order.
        non_canonical = json.dumps(req, sort_keys=False, indent=2).encode("utf-8")
        second = fake.accept(non_canonical, entry=_encode(_build_entry(lease_generation=2)))
        self.assertEqual(second.status, "accepted")
        self.assertTrue(second.replay)
        self.assertEqual(second.receipt, first.receipt)
        self.assertEqual(
            second.receipt["receipt_sha256"], first.receipt["receipt_sha256"]
        )

        receipts, calls = _read_store_rows(path)
        self.assertEqual(len(receipts), 1)
        self.assertEqual([c[3] for c in calls], ["accepted", "replay"])

        looked = fake.lookup(
            tenant_id=req["tenant_id"],
            attempt_id=req["attempt_id"],
            request_sha256=req_digest,
        )
        self.assertEqual(looked.status, "accepted")
        self.assertFalse(looked.replay)
        self.assertEqual(looked.receipt, first.receipt)

    def test_conflicting_payload_and_lookup_sha_mismatch_return_conflict_without_overwrite(self):
        _, _, _, path, _, fake = self.make_store()
        req = _build_request(endpoint="555-0142", contact_index=0)
        entry = _build_entry()
        first = fake.accept(_encode(req), entry=_encode(entry))
        self.assertEqual(first.status, "accepted")
        original_sha = _request_sha256(req)

        # Same (tenant_id, attempt_id) with different endpoint.
        diff_endpoint = dict(req, endpoint="555-0143")
        self.assertEqual(
            fake.accept(_encode(diff_endpoint), entry=_encode(entry)),
            hf.Lookup("conflict"),
        )

        # Same (tenant_id, attempt_id) with different contact_index.
        diff_index = dict(req, contact_index=1)
        self.assertEqual(
            fake.accept(_encode(diff_index), entry=_encode(entry)),
            hf.Lookup("conflict"),
        )

        # lookup() with mismatched request_sha256 returns Lookup("conflict").
        self.assertEqual(
            fake.lookup(
                tenant_id=req["tenant_id"],
                attempt_id=req["attempt_id"],
                request_sha256=_request_sha256(diff_endpoint),
            ),
            hf.Lookup("conflict"),
        )

        # Original receipt and call history remain untouched (no overwrite).
        receipts, calls = _read_store_rows(path)
        self.assertEqual(len(receipts), 1)
        self.assertEqual(receipts[0][3], original_sha)
        self.assertEqual([c[3] for c in calls], ["accepted"])
        looked = fake.lookup(
            tenant_id=req["tenant_id"],
            attempt_id=req["attempt_id"],
            request_sha256=original_sha,
        )
        self.assertEqual(looked.status, "accepted")
        self.assertEqual(
            looked.receipt["receipt_sha256"], first.receipt["receipt_sha256"]
        )


# ── F7: Refused contact refs & SQLite immutability-trigger tamper ────────────

class TestF7RefusedContactRefsAndImmutabilityTamper(_FixtureBase):
    def test_refused_contact_ref_sets_accepted_at_fake_none_and_replays_refused(self):
        _, _, _, path, _, fake = self.make_store(
            refused_contact_refs=("fictional-refused-desk",)
        )
        entry = _build_entry()

        refused_req = _build_request(contact_ref="fictional-refused-desk")
        first = fake.accept(_encode(refused_req), entry=_encode(entry))
        self.assertEqual(first.status, "refused")
        self.assertFalse(first.replay)
        self.assertEqual(first.receipt["outcome"], "refused")
        self.assertIsNone(first.receipt["accepted_at_fake"])
        self.assertIsNotNone(first.receipt["decided_at_fake"])
        self.assertEqual(
            first.receipt["entry"]["backend_decided_at"],
            first.receipt["decided_at_fake"],
        )

        # Replay of refused contact keeps refused outcome and accepted_at_fake=None.
        replay = fake.accept(_encode(refused_req), entry=_encode(entry))
        self.assertEqual(replay.status, "refused")
        self.assertTrue(replay.replay)
        self.assertEqual(replay.receipt, first.receipt)
        self.assertIsNone(replay.receipt["accepted_at_fake"])

        # Allowed contact on the same store is accepted with accepted_at_fake == decided_at_fake.
        ok_req = _build_request(contact_ref="fictional-safety-desk")
        accepted = fake.accept(_encode(ok_req), entry=_encode(entry))
        self.assertEqual(accepted.status, "accepted")
        self.assertFalse(accepted.replay)
        self.assertIsNotNone(accepted.receipt["accepted_at_fake"])
        self.assertEqual(
            accepted.receipt["accepted_at_fake"],
            accepted.receipt["decided_at_fake"],
        )

        _, calls = _read_store_rows(path)
        self.assertEqual([c[3] for c in calls], ["refused", "replay", "accepted"])

    def test_direct_update_and_delete_on_all_tables_refused_by_triggers(self):
        _, _, _, path, _, fake = self.make_store()
        req = _build_request()
        first = fake.accept(_encode(req), entry=_encode(_build_entry()))
        self.assertEqual(first.status, "accepted")

        mutating_statements = (
            ("store_update", "UPDATE store SET version = 2"),
            ("store_delete", "DELETE FROM store"),
            ("receipts_update", "UPDATE receipts SET request_sha256 = '0'"),
            ("receipts_delete", "DELETE FROM receipts"),
            ("calls_update", "UPDATE calls SET observation = 'refused'"),
            ("calls_delete", "DELETE FROM calls"),
        )
        for label, sql in mutating_statements:
            with self.subTest(mutation=label):
                with self.assertRaises(sqlite3.IntegrityError) as ctx:
                    _sql_exec(path, sql)
                self.assertIn("immutable fake history", str(ctx.exception))

        # Store still intact and readable after refused tamper attempts.
        looked = fake.lookup(
            tenant_id=req["tenant_id"],
            attempt_id=req["attempt_id"],
            request_sha256=_request_sha256(req),
        )
        self.assertEqual(looked.status, "accepted")
        self.assertEqual(
            looked.receipt["receipt_sha256"], first.receipt["receipt_sha256"]
        )

    def test_dropping_any_immutability_trigger_causes_unavailable(self):
        for trigger in sorted(hf._TRIGGERS):
            with self.subTest(dropped_trigger=trigger):
                _, _, _, path, _, fake = self.make_store()
                _sql_exec(path, f"DROP TRIGGER {trigger}")
                req = _build_request()
                self.assertEqual(
                    fake.lookup(
                        tenant_id=req["tenant_id"],
                        attempt_id=req["attempt_id"],
                        request_sha256=_request_sha256(req),
                    ),
                    hf.Lookup("unavailable"),
                )
                self.assertEqual(
                    fake.accept(_encode(req), entry=_encode(_build_entry())),
                    hf.Lookup("unavailable"),
                )

    def test_adding_extra_table_causes_unavailable(self):
        _, _, _, path, _, fake = self.make_store()
        _sql_exec(path, "CREATE TABLE rogue_table (id INTEGER PRIMARY KEY)")
        req = _build_request()
        self.assertEqual(
            fake.lookup(
                tenant_id=req["tenant_id"],
                attempt_id=req["attempt_id"],
                request_sha256=_request_sha256(req),
            ),
            hf.Lookup("unavailable"),
        )
        self.assertEqual(
            fake.accept(_encode(req), entry=_encode(_build_entry())),
            hf.Lookup("unavailable"),
        )


if __name__ == "__main__":
    unittest.main()
