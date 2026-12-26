"""Regression tests for #2758 (alert_port strict JSON & receipt validation)
and #2759 (beat_watch atomic init, strict config JSON, symlink/0o600 hardening).
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import socket
import sqlite3
import stat
import tempfile
import threading
import time
import unittest
from unittest import mock

from packages.spine.operations import alert_port

FICTIONAL_TENANT = '00000000-0000-4000-8000-000000002758'
_REAL_SQLITE_OPEN = sqlite3.connect


def _open_local_sqlite(*args, **kwargs):
    """Open a local fixture SQLite file (distinct from PostgreSQL connections)."""
    return _REAL_SQLITE_OPEN(*args, **kwargs)


class _SubStr(str):
    """Exact-type check witness: a str subclass that compares equal to str."""


class _SocketPairConnector:
    """Thin AF_UNIX socket wrapper for FictionalLocalPort.submit() using a real
    kernel AF_UNIX socketpair without binding a host filesystem path."""

    def __init__(self, client_sock: socket.socket):
        self._sock = client_sock
        self.connected_to: str | None = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self._sock.close()

    def settimeout(self, timeout):
        self._sock.settimeout(timeout)

    def connect(self, path):
        self.connected_to = path

    def sendall(self, data):
        self._sock.sendall(data)

    def recv(self, size):
        return self._sock.recv(size)


def _sample_message():
    return dict(
        message_id='msg-2758-fictional-1',
        episode_id='ep-2758-fictional-1',
        kind='opening',
        boundary=alert_port.BOUNDARY,
        reason='no_completed_beat_recorded',
    )


def _valid_receipt(message, receiver_id='fictional-receiver-2758', receipt_id='rcpt-2758-valid'):
    return dict(
        boundary=alert_port.BOUNDARY,
        receiver_id=receiver_id,
        message_id=message['message_id'],
        episode_id=message['episode_id'],
        payload_sha256=alert_port.payload_digest(message),
        receipt_id=receipt_id,
    )


def _read_line_from_bytes(raw: bytes):
    client, server = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        def _send():
            try:
                server.sendall(raw)
            finally:
                server.close()

        thread = threading.Thread(target=_send, daemon=True)
        thread.start()
        try:
            return alert_port.read_line(client, time.monotonic() + 60.0)
        finally:
            thread.join(timeout=2.0)
    finally:
        client.close()


def _submit_with_raw_reply(message, receiver_id: str, raw_reply: bytes):
    client, server = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    wrapper = _SocketPairConnector(client)

    def _serve():
        try:
            # Consume the outgoing single-line request before sending raw_reply.
            buf = bytearray()
            server.settimeout(60.0)
            while b'\n' not in buf:
                chunk = server.recv(4096)
                if not chunk:
                    break
                buf.extend(chunk)
            server.sendall(raw_reply)
        finally:
            server.close()

    thread = threading.Thread(target=_serve, daemon=True)
    thread.start()
    try:
        port = alert_port.FictionalLocalPort('/tmp/fictional-2758.sock', receiver_id, 60.0)
        with mock.patch.object(alert_port.socket, 'socket', return_value=wrapper):
            return port.submit(message)
    finally:
        thread.join(timeout=2.0)


class AlertPort2758Tests(unittest.TestCase):
    def test_read_line_rejects_duplicate_json_keys(self):
        cases = (
            b'{"outcome":"refused","outcome":"accepted"}\n',
            b'{"outcome":"accepted","receipt":{"receipt_id":"a","receipt_id":"b"}}\n',
        )
        for frame in cases:
            with self.subTest(frame=frame):
                with self.assertRaises(ValueError):
                    _read_line_from_bytes(frame)

    def test_submit_rejects_duplicate_key_split_brain_reply(self):
        message = _sample_message()
        receiver_id = 'fictional-receiver-2758'
        receipt = _valid_receipt(message, receiver_id=receiver_id)
        # Split-brain payload: second outcome wins under bare json.loads.
        inner = json.dumps(receipt, separators=(',', ':'))
        frame = (
            '{"outcome":"refused","reason":"temporary_refusal",'
            f'"outcome":"accepted","receipt":{inner}}}\n'
        ).encode('utf-8')
        outcome = _submit_with_raw_reply(message, receiver_id, frame)
        self.assertEqual(outcome.kind, 'unknown')
        self.assertIsNone(outcome.receipt)

    def test_read_line_rejects_non_finite_numbers_and_lone_surrogates(self):
        bad_frames = (
            b'{"v":NaN}\n',
            b'{"v":Infinity}\n',
            b'{"v":-Infinity}\n',
            b'{"v":1e309}\n',
            b'{"outcome":"accepted","receipt":{"receipt_id":"\\ud800"}}\n',
            b'{"\\udc00":"value"}\n',
            b'{"bad":"\xed\xa0\x80"}\n',
        )
        for frame in bad_frames:
            with self.subTest(frame=frame):
                with self.assertRaises(ValueError):
                    _read_line_from_bytes(frame)

        # Valid surrogate pair decodes cleanly to an astral Unicode scalar.
        decoded = _read_line_from_bytes(b'{"emoji":"\\uD83D\\uDE00"}\n')
        self.assertEqual(decoded, {'emoji': '\U0001f600'})

    def test_read_line_and_submit_reject_deep_nesting_without_crash(self):
        deep_arrays = b'[' * 25000 + b']' * 25000 + b'\n'
        deep_objects = b'{"a":' * 10000 + b'1' + b'}' * 10000 + b'\n'
        over_limit = b'[' * 65 + b']' * 65 + b'\n'
        self.assertLessEqual(len(deep_arrays), alert_port.MAX_BYTES)
        self.assertLessEqual(len(deep_objects), alert_port.MAX_BYTES)
        for frame in (deep_arrays, deep_objects, over_limit):
            with self.subTest(size=len(frame)):
                with self.assertRaises(ValueError):
                    _read_line_from_bytes(frame)

        # Braces inside a string literal do not count as container nesting.
        braces_in_string = ('{"text":"' + ('{' * 120) + '\\"}"}\n').encode('utf-8')
        self.assertEqual(_read_line_from_bytes(braces_in_string)['text'], ('{' * 120) + '"}')

        # Deeply nested frame over the wire yields Outcome('unknown', ...), never crashes.
        message = _sample_message()
        outcome = _submit_with_raw_reply(message, 'fictional-receiver-2758', deep_arrays)
        self.assertEqual(outcome.kind, 'unknown')
        self.assertEqual(outcome.reason, 'local_boundary_unavailable_or_invalid')
        self.assertIsNone(outcome.receipt)

        # Defense in depth: direct RecursionError inside read_line is also caught.
        client, server = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
        wrapper = _SocketPairConnector(client)
        try:
            port = alert_port.FictionalLocalPort('/tmp/fictional-2758.sock', 'fictional-receiver-2758', 1.0)
            with (mock.patch.object(alert_port.socket, 'socket', return_value=wrapper),
                  mock.patch.object(alert_port, 'read_line', side_effect=RecursionError('simulated'))):
                result = port.submit(message)
            self.assertEqual(result.kind, 'unknown')
            self.assertEqual(result.reason, 'local_boundary_unavailable_or_invalid')
        finally:
            server.close()

    def test_validate_receipt_rejects_unscreened_receipt_id(self):
        message = _sample_message()
        receiver_id = 'fictional-receiver-2758'
        bad_ids = (
            '',
            '   ',
            ' rcpt-2758-padded ',
            '\t',
            '\u200b',
            'rcpt\u200b1',
            '\u200d',
            '\ufeff',
            'rcpt\x001',
            'rcpt\r\n1',
            'rcpt\n1',
            'rcpt\x1b[31m1',
            'rcpt\u20281',
            'rcpt\u20291',
            'rcpt\u202e1',
            'rcpt\u20661',
            'rcpt\u20691',
            'rcpt\ud8001',
            _SubStr('rcpt-2758-valid'),
            12345,
            None,
            ['rcpt-2758-valid'],
            'r' * 257,
        )
        for bad_id in bad_ids:
            with self.subTest(receipt_id=repr(bad_id)):
                receipt = _valid_receipt(message, receiver_id=receiver_id, receipt_id=bad_id)
                outcome = alert_port.validate_receipt(
                    dict(outcome='accepted', receipt=receipt), message, receiver_id,
                )
                self.assertEqual(outcome.kind, 'unknown')
                self.assertEqual(outcome.reason, 'invalid_receipt')
                self.assertIsNone(outcome.receipt)

    def test_validate_receipt_enforces_closed_six_field_allowlist_and_exact_types(self):
        message = _sample_message()
        receiver_id = 'fictional-receiver-2758'
        valid = _valid_receipt(message, receiver_id=receiver_id)

        # Extra unallowlisted key inside receipt is refused.
        extra_receipt = {**valid, 'injected_key': 'smuggled'}
        outcome = alert_port.validate_receipt(
            dict(outcome='accepted', receipt=extra_receipt), message, receiver_id,
        )
        self.assertEqual(outcome.kind, 'unknown')
        self.assertEqual(outcome.reason, 'invalid_receipt')
        self.assertIsNone(outcome.receipt)

        # Extra unallowlisted key on top-level accepted or refused reply is refused.
        self.assertEqual(
            alert_port.validate_receipt(
                dict(outcome='accepted', receipt=valid, extra='smuggled'), message, receiver_id,
            ).kind,
            'unknown',
        )
        self.assertEqual(
            alert_port.validate_receipt(
                dict(outcome='refused', reason='temporary_refusal', extra='smuggled'), message, receiver_id,
            ).kind,
            'unknown',
        )

        # str subclasses in any identity field are refused.
        for key in ('boundary', 'receiver_id', 'message_id', 'episode_id', 'payload_sha256'):
            with self.subTest(subclass_field=key):
                spoofed = {**valid, key: _SubStr(valid[key])}
                res = alert_port.validate_receipt(
                    dict(outcome='accepted', receipt=spoofed), message, receiver_id,
                )
                self.assertEqual(res.kind, 'unknown')
                self.assertEqual(res.reason, 'receipt_identity_mismatch')

        # Valid receipt returns a fresh closed 6-field dict (not the caller's dict).
        accepted = alert_port.validate_receipt(
            dict(outcome='accepted', receipt=valid), message, receiver_id,
        )
        self.assertEqual(accepted.kind, 'accepted')
        self.assertEqual(accepted.reason, 'accepted_at_fictional_boundary')
        self.assertEqual(
            set(accepted.receipt.keys()),
            {'boundary', 'receiver_id', 'message_id', 'episode_id', 'payload_sha256', 'receipt_id'},
        )
        self.assertIsNot(accepted.receipt, valid)
        valid['mutated'] = 'after'
        self.assertNotIn('mutated', accepted.receipt)

    def test_validate_receipt_rejects_invisible_unicode_blanks_fillers_and_variation_selectors(self):
        message = _sample_message()
        receiver_id = 'fictional-receiver-2758'
        invisible_ids = (
            '\U00016fe4',
            '\U0001bc9d',
            '\U00013441',
            '\U00013442',
            '\U0001d159',
            '\u2800',
            '\u3164',
            '\uffa0',
            '\u115f',
            '\u1160',
            '\u034f',
            '\ufe0f',
            '\u2800rcpt',
            'rcpt\ufe0f',
            'rcpt\u034f1',
            'rcpt\u3164',
            '\u17b4',
            '\u17b5',
            '\u180b',
            '\u180f',
            '\U000e0100rcpt',
        )
        for bad_id in invisible_ids:
            with self.subTest(receipt_id=repr(bad_id)):
                receipt = _valid_receipt(message, receiver_id=receiver_id, receipt_id=bad_id)
                outcome = alert_port.validate_receipt(
                    dict(outcome='accepted', receipt=receipt), message, receiver_id,
                )
                self.assertEqual(outcome.kind, 'unknown')
                self.assertEqual(outcome.reason, 'invalid_receipt')
                self.assertIsNone(outcome.receipt)


class BeatWatch2759Tests(unittest.TestCase):
    def setUp(self):
        from packages.spine.operations import beat_watch as bw
        self.bw = bw
        self.temp = tempfile.TemporaryDirectory(prefix='bw2759-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.state_dir = self.root / 'state'
        self.state_dir.mkdir()
        self.config_path = self.root / 'config.json'

    def _raw_config(self, state_dir: Path | None = None):
        target = state_dir or self.state_dir
        return dict(
            observer_id='fictional-observer-2759',
            tenant_id=FICTIONAL_TENANT,
            configured_generation='fictional-gen-2759',
            enabled=True,
            expected_since='2026-01-01T00:00:00+00:00',
            mode='observation_only',
            state_dir=str(target),
            policy=dict(
                policy_id='fictional-2759-v1',
                poll_seconds=0.2,
                stale_seconds=5.0,
                corroboration_seconds=1.0,
                startup_grace_seconds=5.0,
                clock_tolerance_seconds=0.5,
                connect_timeout_seconds=1,
                statement_timeout_seconds=1.0,
                io_timeout_seconds=1.0,
                retry_seconds=1.0,
                max_attempts=3,
                alert_unavailable=True,
            ),
        )

    def _make_config(self, state_dir: Path | None = None):
        raw = self._raw_config(state_dir)
        raw['policy'] = self.bw.Policy(**raw['policy'])
        return self.bw.Config(**raw)

    def test_initialize_mid_init_fault_does_not_brick_state_dir(self):
        config = self._make_config()

        class _FailingConn:
            def __init__(self, inner):
                self._inner = inner

            def execute(self, sql, *args, **kwargs):
                if sql.startswith('INSERT INTO identity'):
                    raise sqlite3.OperationalError('simulated_enospc_mid_init')
                return self._inner.execute(sql, *args, **kwargs)

            def close(self):
                return self._inner.close()

        def _faulty_open(*args, **kwargs):
            return _FailingConn(_open_local_sqlite(*args, **kwargs))

        with mock.patch.object(self.bw.sqlite3, 'connect', side_effect=_faulty_open):
            with self.assertRaises(sqlite3.OperationalError):
                self.bw.initialize(config)

        # state_dir must NOT contain a 0-byte bricked journal.sqlite or leftover temp files.
        self.assertFalse((self.state_dir / 'journal.sqlite').exists())
        leftovers = [p.name for p in self.state_dir.iterdir() if p.name != 'observer.lock']
        self.assertEqual(leftovers, [])

        # A subsequent initialize() must succeed cleanly.
        self.bw.initialize(config)
        journal_path = self.state_dir / 'journal.sqlite'
        self.assertTrue(journal_path.is_file())
        self.assertEqual(stat.S_IMODE(os.lstat(journal_path).st_mode), 0o600)
        journal = self.bw.Journal(config, readonly=True)
        try:
            exported = journal.export()
            self.assertEqual(exported['identity']['observer_id'], config.observer_id)
        finally:
            journal.close()

    def test_initialize_refuses_existing_race_and_symlink_without_overwrite(self):
        config = self._make_config()
        self.bw.initialize(config)
        journal_path = self.state_dir / 'journal.sqlite'
        before_bytes = journal_path.read_bytes()

        with self.assertRaises(self.bw.Refusal) as ctx:
            self.bw.initialize(config)
        self.assertEqual(ctx.exception.code, 3)
        self.assertEqual(ctx.exception.reason, 'journal_already_exists')
        self.assertEqual(journal_path.read_bytes(), before_bytes)

        # Concurrent publish race: another journal appears right before atomic link.
        race_dir = self.root / 'race_state'
        race_dir.mkdir()
        race_config = self._make_config(race_dir)
        real_link = os.link

        def _racy_link(src, dst, *args, **kwargs):
            (race_dir / 'journal.sqlite').write_bytes(b'existing-winner-sentinel')
            return real_link(src, dst, *args, **kwargs)

        with mock.patch.object(self.bw.os, 'link', side_effect=_racy_link):
            with self.assertRaises(self.bw.Refusal) as race_ctx:
                self.bw.initialize(race_config)
        self.assertEqual(race_ctx.exception.code, 3)
        self.assertEqual(race_ctx.exception.reason, 'journal_already_exists')
        self.assertEqual((race_dir / 'journal.sqlite').read_bytes(), b'existing-winner-sentinel')
        leftovers = [p.name for p in race_dir.iterdir() if p.name not in ('observer.lock', 'journal.sqlite')]
        self.assertEqual(leftovers, [])

        # Broken symlink at journal.sqlite is refused and its target is not created.
        sym_dir = self.root / 'sym_init_state'
        sym_dir.mkdir()
        outside_target = self.root / 'outside_never_created.sqlite'
        os.symlink(outside_target, sym_dir / 'journal.sqlite')
        with self.assertRaises(self.bw.Refusal) as sym_ctx:
            self.bw.initialize(self._make_config(sym_dir))
        self.assertEqual(sym_ctx.exception.code, 3)
        self.assertFalse(outside_target.exists())

    def test_load_config_rejects_duplicate_keys_non_finite_surrogates_depth_and_symlinks(self):
        base = self._raw_config()
        base_json = json.dumps(base)

        # Duplicate top-level key
        dup_top = '{"enabled":true,"enabled":false,' + base_json[1:]
        # Duplicate nested policy key
        policy_json = json.dumps(base['policy'])
        dup_policy_inner = '{"stale_seconds":5.0,"stale_seconds":99.0,' + policy_json[1:]
        dup_nested = json.dumps({**base, 'policy': '__PLACEHOLDER__'}).replace(
            '"__PLACEHOLDER__"', dup_policy_inner,
        )
        # Non-finite values
        nan_cfg = base_json.replace('"stale_seconds": 5.0', '"stale_seconds": NaN')
        inf_cfg = base_json.replace('"stale_seconds": 5.0', '"stale_seconds": Infinity')
        overflow_cfg = base_json.replace('"stale_seconds": 5.0', '"stale_seconds": 1e309')
        # Lone UTF-16 surrogate (in both label and unconstrained state_dir field)
        surrogate_cfg = base_json.replace('fictional-gen-2759', 'fictional-\\ud800-gen')
        surrogate_state_cfg = base_json.replace(str(self.state_dir), str(self.state_dir) + '-\\ud800')
        # Excessive nesting depth
        deep_cfg = '[' * 200 + ']' * 200

        for label, content in (
            ('dup_top', dup_top.encode('utf-8')),
            ('dup_nested', dup_nested.encode('utf-8')),
            ('nan', nan_cfg.encode('utf-8')),
            ('inf', inf_cfg.encode('utf-8')),
            ('overflow', overflow_cfg.encode('utf-8')),
            ('surrogate', surrogate_cfg.encode('utf-8')),
            ('surrogate_state_dir', surrogate_state_cfg.encode('utf-8')),
            ('invalid_utf8', b'{"a":"\xff"}'),
            ('deep_nesting', deep_cfg.encode('utf-8')),
            ('oversized', b'{' + b' ' * 70000 + b'}'),
        ):
            with self.subTest(case=label):
                cfg_file = self.root / f'bad_{label}.json'
                cfg_file.write_bytes(content)
                with self.assertRaises(self.bw.Refusal) as ctx:
                    self.bw.load_config(cfg_file)
                self.assertEqual(ctx.exception.code, 2)
                self.assertEqual(ctx.exception.reason, 'configuration_missing_or_invalid')

        # Symlinked config file is refused.
        real_cfg = self.root / 'real_config.json'
        real_cfg.write_text(base_json, encoding='utf-8')
        self.assertEqual(self.bw.load_config(real_cfg).observer_id, base['observer_id'])
        sym_cfg = self.root / 'symlink_config.json'
        os.symlink(real_cfg, sym_cfg)
        with self.assertRaises(self.bw.Refusal) as sym_ctx:
            self.bw.load_config(sym_cfg)
        self.assertEqual(sym_ctx.exception.code, 2)

        # FIFO config path is refused immediately without blocking.
        fifo_cfg = self.root / 'fifo_config.json'
        os.mkfifo(fifo_cfg)
        with self.assertRaises(self.bw.Refusal) as fifo_ctx:
            self.bw.load_config(fifo_cfg)
        self.assertEqual(fifo_ctx.exception.code, 2)

    def test_lifetime_lock_enforces_0600_and_rejects_symlinks_and_non_regular_files(self):
        # Even under a permissive umask, observer.lock and journal.sqlite must be 0o600.
        perm_dir = self.root / 'perm_state'
        perm_dir.mkdir()
        old_umask = os.umask(0o000)
        try:
            self.bw.initialize(self._make_config(perm_dir))
        finally:
            os.umask(old_umask)
        self.assertEqual(stat.S_IMODE(os.lstat(perm_dir / 'observer.lock').st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(os.lstat(perm_dir / 'journal.sqlite').st_mode), 0o600)

        # Live symlink at observer.lock is refused for both init and run.
        sym_dir = self.root / 'lock_sym_state'
        sym_dir.mkdir()
        outside = self.root / 'outside_lock_target'
        outside.write_bytes(b'untouched')
        os.symlink(outside, sym_dir / 'observer.lock')
        sym_cfg = self._make_config(sym_dir)
        for init_flag in (True, False):
            with self.subTest(initializing=init_flag):
                with self.assertRaises(self.bw.Refusal) as ctx:
                    with self.bw.lifetime_lock(sym_cfg, initializing=init_flag):
                        pass
                self.assertEqual(ctx.exception.code, 3)

        # Broken symlink at observer.lock is refused and target is never created.
        dangling_dir = self.root / 'lock_dangling_state'
        dangling_dir.mkdir()
        dangling_target = self.root / 'dangling_lock_target'
        os.symlink(dangling_target, dangling_dir / 'observer.lock')
        with self.assertRaises(self.bw.Refusal) as ctx:
            with self.bw.lifetime_lock(self._make_config(dangling_dir), initializing=True):
                pass
        self.assertEqual(ctx.exception.code, 3)
        self.assertFalse(dangling_target.exists())

        # FIFO at observer.lock is refused without blocking.
        fifo_dir = self.root / 'lock_fifo_state'
        fifo_dir.mkdir()
        os.mkfifo(fifo_dir / 'observer.lock')
        for init_flag in (True, False):
            with self.subTest(fifo_initializing=init_flag):
                with self.assertRaises(self.bw.Refusal) as ctx:
                    with self.bw.lifetime_lock(self._make_config(fifo_dir), initializing=init_flag):
                        pass
                self.assertEqual(ctx.exception.code, 3)

        # Symlinked state_dir is refused.
        real_dir = self.root / 'real_state'
        real_dir.mkdir()
        sym_state_dir = self.root / 'symlink_state'
        os.symlink(real_dir, sym_state_dir)
        with self.assertRaises(self.bw.Refusal) as ctx:
            with self.bw.lifetime_lock(self._make_config(sym_state_dir), initializing=True):
                pass
        self.assertEqual(ctx.exception.code, 3)

    def test_journal_rejects_symlink_escape_sidecar_symlinks_and_non_regular_files(self):
        # Initialize a legitimate journal in source_dir.
        source_dir = self.root / 'source_state'
        source_dir.mkdir()
        source_cfg = self._make_config(source_dir)
        self.bw.initialize(source_cfg)

        # Symlinked journal.sqlite inside a separate state_dir must be refused.
        escape_dir = self.root / 'escape_state'
        escape_dir.mkdir()
        os.symlink(source_dir / 'journal.sqlite', escape_dir / 'journal.sqlite')
        escape_cfg = self._make_config(escape_dir)
        for readonly in (True, False):
            with self.subTest(journal_symlink_readonly=readonly):
                with self.assertRaises(self.bw.Refusal) as ctx:
                    self.bw.Journal(escape_cfg, readonly=readonly)
                self.assertEqual(ctx.exception.code, 3)

        # Symlinked state_dir pointing to source_dir must be refused.
        sym_state = self.root / 'sym_journal_state'
        os.symlink(source_dir, sym_state)
        with self.assertRaises(self.bw.Refusal) as ctx:
            self.bw.Journal(self._make_config(sym_state), readonly=True)
        self.assertEqual(ctx.exception.code, 3)

        # Symlinked SQLite sidecar (-journal / -wal / -shm) must be refused.
        for suffix in ('-journal', '-wal', '-shm'):
            sidecar_dir = self.root / f'sidecar_{suffix.lstrip("-")}'
            sidecar_dir.mkdir()
            sidecar_cfg = self._make_config(sidecar_dir)
            self.bw.initialize(sidecar_cfg)
            os.symlink(self.root / f'outside{suffix}', sidecar_dir / f'journal.sqlite{suffix}')
            with self.subTest(sidecar=suffix):
                with self.assertRaises(self.bw.Refusal) as ctx:
                    self.bw.Journal(sidecar_cfg, readonly=False)
                self.assertEqual(ctx.exception.code, 3)

        # FIFO at journal.sqlite is refused without blocking.
        fifo_dir = self.root / 'journal_fifo_state'
        fifo_dir.mkdir()
        os.mkfifo(fifo_dir / 'journal.sqlite')
        with self.assertRaises(self.bw.Refusal) as ctx:
            self.bw.Journal(self._make_config(fifo_dir), readonly=True)
        self.assertEqual(ctx.exception.code, 3)

    def test_initialize_refuses_preexisting_sqlite_sidecars_and_hot_journal_hijack(self):
        # Case A: pre-existing hot rollback journal.sqlite-journal attempting to forge journal_id.
        scratch_dir = self.root / 'hot_journal_scratch'
        scratch_dir.mkdir()
        forged_db = scratch_dir / 'journal.sqlite'
        conn = _open_local_sqlite(forged_db, isolation_level=None)
        try:
            conn.execute('PRAGMA journal_mode=DELETE')
            conn.execute('PRAGMA synchronous=FULL')
            conn.execute('BEGIN IMMEDIATE')
            conn.execute('CREATE TABLE identity(data TEXT NOT NULL)')
            conn.execute('CREATE TABLE events(sequence INTEGER PRIMARY KEY, kind TEXT NOT NULL, data TEXT NOT NULL)')
            conn.execute(
                'INSERT INTO identity VALUES (?)',
                (alert_port.canonical(dict(
                    schema_version=self.bw.SCHEMA,
                    journal_id='forged-hot-journal-2759',
                    observer_id='fictional-observer-2759',
                    tenant_id=FICTIONAL_TENANT,
                    initialized_at='2026-01-01T00:00:00+00:00',
                )),),
            )
            conn.execute('COMMIT')
            # Start an uncommitted mutation so SQLite materializes a hot rollback journal.
            conn.execute('BEGIN IMMEDIATE')
            conn.execute('DELETE FROM identity')
            hot_journal_bytes = (scratch_dir / 'journal.sqlite-journal').read_bytes()
            conn.execute('ROLLBACK')
        finally:
            conn.close()

        hijack_dir = self.root / 'hijack_state'
        hijack_dir.mkdir()
        (hijack_dir / 'journal.sqlite-journal').write_bytes(hot_journal_bytes)
        hijack_cfg = self._make_config(hijack_dir)
        with self.assertRaises(self.bw.Refusal) as ctx:
            self.bw.initialize(hijack_cfg)
        self.assertEqual(ctx.exception.code, 3)
        self.assertEqual(ctx.exception.reason, 'required_state_unavailable')
        self.assertFalse((hijack_dir / 'journal.sqlite').exists())

        # Case B: pre-existing symlinked SQLite sidecars refuse cleanly without bricking state_dir.
        for suffix in ('-wal', '-shm', '-journal'):
            sym_dir = self.root / f'pre_sidecar_{suffix.lstrip("-")}'
            sym_dir.mkdir()
            outside = self.root / f'outside_pre{suffix}'
            os.symlink(outside, sym_dir / f'journal.sqlite{suffix}')
            sym_cfg = self._make_config(sym_dir)
            with self.subTest(preexisting_sidecar=suffix):
                with self.assertRaises(self.bw.Refusal) as side_ctx:
                    self.bw.initialize(sym_cfg)
                self.assertEqual(side_ctx.exception.code, 3)
                self.assertEqual(side_ctx.exception.reason, 'required_state_unavailable')
                self.assertFalse((sym_dir / 'journal.sqlite').exists())
                leftovers = [
                    p.name for p in sym_dir.iterdir()
                    if p.name not in ('observer.lock', f'journal.sqlite{suffix}')
                ]
                self.assertEqual(leftovers, [])
                # Removing the hostile sidecar leaves state_dir unbricked and initializable.
                os.unlink(sym_dir / f'journal.sqlite{suffix}')
                self.bw.initialize(sym_cfg)
                self.assertTrue((sym_dir / 'journal.sqlite').is_file())

    def test_journal_refuses_state_dir_symlink_swap_toctou(self):
        legit_dir = self.root / 'legit_toctou_state'
        evil_dir = self.root / 'evil_toctou_state'
        aside_dir = self.root / 'aside_toctou_state'
        legit_dir.mkdir()
        evil_dir.mkdir()
        legit_cfg = self._make_config(legit_dir)
        evil_cfg = self._make_config(evil_dir)
        self.bw.initialize(legit_cfg)
        self.bw.initialize(evil_cfg)

        swapped = {'done': False}

        def _swap_and_open(*args, **kwargs):
            if not swapped['done']:
                swapped['done'] = True
                os.rename(legit_dir, aside_dir)
                os.symlink(evil_dir, legit_dir)
            return _open_local_sqlite(*args, **kwargs)

        with mock.patch.object(self.bw.sqlite3, 'connect', side_effect=_swap_and_open):
            with self.assertRaises(self.bw.Refusal) as ctx:
                self.bw.Journal(legit_cfg, readonly=True)
        self.assertEqual(ctx.exception.code, 3)
        self.assertEqual(ctx.exception.reason, 'required_state_unavailable')

    def test_journal_rejects_boolean_schema_version(self):
        bool_dir = self.root / 'bool_schema_state'
        bool_dir.mkdir()
        cfg = self._make_config(bool_dir)
        self.bw.initialize(cfg)

        conn = _open_local_sqlite(bool_dir / 'journal.sqlite', isolation_level=None)
        try:
            row = conn.execute('SELECT data FROM identity').fetchone()
            ident = json.loads(row[0])
            ident['schema_version'] = True
            conn.execute('BEGIN IMMEDIATE')
            conn.execute('UPDATE identity SET data = ?', (alert_port.canonical(ident),))
            conn.execute('COMMIT')
        finally:
            conn.close()

        with self.assertRaises(self.bw.Refusal) as ctx:
            self.bw.Journal(cfg, readonly=True)
        self.assertEqual(ctx.exception.code, 3)
        self.assertEqual(ctx.exception.reason, 'journal_identity_mismatch')

    def test_trailing_slash_and_dot_variants_refuse_symlink_state_dir(self):
        import io
        from types import SimpleNamespace

        target_dir = self.root / 'populated_target'
        target_dir.mkdir()
        self.bw.initialize(self._make_config(target_dir))
        sym_state = self.root / 'sym_populated'
        os.symlink(target_dir, sym_state)

        empty_target = self.root / 'empty_target'
        empty_target.mkdir()
        sym_init = self.root / 'sym_empty'
        os.symlink(empty_target, sym_init)

        for suffix in ('/', '/.', '///'):
            sym_path = f'{sym_state}{suffix}'
            with self.subTest(read_variant=suffix):
                # Bypass Config.__post_init__ to prove _open_state_dir / Journal / lifetime_lock
                # themselves reject trailing slashes and /. segments directly.
                raw_cfg = SimpleNamespace(
                    state_dir=sym_path,
                    observer_id='fictional-observer-2759',
                    tenant_id=FICTIONAL_TENANT,
                )
                for init_flag in (True, False):
                    with self.assertRaises(self.bw.Refusal) as lock_ctx:
                        with self.bw.lifetime_lock(raw_cfg, initializing=init_flag):
                            pass
                    self.assertEqual(lock_ctx.exception.code, 3)
                for readonly in (True, False):
                    with self.assertRaises(self.bw.Refusal) as journal_ctx:
                        self.bw.Journal(raw_cfg, readonly=readonly)
                    self.assertEqual(journal_ctx.exception.code, 3)

                # Full CLI path via beat_watch.main(['status', '--config', ...]).
                cfg_file = self.root / f'status_sym_{len(suffix)}_{suffix.replace("/", "s").replace(".", "d")}.json'
                raw_dict = self._raw_config()
                raw_dict['state_dir'] = sym_path
                cfg_file.write_text(json.dumps(raw_dict), encoding='utf-8')
                out = io.StringIO()
                err = io.StringIO()
                with mock.patch('sys.stdout', out), mock.patch('sys.stderr', err):
                    rc = self.bw.main(['status', '--config', str(cfg_file)])
                self.assertIn(rc, (2, 3))
                self.assertEqual(out.getvalue(), '')

            init_path = f'{sym_init}{suffix}'
            with self.subTest(init_variant=suffix):
                init_raw_cfg = SimpleNamespace(
                    state_dir=init_path,
                    observer_id='fictional-observer-2759',
                    tenant_id=FICTIONAL_TENANT,
                )
                with self.assertRaises(self.bw.Refusal) as init_ctx:
                    self.bw.initialize(init_raw_cfg)
                self.assertEqual(init_ctx.exception.code, 3)
                self.assertEqual(list(empty_target.iterdir()), [])

                # Also verify Config/main(['init', ...]) refuses without touching empty_target.
                init_cfg_file = self.root / f'init_sym_{len(suffix)}_{suffix.replace("/", "s").replace(".", "d")}.json'
                init_dict = self._raw_config()
                init_dict['state_dir'] = init_path
                init_cfg_file.write_text(json.dumps(init_dict), encoding='utf-8')
                out = io.StringIO()
                err = io.StringIO()
                with mock.patch('sys.stdout', out), mock.patch('sys.stderr', err):
                    rc = self.bw.main(['init', '--config', str(init_cfg_file)])
                self.assertIn(rc, (2, 3))
                self.assertEqual(list(empty_target.iterdir()), [])

        # Root '/' and '..' traversal segments are refused by Config.
        for bad_state_dir in ('/', '///', f'{target_dir}/..', f'{target_dir}/.'):
            with self.subTest(bad_state_dir=bad_state_dir):
                bad_raw = self._raw_config()
                bad_raw['state_dir'] = bad_state_dir
                bad_raw['policy'] = self.bw.Policy(**bad_raw['policy'])
                with self.assertRaises(self.bw.Refusal) as bad_ctx:
                    self.bw.Config(**bad_raw)
                self.assertEqual(bad_ctx.exception.code, 2)

    def test_initialize_state_dir_symlink_swap_toctou_creates_nothing_in_outside_target(self):
        legit_init = self.root / 'legit_init_toctou'
        evil_init = self.root / 'evil_init_toctou'
        aside_init = self.root / 'aside_init_toctou'
        legit_init.mkdir()
        evil_init.mkdir()
        legit_cfg = self._make_config(legit_init)

        swapped = {'done': False}

        def _swap_and_open(*args, **kwargs):
            if not swapped['done']:
                swapped['done'] = True
                os.rename(legit_init, aside_init)
                os.symlink(evil_init, legit_init)
            return _open_local_sqlite(*args, **kwargs)

        with mock.patch.object(self.bw.sqlite3, 'connect', side_effect=_swap_and_open):
            with self.assertRaises(self.bw.Refusal) as ctx:
                self.bw.initialize(legit_cfg)
        self.assertEqual(ctx.exception.code, 3)
        self.assertEqual(ctx.exception.reason, 'required_state_unavailable')
        self.assertEqual(list(evil_init.iterdir()), [])

        # Special URI characters (#, ?, %, space) in a legitimate state_dir still initialize cleanly.
        special_dir = self.root / 'state#?% dir'
        special_dir.mkdir()
        special_cfg = self._make_config(special_dir)
        self.bw.initialize(special_cfg)
        journal = self.bw.Journal(special_cfg, readonly=True)
        try:
            self.assertEqual(journal.identity['observer_id'], special_cfg.observer_id)
        finally:
            journal.close()


if __name__ == '__main__':
    unittest.main()
