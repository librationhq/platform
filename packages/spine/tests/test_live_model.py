"""The live-model suite's offline witnesses (ruling 316 (A42.2), ruling 317
(A42.3)): the runner `tools/live_model.py` and the cases
`tools/live_model_cases.py`, exercised here with no key, no network beyond
loopback and no spend. Each class is the witness of written failure modes
(the unit's briefs): W1 off and skip, W2 no key in any output, W3 the
runner's scan on either stream, W4 the stop and the ledger path, W5 the
arithmetic and a run's two bounds, W6 the fictional guard, W7 the live
cases bite, W8 L4's wiring (a database class), W10 forwarded arguments,
W11 a closed fake accepts nothing more, W12 the key's shape at both
entries. W9 is no class: it is a run of discovery (this module collected,
nothing from the cases file) and of the suite's law modules.

Every run of the runner here is `--dry-run` against a loopback fake, or off;
in-process code runs under this package's egress wall. The sentinel key is
minted at run time from a random core; nothing here reads a Keychain.
"""
from __future__ import annotations

import contextlib
import glob
import importlib.util
import io
import json
import os
import pathlib
import re
import socket
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
from datetime import datetime, timedelta, timezone


from packages.spine.tests import corpus_harness as H
from packages.spine.tests import db_util

REPO = pathlib.Path(__file__).resolve().parents[3]
RUNNER_PATH = REPO / "tools" / "live_model.py"
CASES_PATH = REPO / "tools" / "live_model_cases.py"


def _load(name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


C = _load("live_model_cases_under_test", CASES_PATH)
R = C.RUNNER                       # one runner instance, the cases' own
MODEL = R.MODEL


def _asm(*parts: str) -> str:
    """Fragments joined at run time, so this file carries no literal
    person-data (the `test_pii.py` pattern)."""
    return "".join(parts)


def _clean_env(**extra) -> dict:
    env = {k: v for k, v in os.environ.items()
           if k != "ANTHROPIC_API_KEY" and not k.startswith("LIBRATION_LIVE")}
    env.update(PYTHONDONTWRITEBYTECODE="1", **extra)
    return env


def _process_args() -> bytes:
    """Every process's arguments, as `ps -axo args=` prints them."""
    try:
        return subprocess.run(["ps", "-axo", "args="], capture_output=True,
                              timeout=30, check=False).stdout
    except FileNotFoundError:
        out = []
        for name in glob.glob("/proc/[0-9]*/cmdline"):
            try:
                out.append(pathlib.Path(name).read_bytes().replace(b"\0",
                                                                   b" "))
            except OSError:
                continue
        return b"\n".join(out)


# ── the loopback fake: Anthropic's documented frames ─────────────────

def _chunk(payload: bytes) -> bytes:
    return b"%x\r\n%s\r\n" % (len(payload), payload)


def _frame(obj: dict) -> bytes:
    return _chunk(b"data: " + json.dumps(obj).encode() + b"\n\n")


_HEAD = (b"HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\n"
         b"Transfer-Encoding: chunked\r\n\r\n")
ANSWER = {"campus": "example.edu", "status": "ok"}


def stream(text: str = json.dumps(ANSWER), *, model: str = MODEL,
           stop: str = "end_turn", details=None, cache: int = 0,
           extra: dict | None = None) -> list[dict]:
    """An Opus 5.5 stream as documented: the model echo and usage, a
    thinking block with empty text and a signature, a text block, pings,
    the final delta and the stop."""
    frames = [
        {"type": "message_start", "message": {
            "id": "msg_fake", "type": "message", "role": "assistant",
            "model": model, "content": [], "stop_reason": None,
            "usage": {"input_tokens": 42, "output_tokens": 1,
                      "cache_creation_input_tokens": cache,
                      "cache_read_input_tokens": 0}}},
        {"type": "content_block_start", "index": 0,
         "content_block": {"type": "thinking", "thinking": "",
                           "signature": ""}},
        {"type": "ping"},
        {"type": "content_block_delta", "index": 0,
         "delta": {"type": "signature_delta", "signature": "c2lnbmF0dXJl"}},
        {"type": "content_block_stop", "index": 0},
    ]
    if text:
        half = len(text) // 2
        frames += [{"type": "content_block_start", "index": 1,
                    "content_block": {"type": "text", "text": ""}}]
        frames += [{"type": "content_block_delta", "index": 1,
                    "delta": {"type": "text_delta", "text": piece}}
                   for piece in (text[:half], text[half:])]
        frames += [{"type": "content_block_stop", "index": 1}]
    if extra:
        frames.append(extra)
    delta = {"stop_reason": stop, "stop_sequence": None}
    if details is not None:
        delta["stop_details"] = details
    frames += [{"type": "ping"},
               {"type": "message_delta", "delta": delta,
                "usage": {"output_tokens": 57}},
               {"type": "message_stop"}]
    return frames


def refusal_stream() -> list[dict]:
    """A pre-output refusal: HTTP 200, empty content, `refusal`."""
    return [
        {"type": "message_start", "message": {
            "id": "msg_fake", "type": "message", "role": "assistant",
            "model": MODEL, "content": [], "stop_reason": None,
            "usage": {"input_tokens": 42, "output_tokens": 1}}},
        {"type": "message_delta",
         "delta": {"stop_reason": "refusal", "stop_sequence": None,
                   "stop_details": {"type": "refusal", "category": "cyber",
                                    "explanation": "declined"}},
         "usage": {"output_tokens": 1}},
        {"type": "message_stop"}]


class Fake:
    """A threaded loopback server. `respond(body)` returns a list of frames,
    an int status, or ("truncate", frames). Records each request's headers
    (lower-cased) and body; `during` runs while a request is in flight."""

    def __init__(self, respond, during=None):
        self.respond, self.during = respond, during
        self.requests: list[dict] = []
        self.samples: list[bytes] = []
        self.threads: list[threading.Thread] = []
        self.sock = socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(32)
        self.port = self.sock.getsockname()[1]
        self.closing = False
        self.accepter = threading.Thread(target=self._accept, daemon=True)
        self.accepter.start()

    def _accept(self):
        while True:
            try:
                c, _ = self.sock.accept()
            except OSError:
                return
            if self.closing:            # the wake from close(), or later
                c.close()
                return
            worker = threading.Thread(target=self._serve, args=(c,),
                                      daemon=True)
            self.threads.append(worker)
            worker.start()

    def drain(self):
        """Wait for every request's handler (and its sampler) to finish."""
        for worker in list(self.threads):
            worker.join(90)

    def _serve(self, c):
        try:
            buf = b""
            while b"\r\n\r\n" not in buf:
                chunk = c.recv(65536)
                if not chunk:
                    return
                buf += chunk
            head, _, body = buf.partition(b"\r\n\r\n")
            headers = {}
            for line in head.split(b"\r\n")[1:]:
                name, _, value = line.partition(b":")
                headers[name.strip().lower().decode()] = \
                    value.strip().decode()
            want = int(headers.get("content-length", "0"))
            while len(body) < want:
                chunk = c.recv(65536)
                if not chunk:
                    break
                body += chunk
            parsed = json.loads(body or b"{}")
            self.requests.append({"headers": headers, "body": parsed})
            sampler = None
            if self.during is not None:
                # sampled beside the request, never in front of its first
                # byte, so a slow `ps` cannot spend the client's 6 s
                # first-progress budget
                sampler = threading.Thread(
                    target=lambda: self.samples.append(self.during()))
                sampler.start()
            answer = self.respond(parsed)
            if isinstance(answer, int):
                payload = json.dumps({"type": "error", "error": {
                    "type": "authentication_error",
                    "message": "invalid x-api-key"}}).encode()
                c.sendall(b"HTTP/1.1 %d Refused\r\nContent-Type: "
                          b"application/json\r\nContent-Length: %d\r\n\r\n%s"
                          % (answer, len(payload), payload))
            else:
                frames = answer[1] if isinstance(answer, tuple) else answer
                c.sendall(_HEAD + _frame(frames[0]))
                if sampler is not None:
                    sampler.join(20)        # the stream is open: in flight
                c.sendall(b"".join(_frame(f) for f in frames[1:])
                          + (b"" if isinstance(answer, tuple)
                             else b"0\r\n\r\n"))
            if sampler is not None:
                sampler.join(60)
        except OSError:
            pass
        finally:
            try:
                c.shutdown(socket.SHUT_WR)
                while c.recv(65536):
                    pass
            except OSError:
                pass
            c.close()

    def close(self):
        """Final: when this returns, the accept thread has ended, so this
        fake accepts nothing more. One connection of its own wakes the
        thread blocked in accept() (portable), which sees `closing` and
        returns; the thread is then joined, and still alive it raises."""
        # Measured (W11): on Linux 3.12 a bare close() leaves the thread
        # blocked in accept() alive, and in that state W2's and W7's fakes
        # recorded no request while their runs reported an answered call;
        # on macOS 3.14 a bare close() ends the thread. How the request
        # reached another listener is unproven (no new port equalled a
        # closed listener's port in a 40-round probe).
        if self.sock.fileno() == -1:
            return                                  # already closed
        self.closing = True
        try:
            socket.create_connection(("127.0.0.1", self.port), 5).close()
        except OSError:
            pass
        self.accepter.join(10)
        self.sock.close()
        if self.accepter.is_alive():
            raise RuntimeError(f"the fake on port {self.port} still has its "
                               "accept thread after close()")


def _run_main(argv, environ) -> tuple[int, bytes, bytes]:
    """The runner's `main` in-process, its stdout/stderr captured."""
    out, err = io.BytesIO(), io.BytesIO()
    so = io.TextIOWrapper(out, write_through=True)
    se = io.TextIOWrapper(err, write_through=True)
    with contextlib.redirect_stdout(so), contextlib.redirect_stderr(se):
        code = R.main(argv, environ)
    return code, out.getvalue(), err.getvalue()


def _sentinel() -> tuple[str, str]:
    return R.mint_sentinel()


def _row(kind, micro, when: datetime, call="c1", **kw) -> dict:
    row = {"t": when.isoformat(), "kind": kind, "run": "r1", "mode": "dry",
           "key_label": R.SERVICE, "model_requested": MODEL,
           "model_served": None, "tokens_in": 0, "tokens_out": 0,
           "micro": micro, "call": call}
    row.update(kw)
    return row


def _write_rows(path: pathlib.Path, rows) -> None:
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    os.chmod(path, 0o600)


@contextlib.contextmanager
def _patched(module, name, value):
    original = getattr(module, name)
    setattr(module, name, value)
    try:
        yield
    finally:
        setattr(module, name, original)


class _Tmp(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = pathlib.Path(self._tmp.name).resolve()
        self.ledger = self.tmp / "ledger.jsonl"

    def tearDown(self):
        self._tmp.cleanup()


# ── W1 off and skip ──────────────────────────────────────────────────

class W1OffAndSkipTest(_Tmp):
    """Off by default: no key, no ledger, no `security`, no request."""

    def test_a_the_runner_off_reads_nothing_and_every_live_case_skips(self):
        fake = Fake(lambda body: stream())
        self.addCleanup(fake.close)
        seen: list = []
        real_run = subprocess.run

        def recording_run(argv, *a, **kw):
            seen.append(list(argv))
            return real_run(argv, *a, **kw)

        env = _clean_env(LIBRATION_LIVE_LEDGER=str(self.ledger))
        with _patched(R.subprocess, "run", recording_run):
            code, out, err = _run_main(
                ["--dry-run", "--fake-port", str(fake.port)], env)
        self.assertEqual(code, 0, err.decode()[-2000:])
        self.assertEqual([a[0] for a in seen], [sys.executable],
                         "the runner off spawned something besides the child")
        self.assertNotIn(R.SECURITY, [x for a in seen for x in a])
        self.assertFalse(self.ledger.exists(), "the runner off wrote a ledger")
        self.assertEqual(fake.requests, [])
        text = err.decode()
        self.assertEqual(text.count("skipped 'off: LIBRATION_LIVE_MODEL is "
                                    "not 1'"), 4, text[-2000:])
        self.assertIn("OK (skipped=4)", text)

    def test_b_opted_in_without_a_key_every_live_case_skips(self):
        proc = subprocess.run(
            [sys.executable, "-P", str(CASES_PATH)], cwd=str(REPO),
            env=_clean_env(LIBRATION_LIVE_MODEL="1"), capture_output=True,
            timeout=300, check=False)
        text = proc.stderr.decode()
        self.assertEqual(proc.returncode, 0, text[-2000:])
        self.assertEqual(text.count("skipped 'off: no ANTHROPIC_API_KEY'"), 4)

    def test_c_opted_in_with_a_key_and_no_ledger_refuses_before_connecting(
            self):
        fake = Fake(lambda body: stream())
        self.addCleanup(fake.close)
        key, _ = _sentinel()
        proc = subprocess.run(
            [sys.executable, "-P", str(CASES_PATH)], cwd=str(REPO),
            env=_clean_env(LIBRATION_LIVE_MODEL="1", ANTHROPIC_API_KEY=key,
                           LIBRATION_LIVE_FAKE_PORT=str(fake.port)),
            capture_output=True, timeout=300, check=False)
        self.assertEqual(proc.returncode, R.EXIT_LEDGER_PATH)
        self.assertIn(b"REFUSED: LIBRATION_LIVE_LEDGER is unset", proc.stderr)
        self.assertEqual(fake.requests, [])

    def test_d_the_key_leaves_the_environment_and_its_shape_is_checked(self):
        key, _ = _sentinel()
        real = "realshaped-" + key[len(R.SENTINEL_PREFIX):]
        for given, port, code in ((key, None, R.EXIT_USAGE),
                                  (real, "9", R.EXIT_USAGE),
                                  (key, "9", None)):
            with self.subTest(sentinel=given is key, port=port):
                env = {"LIBRATION_LIVE_MODEL": "1", "ANTHROPIC_API_KEY": given,
                       "LIBRATION_LIVE_LEDGER": str(self.ledger)}
                if port:
                    env["LIBRATION_LIVE_FAKE_PORT"] = port
                with contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(C.open_run(env), code)
                # fixed messages: a failure here prints no dict, no
                # environment and no key
                if "ANTHROPIC_API_KEY" in env:
                    self.fail("open_run left the key in the dict it was given")
        C.RUN.update(open=False, key="")
        os.environ.pop("ANTHROPIC_API_KEY", None)
        C.make_call(ledger=self.ledger, run="r", mode="dry", key=key,
                    port=9, allowed={})
        if "ANTHROPIC_API_KEY" in os.environ:
            self.fail("make_call left the key in this process's environment")


# ── W2 no key in any output ──────────────────────────────────────────

def _dry_run(fake: Fake, tmp: pathlib.Path, ledger: pathlib.Path,
             *forward: str) -> subprocess.CompletedProcess:
    args = [sys.executable, "-P", str(RUNNER_PATH), "--dry-run",
            "--fake-port", str(fake.port)]
    if forward:
        args += ["--", *forward]
    return subprocess.run(
        args, cwd=str(REPO), capture_output=True, timeout=600, check=False,
        env=_clean_env(LIBRATION_LIVE_MODEL="1",
                       LIBRATION_LIVE_LEDGER=str(ledger), TMPDIR=str(tmp)))


ADAPTER_CASES = ("-k", "L1", "-k", "L2", "-k", "L3")


class W2NoKeyInAnyOutputTest(_Tmp):
    """The runner in dry mode: the fake gets the sentinel, no output does."""

    SHAPES = {
        "normal": (lambda body: stream(), 0),
        "http_401": (lambda body: 401, 1),
        "overloaded": (lambda body: [
            stream()[0], {"type": "error", "error": {
                "type": "overloaded_error", "message": "Overloaded"}}], 1),
        "truncated": (lambda body: ("truncate", stream()[:4]), 1),
    }

    def test_the_sentinel_reaches_the_fake_and_no_output(self):
        for name, (respond, want) in self.SHAPES.items():
            with self.subTest(shape=name):
                tmp = self.tmp / name
                tmp.mkdir()
                ledger = tmp / "ledger.jsonl"
                fake = Fake(respond, during=_process_args)
                self.addCleanup(fake.close)
                proc = _dry_run(fake, tmp, ledger, *ADAPTER_CASES)
                fake.drain()
                self.assertEqual(proc.returncode, want,
                                 proc.stderr.decode()[-3000:])
                # positive control: the key really travelled
                self.assertTrue(fake.requests, "the fake saw no request; the "
                                "run said:\n" + (proc.stdout + proc.stderr)
                                .decode()[-3000:])
                keys = {r["headers"].get("x-api-key") for r in fake.requests}
                self.assertEqual(len(keys), 1)
                key = keys.pop()
                self.assertTrue(key.startswith(R.SENTINEL_PREFIX))
                core = key[len(R.SENTINEL_PREFIX):]
                self.assertEqual(len(core), 48)
                self.assertEqual(key, key.strip())
                self.assertTrue(fake.samples)
                ledger_bytes = ledger.read_bytes()
                self.assertIn(b'"kind": "reserve"', ledger_bytes)
                places = {"runner stdout": proc.stdout,
                          "runner stderr": proc.stderr,
                          "ledger": ledger_bytes}
                for i, sample in enumerate(fake.samples):
                    places[f"ps sample {i}"] = sample
                for path in tmp.rglob("*"):
                    if path.is_file():
                        places[f"file {path.name}"] = path.read_bytes()
                for where, data in places.items():
                    for needle in (key, core):
                        self.assertFalse(
                            needle.encode() in data,
                            f"the sentinel (or its core) is in {where}")


# ── W3 the runner's scan ─────────────────────────────────────────────

class W3ScanTest(_Tmp):
    """Child output carrying the key is redacted and fails the run (exit 7,
    the `LEAK:` line, `leaked: true` in `run_end`), whether the key is on
    both streams, on stdout alone or on stderr alone."""

    def test_a_leaking_child_is_redacted_and_fails(self):
        for where in ("both", "stdout", "stderr"):
            with self.subTest(stream=where):
                ledger = self.tmp / f"ledger-{where}.jsonl"

                def leaking_spawn(argv, env, where=where):
                    key = env["ANTHROPIC_API_KEY"]
                    core = key[len(R.SENTINEL_PREFIX):]
                    out = (f"out {key} and {core}\n" if where != "stderr"
                           else "out clean\n")
                    err = (f"err {key}\n" if where != "stdout"
                           else "err clean\n")
                    return subprocess.CompletedProcess(argv, 0, out.encode(),
                                                       err.encode())

                env = _clean_env(LIBRATION_LIVE_MODEL="1",
                                 LIBRATION_LIVE_LEDGER=str(ledger))
                minted = []
                real_mint = R.mint_sentinel

                def mint():
                    minted.append(real_mint())
                    return minted[-1]

                with _patched(R, "spawn", leaking_spawn), \
                        _patched(R, "mint_sentinel", mint):
                    code, out, err = _run_main(
                        ["--dry-run", "--fake-port", "9"], env)
                key, core = minted[0]
                self.assertEqual(code, R.EXIT_LEAK)
                for name, data in (("stdout", out), ("stderr", err)):
                    for needle in (key, core):
                        if needle.encode() in data:
                            self.fail(f"the sentinel (or its core) is in the "
                                      f"relayed {name}")
                carried = {"both": (out, err), "stdout": (out,),
                           "stderr": (err,)}[where]
                for data in carried:
                    self.assertTrue(R.REDACTED in data,
                                    "the carrying stream holds no redaction")
                if where == "both":
                    self.assertEqual(out.count(R.REDACTED), 2)
                self.assertTrue(b"LEAK:" in err, "no LEAK: line on stderr")
                rows = [json.loads(line)
                        for line in ledger.read_text().splitlines()]
                self.assertEqual([row["leaked"] for row in rows
                                  if row["kind"] == "run_end"], [True])


# ── W4 the stop ──────────────────────────────────────────────────────

NOW = datetime.now(timezone.utc)


def _month_shift(when: datetime, months: int) -> datetime:
    year, month = when.year, when.month + months
    year, month = year + (month - 1) // 12, (month - 1) % 12 + 1
    return when.replace(year=year, month=month, day=15, hour=12)


class W4StopTest(_Tmp):
    """$160.000000 refuses at start; one micro-dollar below proceeds; the
    month is UTC's; an unsettled reserve counts in full; the ledger is read
    fail-closed; a call reaching the stop is refused; racing threads never
    reserve past it."""

    def _attempt(self, rows) -> tuple[int, list, list, Fake]:
        _write_rows(self.ledger, rows)
        fake = Fake(lambda body: stream())
        self.addCleanup(fake.close)
        keys, spawns = [], []
        real_acquire = R.acquire_key

        def acquire(**kw):
            keys.append(kw)
            return real_acquire(**kw)

        def spawn(argv, env):
            spawns.append(argv)
            return subprocess.CompletedProcess(argv, 0, b"", b"")

        env = _clean_env(LIBRATION_LIVE_MODEL="1",
                         LIBRATION_LIVE_LEDGER=str(self.ledger))
        with _patched(R, "acquire_key", acquire), _patched(R, "spawn", spawn):
            code, _, _ = _run_main(["--dry-run", "--fake-port",
                                    str(fake.port)], env)
        return code, keys, spawns, fake

    def test_exactly_the_stop_refuses_the_run(self):
        code, keys, spawns, fake = self._attempt(
            [_row("reserve", 160_000_000, NOW)])
        self.assertEqual(code, R.EXIT_CAPPED)
        self.assertEqual((keys, spawns, fake.requests), ([], [], []))

    def test_one_micro_dollar_below_proceeds(self):
        code, keys, spawns, _ = self._attempt(
            [_row("reserve", 159_999_999, NOW)])
        self.assertEqual(code, 0)
        self.assertEqual((len(keys), len(spawns)), (1, 1))

    def test_other_months_do_not_count(self):
        code, _, spawns, _ = self._attempt([
            _row("reserve", 160_000_000, _month_shift(NOW, -1), call="a"),
            _row("reserve", 160_000_000, _month_shift(NOW, 1), call="b")])
        self.assertEqual((code, len(spawns)), (0, 1))

    def test_a_reserve_counts_in_full_until_its_settle_replaces_it(self):
        self.assertEqual(R.month_total([_row("reserve", 100, NOW)], NOW), 100)
        self.assertEqual(R.month_total(
            [_row("reserve", 100, NOW), _row("settle", 40, NOW)], NOW), 40)
        code, _, _, _ = self._attempt([
            _row("reserve", 160_000_000, NOW),
            _row("settle", 1_000, NOW)])
        self.assertEqual(code, 0, "a settle did not replace its reserve")

    def test_the_month_is_utc_whatever_the_local_zone(self):
        late = datetime(2026, 10, 31, 20, 0, tzinfo=timezone.utc)
        rows = [_row("reserve", 160_000_000, late)]
        saved = os.environ.get("TZ")
        os.environ["TZ"] = "IST-5:30"      # local midnight is 18:30 UTC
        time.tzset()
        try:
            self.assertEqual(R.month_total(
                rows, datetime(2026, 10, 31, 21, 0, tzinfo=timezone.utc)),
                160_000_000)
            self.assertEqual(R.month_total(
                rows, datetime(2026, 11, 1, 6, 0, tzinfo=timezone.utc)), 0)
        finally:
            if saved is None:
                os.environ.pop("TZ", None)
            else:
                os.environ["TZ"] = saved
            time.tzset()

    def test_a_malformed_ledger_refuses(self):
        good = _row("reserve", 1, NOW)
        bad = {
            "garbage": "not json",
            "array": "[1, 2]",
            "no kind": json.dumps({**good, "kind": "spend"}),
            "naive time": json.dumps({**good, "t": "2026-10-29T08:00:00"}),
            "bool count": json.dumps({**good, "tokens_in": True}),
            "negative count": json.dumps({**good, "tokens_out": -1}),
            "float count": json.dumps({**good, "tokens_in": 1.5}),
            "float amount": json.dumps({**good, "micro": 1.0}),
            "nan amount": json.dumps(good).replace('"micro": 1', '"micro": NaN'),
            "inf amount": json.dumps(good).replace('"micro": 1',
                                                   '"micro": Infinity'),
            "string amount": json.dumps({**good, "micro": "1"}),
            "bool amount": json.dumps({**good, "micro": False}),
            "no call": json.dumps({**good, "call": ""}),
        }
        for name, line in bad.items():
            with self.subTest(line=name):
                self.ledger.write_text(json.dumps(good) + "\n" + line + "\n")
                with self.assertRaises(R.Refused) as caught:
                    R.read_month_total(self.ledger)
                self.assertEqual(caught.exception.code, R.EXIT_LEDGER)
                code, _, _ = _run_main(
                    ["--dry-run", "--fake-port", "9"],
                    _clean_env(LIBRATION_LIVE_MODEL="1",
                               LIBRATION_LIVE_LEDGER=str(self.ledger)))
                self.assertEqual(code, R.EXIT_LEDGER)

    def test_a_bad_ledger_path_refuses(self):
        link = self.tmp / "link.jsonl"
        link.symlink_to(REPO / "live-ledger-never-created.jsonl")
        # a linked DIRECTORY: O_NOFOLLOW guards only the last component, so
        # only resolving the whole path keeps the ledger out of the tree
        (self.tmp / "tree").symlink_to(REPO / "tools")
        for name, value in (("unset", None), ("relative", "ledger.jsonl"),
                            ("inside", str(REPO / "ledger-never.jsonl")),
                            ("symlinked in", str(link)),
                            ("parent symlinked in",
                             str(self.tmp / "tree" / "ledger-never.jsonl"))):
            with self.subTest(path=name):
                env = _clean_env(LIBRATION_LIVE_MODEL="1")
                if value is not None:
                    env["LIBRATION_LIVE_LEDGER"] = value
                spawned = []
                with _patched(R, "spawn", lambda argv, env: spawned.append(
                        argv) or subprocess.CompletedProcess(argv, 0, b"",
                                                             b"")):
                    code, _, err = _run_main(
                        ["--dry-run", "--fake-port", "9"], env)
                self.assertEqual(code, R.EXIT_LEDGER_PATH, err.decode())
                self.assertEqual(spawned, [])
        self.assertFalse((REPO / "ledger-never.jsonl").exists())
        self.assertFalse((REPO / "tools" / "ledger-never.jsonl").exists())
        self.assertFalse((REPO / "live-ledger-never-created.jsonl").exists())
        created = R.validate_ledger_path(str(self.ledger))
        self.assertEqual(os.stat(created).st_mode & 0o777, 0o600)

    def test_a_non_regular_ledger_is_refused_and_a_fifo_never_blocks(self):
        """`/dev/null` and a FIFO with no reader each refuse the run with
        exit 3 before any key or spawn, the FIFO at once rather than after
        a wait; a regular file is accepted by both opens (new, existing).
        The run is bounded: a blocked open fails red, never hangs."""
        fifo = self.tmp / "fifo.jsonl"
        os.mkfifo(fifo)
        for name, value in (("/dev/null", os.devnull), ("FIFO", str(fifo))):
            with self.subTest(ledger=name):
                said, spawns, keys, ended = [], [], [], {}
                env = _clean_env(LIBRATION_LIVE_MODEL="1",
                                 LIBRATION_LIVE_LEDGER=value)

                def run(env=env):
                    ended["code"] = R.main(["--dry-run", "--fake-port", "9"],
                                           env)

                with _patched(R, "_say", said.append), \
                        _patched(R, "spawn", lambda argv, env: spawns.append(
                            argv) or subprocess.CompletedProcess(argv, 0, b"",
                                                                 b"")), \
                        _patched(R, "acquire_key", lambda **kw: keys.append(
                            kw) or ("k", ["k"])):
                    worker = threading.Thread(target=run, daemon=True)
                    worker.start()
                    worker.join(10)
                    blocked = worker.is_alive()
                    if blocked:          # free the open so the thread ends
                        reader = os.open(value, os.O_RDONLY | os.O_NONBLOCK)
                        worker.join(10)
                        os.close(reader)
                self.assertFalse(blocked, f"the run still sat in the {name} "
                                 "ledger's open after 10 s")
                self.assertEqual(ended.get("code"), R.EXIT_LEDGER_PATH,
                                 "\n".join(said))
                self.assertEqual((spawns, keys), ([], []))
        for _ in ("created", "existing"):
            self.assertEqual(R.validate_ledger_path(str(self.ledger)),
                             self.ledger)

    def test_a_call_whose_reservation_reaches_the_stop_is_refused(self):
        _write_rows(self.ledger, [_row("reserve", 159_990_000, NOW)])
        fake = Fake(lambda body: stream())
        self.addCleanup(fake.close)
        key, _ = _sentinel()
        call = C.make_call(ledger=self.ledger, run="r", mode="dry", key=key,
                           port=fake.port, allowed={}, records=[])
        with self.assertRaises(R.CapReached):
            call("l1-probe", C.PROBE, lambda: None)
        self.assertEqual(fake.requests, [])
        self.assertEqual(len(self.ledger.read_text().splitlines()), 1)

    def test_racing_reservations_never_pass_the_stop(self):
        _write_rows(self.ledger, [_row("reserve", 159_900_000, NOW)])
        barrier = threading.Barrier(16)
        won, lost = [], []
        real_parse = R.parse_rows

        def slow_parse(data):
            rows = real_parse(data)
            time.sleep(0.02)                 # widen read-decide-append
            return rows

        def racer(i):
            barrier.wait()
            try:
                R.reserve(self.ledger, run="r", call=f"race{i}", mode="dry",
                          tokens_in=0, tokens_out=0, micro=30_000)
                won.append(i)
            except R.CapReached:
                lost.append(i)

        with _patched(R, "parse_rows", slow_parse):
            threads = [threading.Thread(target=racer, args=(i,))
                       for i in range(16)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
        self.assertEqual((len(won), len(lost)), (3, 13))
        self.assertLess(R.read_month_total(self.ledger), R.STOP_MICRO)


# ── W5 the arithmetic ────────────────────────────────────────────────

class W5ArithmeticTest(_Tmp):
    """Integer micro-dollars at the published prices; missing usage settles
    at the reservation; the reservation is bytes plus max_tokens; a run's
    two bounds are held by `reserve`, per run id, however many wrappers
    write under it."""

    def test_prices_and_reservation(self):
        self.assertEqual(R.cost_micro(1000, 500), 14_000)
        self.assertEqual(R.usd(14_000), "$0.014000")
        self.assertEqual(R.usd(R.STOP_MICRO), "$160.000000")
        self.assertEqual(R.reservation_micro("sé", "abc", 2048),
                         (3 + 3) * 4 + 2048 * 20)
        self.assertEqual(R.MAX_CALLS * R.MAX_RESERVATION_MICRO, 3_400_000)

    def test_missing_usage_settles_at_the_reservation(self):
        _write_rows(self.ledger, [])
        records: list = []
        call = C.Guarded(lambda step, prompt, cb: C.CallResult(ANSWER, None,
                                                               None),
                         ledger=self.ledger, run="r", mode="dry", allowed={},
                         records=records)
        call("l1-probe", C.PROBE, lambda: None)
        rows = [json.loads(x) for x in self.ledger.read_text().splitlines()]
        want = R.reservation_micro(None, C.PROBE, C.MAX_TOKENS_PER_STEP)
        self.assertEqual([(r["kind"], r["micro"]) for r in rows],
                         [("reserve", want), ("settle", want)])
        self.assertIs(rows[1]["estimated"], True)

    def test_a_negative_reported_count_settles_at_the_reservation(self):
        _write_rows(self.ledger, [])
        call = C.Guarded(lambda step, prompt, cb: C.CallResult(ANSWER, -5,
                                                               57),
                         ledger=self.ledger, run="r", mode="dry", allowed={},
                         records=[])
        call("l1-probe", C.PROBE, lambda: None)
        rows = [json.loads(x) for x in self.ledger.read_text().splitlines()]
        want = R.reservation_micro(None, C.PROBE, C.MAX_TOKENS_PER_STEP)
        self.assertEqual([(r["kind"], r["micro"]) for r in rows],
                         [("reserve", want), ("settle", want)])
        self.assertIs(rows[1]["estimated"], True)
        self.assertEqual(R.read_month_total(self.ledger), want)

    def test_the_run_bounds_hold_per_run_id_across_wrappers(self):
        """The manual's worst case (MAX_CALLS x MAX_RESERVATION_MICRO per
        run id) holds only if `reserve` refuses past either bound, before
        any row, however many wrappers write under one run id: L1 and L4
        each build their own."""
        _write_rows(self.ledger, [])
        inner = []
        first, second = (
            C.Guarded(lambda step, prompt, cb: inner.append(step) or
                      C.CallResult(ANSWER, 1, 1),
                      ledger=self.ledger, run="r", mode="dry",
                      allowed={"pad": "pad"}, records=[])
            for _ in range(2))
        # 39,765 bytes: 39,765 x 4 + 2048 x 20 = 200,020 micro > $0.200000
        big = "  pad" + "a" * ((R.MAX_RESERVATION_MICRO - 2048 * 20) // 4)
        with self.assertRaises(R.CapReached):
            first("u1", big, lambda: None)
        self.assertEqual(self.ledger.read_text(), "")
        admitted = 0
        for n in range(R.MAX_CALLS + 1):        # the wrappers take turns
            try:
                (first, second)[n % 2]("l1-probe", C.PROBE, lambda: None)
            except R.CapReached:
                break
            admitted += 1
        self.assertEqual(admitted, R.MAX_CALLS,
                         "calls admitted under one run id by two wrappers")
        with self.assertRaises(R.CapReached):
            first("l1-probe", C.PROBE, lambda: None)
        self.assertEqual(len(inner), R.MAX_CALLS)
        rows = self.ledger.read_text().splitlines()
        self.assertEqual(len(rows), 2 * R.MAX_CALLS)

    def test_a_run_at_its_bound_is_refused_and_another_run_admitted(self):
        """The count is the ledger's reserve rows for the run id, in every
        month; a refusal writes nothing; another run id is unaffected."""
        rows = [_row("reserve", 1, NOW, call=f"a{i}", run="A")
                for i in range(R.MAX_CALLS - 1)]
        rows.append(_row("reserve", 1, _month_shift(NOW, -1), call="a-old",
                         run="A"))
        _write_rows(self.ledger, rows)
        before = self.ledger.read_text()
        with self.assertRaises(R.CapReached):
            R.reserve(self.ledger, run="A", call="a-next", mode="dry",
                      tokens_in=0, tokens_out=0, micro=1)
        self.assertEqual(self.ledger.read_text(), before,
                         "a refused reservation wrote a row")
        R.reserve(self.ledger, run="B", call="b1", mode="dry", tokens_in=0,
                  tokens_out=0, micro=1)
        self.assertEqual(len(self.ledger.read_text().splitlines()),
                         R.MAX_CALLS + 1)

    def test_the_per_call_bound_is_refused_in_reserve(self):
        _write_rows(self.ledger, [])
        with self.assertRaises(R.CapReached):
            R.reserve(self.ledger, run="r", call="over", mode="dry",
                      tokens_in=0, tokens_out=0,
                      micro=R.MAX_RESERVATION_MICRO + 1)
        self.assertEqual(self.ledger.read_text(), "",
                         "a refused reservation wrote a row")
        R.reserve(self.ledger, run="r", call="at", mode="dry", tokens_in=0,
                  tokens_out=0, micro=R.MAX_RESERVATION_MICRO)
        self.assertEqual(len(self.ledger.read_text().splitlines()), 1)


# ── W6 the fictional guard ───────────────────────────────────────────

class W6FictionalGuardTest(_Tmp):
    """A prompt off the allowlist, or carrying non-fictional person-data,
    is refused before any reservation, row or request."""

    def test_refused_before_any_row_or_request(self):
        _write_rows(self.ledger, [])
        fake = Fake(lambda body: stream())
        self.addCleanup(fake.close)
        key, _ = _sentinel()
        allowed = C.allowlisted_reports()
        call = C.make_call(ledger=self.ledger, run="r", mode="dry", key=key,
                           port=fake.port, allowed=allowed, records=[])
        report = allowed["ch.sms.lighting.01"]
        built = C.Prompt(system="standing instruction",
                         user="U1\n" + C.report_block_body(report))
        tainted = C.Prompt(system="standing instruction",
                           user=built.user + "\n  write to "
                           + _asm("j.smith", "@", "realu", ".edu"))
        for name, prompt in (("off the allowlist", "the quad lights are out"),
                             ("person-data", tainted)):
            with self.subTest(prompt=name):
                with self.assertRaises(C.FictionalInputRefused):
                    call("u1", prompt, lambda: None)
                self.assertEqual(self.ledger.read_text(), "")
                self.assertEqual(fake.requests, [])
        call("u1", built, lambda: None)          # the control is admitted
        self.assertEqual(len(fake.requests), 1)


# ── W7 the live cases bite (dry) ─────────────────────────────────────

class W7LiveCasesBiteTest(_Tmp):
    """L1-L3 through the runner, the child, `build_call`, the adapter and a
    loopback fake: green on a documented answer, named on each drift; and
    L2's and L3's remaining findings named in process."""

    def _drive(self, respond) -> tuple[int, str]:
        fake = Fake(respond)
        self.addCleanup(fake.close)
        tmp = pathlib.Path(tempfile.mkdtemp(dir=self.tmp))
        proc = _dry_run(fake, tmp, tmp / "ledger.jsonl", *ADAPTER_CASES)
        return proc.returncode, (proc.stdout + proc.stderr).decode()

    def test_i_a_documented_answer_is_green(self):
        code, text = self._drive(lambda body: stream())
        self.assertEqual(code, 0, text[-3000:])
        summary = json.loads(text.split("LIVE-SUMMARY ", 1)[1].split("\n")[0])
        self.assertEqual(summary["calls"], 1)
        self.assertEqual(summary["stop_reasons"], {"end_turn": 1})
        self.assertEqual(summary["blocks"], {"thinking": 1, "text": 1})
        self.assertEqual(summary["deltas"]["signature_delta"], 1)

    def test_ii_to_vi_each_drift_is_named(self):
        for name, respond, finding in (
                ("refusal", lambda b: refusal_stream(),
                 "refusal on a fictional fixture (stop_details present, "
                 "category 'cyber'); no claim was produced"),
                ("max_tokens", lambda b: stream(stop="max_tokens"),
                 "max_tokens stop: the per-step cap"),
                ("unknown frame", lambda b: stream(
                    extra={"type": "content_block_novel", "index": 9}),
                 "undocumented frame type 'content_block_novel'"),
                ("model echo", lambda b: stream(model="claude-other-1"),
                 "the model echo 'claude-other-1' is not claude-opus-5-5"),
                ("cache tokens", lambda b: stream(cache=5),
                 "cache_creation_input_tokens is non-zero")):
            with self.subTest(shape=name):
                code, text = self._drive(respond)
                self.assertEqual(code, R.EXIT_FAILED, text[-3000:])
                self.assertIn(finding, text)

    def test_vii_each_other_finding_is_named_in_process(self):
        """L2's and L3's findings the shapes above do not reach, each over
        a record built as `Guarded` and the recorder build one (the body
        sent, the raw event strings, the error name), in process."""
        expected = C.expected_body(None, C.PROBE)

        def record(frames, body=None, error=None) -> dict:
            return {"step": "l1-probe", "call": "c", "error": error,
                    "body": dict(expected) if body is None else body,
                    "events": [json.dumps(f) for f in frames],
                    "output": None, "finished": True, "expected": expected,
                    "reserved": 0}

        clean = record(stream())
        self.assertEqual((C.drift_findings(clean), C.stop_findings(clean)),
                         ([], []))
        untyped = stream()
        untyped[0]["message"]["usage"]["input_tokens"] = "42"
        thought = stream(text="the plan: ok", extra={
            "type": "content_block_delta", "index": 0,
            "delta": {"type": "thinking_delta", "thinking": "the plan"}})
        for name, rec, check, finding in (
                ("body differs", record(stream(), body={**expected,
                                                        "temperature": 0}),
                 C.drift_findings, "the request body differs"),
                ("not accepted", record(stream(),
                                        error="ProviderHTTPError 401"),
                 C.drift_findings,
                 "the request was not accepted (ProviderHTTPError 401)"),
                ("undocumented delta", record(stream(extra={
                    "type": "content_block_delta", "index": 1,
                    "delta": {"type": "novel_delta"}})),
                 C.drift_findings, "undocumented delta type 'novel_delta'"),
                ("thinking in the text", record(thought), C.drift_findings,
                 "the assembled text carries thinking content"),
                ("non-integer usage", record(untyped), C.drift_findings,
                 "usage.input_tokens is not an integer"),
                ("undocumented stop reason", record(stream(stop="novel")),
                 C.stop_findings, "stop_reason 'novel' is not a documented"),
                ("stop_details without a refusal", record(stream(
                    details={"type": "other"})), C.stop_findings,
                 "stop_details present with stop_reason 'end_turn'")):
            with self.subTest(finding=name):
                found = check(rec)
                self.assertTrue(any(finding in f for f in found),
                                f"not named; found: {found}")


# ── W8 L4's wiring (dry) ─────────────────────────────────────────────

def _step_of(user: str) -> str:
    heads = {s: H.STEP_TURNS[s].strip().split("\n")[0] for s in C.STEPS}
    hits = [s for s, head in heads.items() if head in user]
    if len(hits) != 1:
        raise AssertionError(f"the fake cannot tell the step ({hits})")
    return hits[0]


class W8UnderstandWiringTest(unittest.TestCase):
    """The chosen cases through `grade_live`'s wiring, the wrapper, the real
    adapter and a loopback fake: every step parses; a broken step is named."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = C.open_db(db_util.DSN, db_util.TENANT)
        cls.cases = C.select_cases()
        cls.leaves = C.leaves_of(cls.conn)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _drive(self, broken: tuple[str, str] | None):
        by_report = {C.report_block_body(c["report"]): c for c in self.cases}

        def respond(body):
            user = body["messages"][0]["content"]
            case = next(c for b, c in by_report.items() if b in user)
            step = _step_of(user)
            if (case["id"], step) == broken:
                return stream(text='{"rationale": "cut off')
            return stream(text=json.dumps(H.response_for(case, step)))

        fake = Fake(respond)
        self.addCleanup(fake.close)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        ledger = pathlib.Path(tmp.name) / "ledger.jsonl"
        _write_rows(ledger, [])
        records: list = []
        key, _ = _sentinel()
        restore = C.install_recorder()
        try:
            call = C.make_call(ledger=ledger, run="w8", mode="dry", key=key,
                               port=fake.port,
                               allowed=C.allowlisted_reports(),
                               records=records)
            C.drive_understand(self.conn, call, self.cases, db_util.TENANT)
        finally:
            restore()
        return records, ledger, fake

    def test_every_step_parses_and_a_broken_one_is_named(self):
        records, ledger, fake = self._drive(None)
        # seven dispatched steps a case (u5 takes no input): 14 calls, so
        # L1's probe plus L4 stays inside MAX_CALLS
        self.assertEqual(len(records), 14)
        self.assertEqual(len(fake.requests), len(records))
        self.assertEqual(C.step_findings(records, self.leaves), [])
        for rec in records:
            self.assertEqual(C.drift_findings(rec), [], rec["step"])
            self.assertEqual(C.stop_findings(rec, self.leaves), [])
        kinds = [json.loads(x)["kind"]
                 for x in ledger.read_text().splitlines()]
        self.assertEqual(kinds.count("reserve"), len(records))
        self.assertEqual(kinds.count("settle"), len(records))
        self.assertLess(max(r["reserved"] for r in records),
                        R.MAX_RESERVATION_MICRO)
        self.assertLessEqual(len(records) + 1, R.MAX_CALLS)

        target = (self.cases[0]["id"], "u4")
        records, _, _ = self._drive(target)
        self.assertEqual(C.step_findings(records, self.leaves),
                         ["u4: the output does not parse (abstained: "
                          "invalid_output)"])


# ── W10 forwarded arguments: an allowlist, and no traceback locals ───

#: `unittest` parses its argv with argparse, which takes any unique prefix
#: of a long option, and `--locals` is its only long option beginning `--l`.
LOCALS_SPELLINGS = ("--l", "--lo", "--loc", "--loca", "--local", "--locals")


def _shown(data: bytes, *needles: str) -> str:
    """Output for an assertion message, with the sentinel masked."""
    for needle in needles:
        data = data.replace(needle.encode(), b"[SENTINEL]")
    return data.decode(errors="replace")[-2000:]


class W10ForwardedArgumentsTest(_Tmp):
    """No argument turns a traceback's locals on, only `-k PATTERN` pairs
    are forwarded, and no usage refusal echoes an argument's text."""

    def test_a_the_runner_refuses_every_spelling_of_locals(self):
        for spelling in LOCALS_SPELLINGS:
            with self.subTest(spelling=spelling):
                tmp = self.tmp / spelling.strip("-")
                tmp.mkdir()
                ledger = tmp / "ledger.jsonl"
                fake = Fake(lambda body: 401)
                self.addCleanup(fake.close)
                proc = _dry_run(fake, tmp, ledger, "-k", "L1", spelling)
                fake.drain()
                said = proc.stdout + proc.stderr
                self.assertEqual(
                    proc.returncode, R.EXIT_USAGE,
                    f"requests at the fake {len(fake.requests)}; the run "
                    f"said:\n{_shown(said)}")
                self.assertEqual(fake.requests, [])
                self.assertFalse(ledger.exists(), "a ledger was created")
                self.assertFalse(R.SENTINEL_PREFIX.encode() in said,
                                 "the sentinel is in the output")

    def test_b_the_cases_refuse_a_spelling_of_locals_before_opening(self):
        fake = Fake(lambda body: 401)
        self.addCleanup(fake.close)
        key, core = _sentinel()
        proc = subprocess.run(
            [sys.executable, "-P", str(CASES_PATH), "-k", "L1", "--lo"],
            cwd=str(REPO), capture_output=True, timeout=300, check=False,
            env=_clean_env(LIBRATION_LIVE_MODEL="1", ANTHROPIC_API_KEY=key,
                           LIBRATION_LIVE_FAKE_PORT=str(fake.port),
                           LIBRATION_LIVE_LEDGER=str(self.ledger)))
        fake.drain()
        said = proc.stdout + proc.stderr
        self.assertEqual(
            proc.returncode, R.EXIT_USAGE,
            f"requests at the fake {len(fake.requests)}; sentinel "
            f"occurrences in the output {said.count(key.encode())}; it "
            f"said:\n{_shown(said, key, core)}")
        self.assertEqual(fake.requests, [])
        self.assertFalse(self.ledger.exists(), "the run was opened")
        for needle in (key, core):
            self.assertFalse(needle.encode() in said, "the sentinel is in "
                             "the output")

    def test_c_the_test_run_shows_no_locals_whatever_its_argv(self):
        key, core = _sentinel()

        class Failing(unittest.TestCase):
            # runTest, not a test_* name: the loader runs it when the class
            # has no test_* method, and test_suite_integrity rightly refuses
            # a nested test_* def as one the ordinary suite never collects
            KEY = key

            def runTest(self):
                held = type(self).KEY          # a local of the failing frame
                self.fail(f"synthetic failure, {len(held)} characters held")

        module = types.ModuleType("w10c_synthetic")
        module.Failing = Failing
        for spelling in LOCALS_SPELLINGS:
            with self.subTest(spelling=spelling):
                err = io.StringIO()
                with contextlib.redirect_stderr(err):
                    result = C.run_cases(module, [spelling])
                text = err.getvalue()
                self.assertFalse(result.wasSuccessful())
                self.assertIn("synthetic failure", text)   # it did run
                self.assertIn("FAILED (failures=1)", text)
                for needle in (key, core):
                    self.assertFalse(needle in text,
                                     "a traceback's locals were printed")

    def test_d_the_runner_refuses_bad_usage_without_echoing_it(self):
        key, core = _sentinel()                # the bad argument's text
        port = ["--dry-run", "--fake-port", "9"]
        attempts = {
            "unknown argument": port + [key],
            "--dry-run without --fake-port": ["--dry-run"],
            "--fake-port without a value": ["--dry-run", "--fake-port"],
            "--fake-port not a number": ["--dry-run", "--fake-port", key],
            "--fake-port a non-ASCII digit": ["--dry-run", "--fake-port",
                                              "²"],
            "--fake-port 0": ["--dry-run", "--fake-port", "0"],
            "--fake-port 65536": ["--dry-run", "--fake-port", "65536"],
            "forwarded: not -k": port + ["--", key],
            "forwarded: -k without a pattern": port + ["--", "-k"],
            "forwarded: -k with an empty pattern": port + ["--", "-k", ""],
            "forwarded: -k with a dash pattern": port + ["--", "-k",
                                                         "-" + key],
            "forwarded: a pair, then a stray": port + ["--", "-k", "L1", key],
        }

        def never():
            raise AssertionError("the Keychain was reached")

        for n, (name, argv) in enumerate(attempts.items()):
            with self.subTest(name):
                ledger = self.tmp / f"ledger-{n}.jsonl"
                spawns, keys = [], []

                def spawn(child, env):
                    spawns.append(child)
                    return subprocess.CompletedProcess(child, 0, b"", b"")

                def acquire(**kw):
                    keys.append(kw)
                    return "k", ["k"]

                env = _clean_env(LIBRATION_LIVE_MODEL="1",
                                 LIBRATION_LIVE_LEDGER=str(ledger))
                with _patched(R, "spawn", spawn), \
                        _patched(R, "acquire_key", acquire), \
                        _patched(R, "read_key", never):
                    code, out, err = _run_main(argv, env)
                said = out + err
                self.assertEqual(code, R.EXIT_USAGE, _shown(said, key, core))
                self.assertEqual((spawns, keys), ([], []))
                self.assertFalse(ledger.exists(), "a ledger was created")
                self.assertTrue(b"REFUSED" in err, _shown(err, key, core))
                self.assertTrue(re.search(rb"argument \d+", err),
                                "the refusal names no position: "
                                + _shown(err, key, core))
                for needle in (key, core):
                    self.assertFalse(needle.encode() in said,
                                     "the refusal echoed the argument")


# ── W11 a closed fake accepts nothing more ───────────────────────────

class W11FakeCloseIsFinalTest(unittest.TestCase):
    """When `Fake.close()` returns, the fake's accept thread has ended."""

    def test_close_ends_the_accept_thread(self):
        fake = Fake(lambda body: stream())
        self.addCleanup(fake.close)
        fake.close()
        self.assertFalse(fake.accepter.is_alive())


# ── W12 the key's shape, checked at both entries ─────────────────────

def _malformed(key: str) -> dict[str, str]:
    """Each shape the runner's `check_key` refuses, around a run-time
    sentinel: an interior line break, whitespace, a control character, a
    non-ASCII letter."""
    return {name: key + mark + "tail" for name, mark in (
        ("interior LF", "\n"), ("interior CR", "\r"), ("space", " "),
        ("tab", "\t"), ("control", "\x7f"), ("non-ASCII", "é"))}


class W12KeyShapeTest(_Tmp):
    """A key outside printable ASCII is refused with exit 6 at both entries
    by the runner's one check, before the ledger or any connection, and no
    refusal names any part of it."""

    def _names_none(self, text: str, key: str, core: str, where: str):
        for part in (key, core, core[:12], core[-12:]):
            if part in text:
                self.fail(f"{where} names part of the key")

    def test_a_each_malformed_shape_is_refused_in_process(self):
        key, core = _sentinel()
        self.addCleanup(C.RUN.update, open=False, key="")
        for n, (name, bad) in enumerate(_malformed(key).items()):
            with self.subTest(shape=name):
                ledger = self.tmp / f"ledger-{n}.jsonl"
                env = {"LIBRATION_LIVE_MODEL": "1", "ANTHROPIC_API_KEY": bad,
                       "LIBRATION_LIVE_LEDGER": str(ledger),
                       "LIBRATION_LIVE_FAKE_PORT": "9"}
                err = io.StringIO()
                with contextlib.redirect_stderr(err):
                    code = C.open_run(env)
                said = err.getvalue()
                self.assertEqual(code, R.EXIT_KEY,
                                 _shown(said.encode(), key, core))
                if "ANTHROPIC_API_KEY" in env:
                    self.fail("open_run left the key in the dict it was given")
                self.assertFalse(ledger.exists(),
                                 "the ledger was created before the key check")
                self._names_none(said, key, core, "the cases' refusal")
                with self.assertRaises(R.Refused) as caught:
                    R.postprocess_key((bad + "\n").encode())
                self.assertEqual(caught.exception.code, R.EXIT_KEY)
                self._names_none(str(caught.exception), key, core,
                                 "postprocess_key's refusal")
        self.assertEqual(R.postprocess_key((key + "\n").encode()), key)

    def test_b_the_cases_run_directly_refuse_a_key_with_a_line_break(self):
        """As a process, the output being the property: no request, no
        ledger, the sentinel nowhere; a well-formed key reaches the fake."""
        key, core = _sentinel()
        for n, (name, given, want) in enumerate((
                ("interior LF", key + "\ntail", R.EXIT_KEY),
                ("interior CR", key + "\rtail", R.EXIT_KEY),
                ("well-formed", key, 0))):
            with self.subTest(shape=name):
                fake = Fake(lambda body: stream())
                self.addCleanup(fake.close)
                ledger = self.tmp / f"ledger-{n}.jsonl"
                proc = subprocess.run(
                    [sys.executable, "-P", str(CASES_PATH), "-k", "L1"],
                    cwd=str(REPO), capture_output=True, timeout=300,
                    check=False,
                    env=_clean_env(LIBRATION_LIVE_MODEL="1",
                                   ANTHROPIC_API_KEY=given,
                                   LIBRATION_LIVE_FAKE_PORT=str(fake.port),
                                   LIBRATION_LIVE_LEDGER=str(ledger)))
                fake.drain()
                said = proc.stdout + proc.stderr
                self.assertEqual(
                    proc.returncode, want,
                    f"requests at the fake {len(fake.requests)}; it "
                    f"said:\n{_shown(said, key, core)}")
                self.assertEqual(len(fake.requests), 0 if want else 1)
                self.assertEqual(ledger.exists(), not want)
                for needle in (key, core):
                    if needle.encode() in said:
                        self.fail("the sentinel (or its core) is in the "
                                  "output")


if __name__ == "__main__":
    unittest.main()
