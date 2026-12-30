"""#1840 Receiving-side cross-surface clock/chronology baseline on main@090efce0.

Integration observation / baseline ONLY (does not repeat #4006's verdict).
Follows ONE notice (plus its linked harm-correction/confession notice) on one
card across real PostgreSQL 18 (runtime role `spine_app`, `NOSUPERUSER
NOBYPASSRLS`, under `FORCE ROW LEVEL SECURITY`), live FastAPI/uvicorn serving
already-built `web/dist` + live API on loopback, and real headless Google
Chrome 159 over loopback CDP with non-loopback hosts blocked.

Every simulated timestamp, DB clock step, campus timezone, browser timezone
override, and viewport dimension is explicitly identified as SIMULATED.
Zero mocks of DB/service/UI logic, zero skipped tests, zero expectedFailure.
Local fake wire seams only; zero external network calls; zero activation of
real destinations (`tel:`, `mailto:`, export downloads, or destructive acts).

Fictional register only: `@example.edu` addresses and NANP fictional phones
`+12015550171` through `+12015550174`; zero personal names.
"""
from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
import pathlib
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import httpx  # noqa: E402
import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.sms import SendRefused  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

T1 = db_util.TENANT
SEAT = "ops-lead"
PW = "meridian-sandbox"
RELEASE = "sweep-1840-clocks/v1"
HALL = "bldg-aspen"
ANNEX = "bldg-cedar"
DESK = "seat-ops-desk"

# Fictional residents (zero personal names; phones strictly +12015550171..0174).
RES_1 = "resident-aspen-1"  # high-need; local fake SMS wire refuses
RES_2 = "resident-aspen-2"  # reached; named harmed in correction & confession
RES_3 = "resident-aspen-3"  # texts STOP; opted out
RES_4 = "resident-aspen-4"  # reached

PHONES = {
    RES_1: "+12015550171",
    RES_2: "+12015550172",
    RES_3: "+12015550173",
    RES_4: "+12015550174",
}
EMAILS = {ref: f"{ref}@example.edu" for ref in PHONES}
REPORTER_EMAIL = "reporter-aspen@example.edu"

# ── SIMULATED CLOCKS, TIMEZONES & VIEWPORTS (ALL EXPLICITLY SIMULATED) ────
SIMULATED_CAMPUS_TZ = "America/Los_Angeles"  # PST (-08:00) in Dec/Jan
SIMULATED_BROWSER_TZS = (
    "America/New_York",     # EST (-05:00): primary comparison clock (14:05)
    "UTC",                  # +00:00: matches server UTC (19:05 / 03:05)
    "America/Los_Angeles",  # PST (-08:00): matches campus TZ (11:05 / 19:05)
)
SIMULATED_VIEWPORTS = {
    "narrow": {"width": 360, "height": 800, "deviceScaleFactor": 1, "mobile": True},
    "ordinary": {"width": 1280, "height": 800, "deviceScaleFactor": 1, "mobile": False},
}

# All 5 lifecycle timestamps share the EXACT SAME local wall-clock time
# (14:05 in simulated America/New_York -05:00; 19:05 in UTC; 11:05 in
# simulated campus TZ America/Los_Angeles -08:00) on DIFFERENT calendar days,
# plus cross-UTC-midnight confession fold and confession expiry instants.
SIMULATED_SEED_AS_OF_UTC = datetime(2026, 12, 23, 12, 0, 0, tzinfo=timezone.utc)
# 1. Occurrence time submitted with explicit non-UTC offset (-04:00):
#    2026-12-24T15:05:00-04:00 == 2026-12-24T19:05:00+00:00 == 2026-12-24 14:05 -05:00
SIMULATED_OCCURRED_AT_ISO = "2026-12-24T15:05:00-04:00"
SIMULATED_OCCURRED_AT_UTC = datetime(2026, 12, 24, 19, 5, 0, tzinfo=timezone.utc)
# 1b. Report intake & Beat 1 fold (Day 1b, 14:05 -05:00):
SIMULATED_DAY1_INTAKE_UTC = datetime(2026, 12, 25, 19, 5, 0, tzinfo=timezone.utc)
# 2. Approval time of primary notice (Day 2, 14:05 -05:00; staged, not yet folded):
SIMULATED_DAY2_APPROVAL_UTC = datetime(2026, 12, 26, 19, 5, 0, tzinfo=timezone.utc)
# 3. Dispatch send_clock + Beat 2 fold recording time (Day 3, 14:05 -05:00):
#    run_send sets primary expiry = send_clock + 7 days = 2027-01-03 14:05 -05:00.
SIMULATED_DAY3_FOLD_AND_SEND_UTC = datetime(2026, 12, 27, 19, 5, 0, tzinfo=timezone.utc)
SIMULATED_PRIMARY_EXPIRY_UTC = datetime(2027, 1, 3, 19, 5, 0, tzinfo=timezone.utc)
# 4. Correction issued & Beat 3 fold (Day 4, 14:05 -05:00):
SIMULATED_DAY4_CORRECTION_UTC = datetime(2026, 12, 28, 19, 5, 0, tzinfo=timezone.utc)
# 5a. Confession authorization (Day 5, 14:05 -05:00) with explicit cross-UTC-midnight expiry:
#     2027-01-05T03:05:00+00:00 == 2027-01-04 22:05 -05:00 (NY) == 2027-01-04 19:05 -08:00 (LA)
SIMULATED_DAY5_CONFESSION_AUTH_UTC = datetime(2026, 12, 29, 19, 5, 0, tzinfo=timezone.utc)
SIMULATED_CONFESSION_EXPIRY_ISO = "2027-01-05T03:05:00+00:00"
SIMULATED_CONFESSION_EXPIRY_UTC = datetime(2027, 1, 5, 3, 5, 0, tzinfo=timezone.utc)
# 5b. Beat 4 confession dispatch & fold (cross-UTC-midnight recording time):
#     2026-12-30T03:05:00+00:00 == 2026-12-29 22:05 -05:00 (NY) == 2026-12-29 19:05 -08:00 (LA)
#     Notice: 19:05 in LA collides with 19:05 in UTC from earlier days!
SIMULATED_DAY6_CONFESSION_FOLD_UTC = datetime(2026, 12, 30, 3, 5, 0, tzinfo=timezone.utc)
# Read-only cutoff query used in Ledger AsRecordedDetails (inclusive of Day 4 correction,
# excluding Day 6 confession fold):
SIMULATED_LEDGER_CUTOFF_ISO = "2026-12-28T19:06:00+00:00"


class LocalFakeSmsWire:
    """Local in-process SMS seam; zero external network calls."""

    wire = "fake"

    def __init__(self, refuse=()):
        self.refuse = set(refuse)
        self.sent: list[str] = []
        self.messages: dict[str, str] = {}

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        if endpoint in self.refuse:
            raise SendRefused("local fake carrier refusal")
        self.sent.append(endpoint)
        self.messages[endpoint] = body
        return f"SM-{client_ref[:8]}"


class LocalFakeEmailWire:
    """Local in-process email seam; zero external network calls."""

    wire = "fake"

    def __init__(self):
        self.sent: list[str] = []
        self.messages: dict[str, tuple[str, str]] = {}

    def send(self, *, endpoint: str, subject: str, body: str, client_ref: str) -> str:
        self.sent.append(endpoint)
        self.messages[endpoint] = (subject, body)
        return f"EM-{client_ref[:8]}"


def _free_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _app_dsn() -> str:
    return make_conninfo(db_util.DSN, options="-c role=spine_app")


def _set_db_clock(target_utc: datetime, *conns) -> datetime:
    """Step the real PG18 database clock to `target_utc` via `db_util.step_clock`."""
    with psycopg.connect(db_util.DSN, autocommit=True) as probe:
        cur_db = probe.execute("SELECT clock_timestamp()").fetchone()[0].astimezone(timezone.utc)
    delta = (target_utc - cur_db).total_seconds()
    db_util.step_clock(delta, *conns)
    with psycopg.connect(db_util.DSN, autocommit=True) as probe:
        after = probe.execute("SELECT clock_timestamp()").fetchone()[0].astimezone(timezone.utc)
    return after


def _confident_understanding_answer(step: str) -> dict:
    base = {"rationale": "simulated intake assessment", "confidence": 0.9}
    return {
        "u1": {**base, "campus_relevant": True, "emergency_like": False,
               "person_implicating": False},
        "u2": {**base, "leaf": "utility.electric_power"},
        "u3": {**base, "graph_release_ref": RELEASE,
               "candidates": [{"entity_ref": HALL, "rank": 1, "score": 0.95},
                              {"entity_ref": ANNEX, "rank": 2, "score": 0.20}]},
        "u4": {**base, "urgency": "elevated", "safety_adjacent": False,
               "person_implicating": False},
        "u5": {**base},
        "u6": {**base},
        "u7": {**base, "issue_description": "north wing lighting panel outage"},
        "u8": {**base},
    }[step]


def _scripted_prompt(conn, card_id, step, card_so_far, *,
                     taxonomy_release=None, graph_release=None) -> str:
    return f"simulated prompt for {step}"


# ── Minimal stdlib RFC-6455 loopback CDP client for Chrome 159 ────────────

class _LoopbackWebSocket:
    """Stdlib-only loopback WebSocket client (RFC 6455) for Chrome CDP."""

    def __init__(self, host: str, port: int, path: str, timeout: float = 30.0):
        if host != "127.0.0.1":
            raise ValueError(f"non-loopback CDP host refused: {host!r}")
        self._sock = socket.create_connection((host, port), timeout=timeout)
        self._sock.settimeout(timeout)
        self._buf = bytearray()
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        ).encode("ascii")
        self._sock.sendall(req)
        raw = b""
        while b"\r\n\r\n" not in raw:
            chunk = self._sock.recv(4096)
            if not chunk:
                raise ConnectionError("CDP websocket handshake closed early")
            raw += chunk
        head, _, rest = raw.partition(b"\r\n\r\n")
        self._buf.extend(rest)
        status_line = head.split(b"\r\n", 1)[0]
        if b"101" not in status_line:
            raise ConnectionError(f"CDP websocket upgrade failed: {status_line!r}")
        expected = base64.b64encode(
            hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")).digest()
        ).decode("ascii")
        if expected.encode("ascii") not in head:
            raise ConnectionError("CDP websocket accept mismatch")

    def _read_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self._sock.recv(65536)
            if not chunk:
                raise ConnectionError("CDP websocket closed")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def send_text(self, text: str) -> None:
        payload = text.encode("utf-8")
        mask = os.urandom(4)
        header = bytearray([0x81])
        length = len(payload)
        if length < 126:
            header.append(0x80 | length)
        elif length < (1 << 16):
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        header.extend(mask)
        masked = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
        self._sock.sendall(bytes(header) + masked)

    def recv_text(self) -> str:
        fragments: list[bytes] = []
        while True:
            b1, b2 = self._read_exact(2)
            fin = (b1 & 0x80) != 0
            opcode = b1 & 0x0F
            masked = (b2 & 0x80) != 0
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._read_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._read_exact(8))[0]
            mask = self._read_exact(4) if masked else b""
            data = self._read_exact(length)
            if masked:
                data = bytes(b ^ mask[i & 3] for i, b in enumerate(data))
            if opcode == 0x8:
                raise ConnectionError("CDP websocket closed by peer")
            if opcode == 0x9:  # ping -> pong
                pmask = os.urandom(4)
                phead = bytes([0x8A, 0x80 | len(data)]) + pmask
                self._sock.sendall(phead + bytes(b ^ pmask[i & 3] for i, b in enumerate(data)))
                continue
            if opcode == 0xA:  # pong
                continue
            fragments.append(data)
            if fin:
                return b"".join(fragments).decode("utf-8")

    def close(self) -> None:
        try:
            self._sock.close()
        except OSError:
            pass


class HeadlessChromeCDP:
    """Real headless Google Chrome 159 driven over loopback CDP with strict teardown."""

    def __init__(self):
        self.user_data_dir = tempfile.mkdtemp(prefix="sweep-1840-chrome-")
        self.proc: subprocess.Popen | None = None
        self.ws: _LoopbackWebSocket | None = None
        self._next_id = 0
        self._events: list[dict] = []

    def start(self) -> None:
        if not os.path.exists(CHROME_BIN):
            raise FileNotFoundError(f"Chrome binary absent: {CHROME_BIN}")
        args = [
            CHROME_BIN,
            "--headless=new",
            "--remote-debugging-port=0",
            "--remote-debugging-address=127.0.0.1",
            f"--user-data-dir={self.user_data_dir}",
            "--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1, EXCLUDE localhost",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-background-networking",
            "--disable-sync",
            "--disable-extensions",
            "--disable-gpu",
            "--mute-audio",
            "--password-store=basic",
            "--use-mock-keychain",
            "about:blank",
        ]
        self.proc = subprocess.Popen(
            args,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        port_file = pathlib.Path(self.user_data_dir) / "DevToolsActivePort"
        deadline = time.monotonic() + 30.0
        port = None
        ws_path = None
        while time.monotonic() < deadline:
            if self.proc.poll() is not None:
                err = (self.proc.stderr.read() if self.proc.stderr else b"").decode(errors="replace")
                raise RuntimeError(f"Chrome exited early ({self.proc.returncode}): {err}")
            if port_file.is_file():
                lines = port_file.read_text(encoding="ascii", errors="replace").splitlines()
                if len(lines) >= 2 and lines[0].isdigit():
                    port = int(lines[0])
                    ws_path = lines[1].strip()
                    break
            time.sleep(0.05)
        if port is None or not ws_path:
            self.close()
            raise RuntimeError("Chrome did not write DevToolsActivePort within 30s")
        self.ws = _LoopbackWebSocket("127.0.0.1", port, ws_path, timeout=30.0)

    def send(self, method: str, params: dict | None = None,
             session_id: str | None = None) -> dict:
        assert self.ws is not None
        self._next_id += 1
        req_id = self._next_id
        payload: dict = {"id": req_id, "method": method}
        if params:
            payload["params"] = params
        if session_id:
            payload["sessionId"] = session_id
        self.ws.send_text(json.dumps(payload))
        while True:
            msg = json.loads(self.ws.recv_text())
            if msg.get("id") == req_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} failed: {msg['error']}")
                return msg.get("result", {})
            self._events.append(msg)

    def new_isolated_page(self) -> tuple[str, str, str]:
        ctx = self.send("Target.createBrowserContext")["browserContextId"]
        target = self.send(
            "Target.createTarget",
            {"url": "about:blank", "browserContextId": ctx},
        )["targetId"]
        sid = self.send(
            "Target.attachToTarget",
            {"targetId": target, "flatten": True},
        )["sessionId"]
        self.send("Page.enable", session_id=sid)
        self.send("Runtime.enable", session_id=sid)
        self.send("DOM.enable", session_id=sid)
        self.send("Accessibility.enable", session_id=sid)
        return ctx, target, sid

    def close_isolated_page(self, ctx: str, target: str) -> None:
        try:
            self.send("Target.closeTarget", {"targetId": target})
        except Exception:
            pass
        try:
            self.send("Target.disposeBrowserContext", {"browserContextId": ctx})
        except Exception:
            pass

    def eval_js(self, sid: str, expression: str):
        res = self.send(
            "Runtime.evaluate",
            {
                "expression": expression,
                "returnByValue": True,
                "awaitPromise": True,
            },
            session_id=sid,
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def navigate_and_wait(self, sid: str, url: str, ready_expr: str,
                          timeout: float = 20.0) -> None:
        self.send("Page.navigate", {"url": url}, session_id=sid)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            try:
                if self.eval_js(sid, ready_expr):
                    return
            except Exception:
                pass
            time.sleep(0.08)
        raise TimeoutError(f"Timed out waiting for {url} ({ready_expr})")

    def reload_and_wait(self, sid: str, ready_expr: str,
                        timeout: float = 20.0) -> None:
        self.send("Page.reload", {"ignoreCache": True}, session_id=sid)
        time.sleep(0.15)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            try:
                if self.eval_js(sid, ready_expr):
                    return
            except Exception:
                pass
            time.sleep(0.08)
        raise TimeoutError(f"Timed out waiting after reload ({ready_expr})")

    def dispatch_tab(self, sid: str, shift: bool = False) -> None:
        mods = 8 if shift else 0
        self.send(
            "Input.dispatchKeyEvent",
            {
                "type": "rawKeyDown",
                "key": "Tab",
                "code": "Tab",
                "windowsVirtualKeyCode": 9,
                "nativeVirtualKeyCode": 9,
                "modifiers": mods,
            },
            session_id=sid,
        )
        self.send(
            "Input.dispatchKeyEvent",
            {
                "type": "keyUp",
                "key": "Tab",
                "code": "Tab",
                "windowsVirtualKeyCode": 9,
                "nativeVirtualKeyCode": 9,
                "modifiers": mods,
            },
            session_id=sid,
        )

    def get_ax_nodes(self, sid: str) -> list[dict]:
        return self.send("Accessibility.getFullAXTree", session_id=sid).get("nodes", [])

    def close(self) -> None:
        if self.ws is not None:
            try:
                self.send("Browser.close")
            except Exception:
                pass
            self.ws.close()
            self.ws = None
        if self.proc is not None:
            try:
                self.proc.wait(timeout=4.0)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(os.getpgid(self.proc.pid), signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    self.proc.wait(timeout=3.0)
                except subprocess.TimeoutExpired:
                    try:
                        os.killpg(os.getpgid(self.proc.pid), signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    self.proc.wait(timeout=2.0)
            if self.proc.stderr is not None:
                try:
                    self.proc.stderr.close()
                except OSError:
                    pass
            self.proc = None
        shutil.rmtree(self.user_data_dir, ignore_errors=True)


# ── JS inspection helpers (read-only DOM/geometry; never activate links) ──

JS_EXTRACT_CASEROOM_AND_LEDGER = r"""
(() => {
  const visText = (el) => {
    if (!el) return null;
    const clone = el.cloneNode(true);
    clone.querySelectorAll('.sr-only').forEach((n) => n.remove());
    return clone.textContent.replace(/\s+/g, ' ').trim();
  };
  const surface = document.querySelector('.console .surface');
  const surfaceRect = surface ? surface.getBoundingClientRect() : null;
  const surfaceClipRight = surfaceRect ? Math.round((surfaceRect.right - 1) * 100) / 100 : null;
  const rectOf = (el) => {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    const right = Math.round(r.right * 100) / 100;
    return {
      x: Math.round(r.x * 100) / 100,
      y: Math.round(r.y * 100) / 100,
      docY: Math.round((r.y + window.scrollY) * 100) / 100,
      right,
      w: Math.round(r.width * 100) / 100,
      h: Math.round(r.height * 100) / 100,
      scrollWidth: el.scrollWidth,
      clientWidth: el.clientWidth,
      clippedX: el.scrollWidth > el.clientWidth + 1,
      clippedBySurface: surfaceClipRight !== null && right > surfaceClipRight + 0.5,
      overflowX: cs.overflowX,
      whiteSpace: cs.whiteSpace,
      lineHeight: cs.lineHeight,
    };
  };
  const attrSnap = (el) => ({
    tag: el.tagName.toLowerCase(),
    className: el.className || '',
    dateTime: el.getAttribute('datetime'),
    title: el.getAttribute('title'),
    ariaLabel: el.getAttribute('aria-label'),
    ariaDescribedby: el.getAttribute('aria-describedby'),
    ariaHidden: el.getAttribute('aria-hidden'),
    tabIndexAttr: el.getAttribute('tabindex'),
    tabIndexProp: el.tabIndex,
    visibleText: visText(el),
    fullText: (el.textContent || '').replace(/\s+/g, ' ').trim(),
    rect: rectOf(el),
  });

  const caseroom = document.querySelector('section.caseroom');
  const notices = caseroom ? Array.from(caseroom.querySelectorAll('article.casenote')).map((art, idx) => {
    const kvs = Array.from(art.querySelectorAll('.kv')).map((kv) => {
      const k = kv.querySelector('.k');
      const v = kv.querySelector('.v');
      return {
        label: k ? k.textContent.trim() : '',
        labelRect: rectOf(k),
        value: v ? attrSnap(v) : null,
      };
    });
    const conf = art.querySelector('.confession');
    return {
      index: idx,
      kicker: visText(art.querySelector('.notekick')),
      kvs,
      confession: conf ? attrSnap(conf) : null,
      hasTimeTag: art.querySelectorAll('time').length,
      text: visText(art),
    };
  }) : [];

  const led = document.querySelector('section.ledgrid');
  const chainEl = led ? led.querySelector('.lhead .verify .sealchip, .lhead .verify .mono') : null;
  const entries = led ? Array.from(led.querySelectorAll('article.lentry')).map((art) => {
    const t = art.querySelector('time.when');
    const visSpan = t ? t.querySelector('span[aria-hidden="true"]') : null;
    const srSpan = t ? t.querySelector('span.sr-only') : null;
    const chip = art.querySelector('.sealchip');
    const h4 = art.querySelector('h4');
    return {
      headline: h4 ? h4.textContent.trim() : '',
      headlineRect: rectOf(h4),
      when: t ? attrSnap(t) : null,
      whenVisibleSpan: visSpan ? { text: visSpan.textContent, ariaHidden: visSpan.getAttribute('aria-hidden') } : null,
      whenSrSpan: srSpan ? { text: srSpan.textContent, className: srSpan.className } : null,
      sealchip: chip ? attrSnap(chip) : null,
      entryRect: rectOf(art),
    };
  }) : [];

  const cutoffResult = led ? led.querySelector('.ledger-cutoff-result') : null;
  const cutoffDetails = cutoffResult ? Array.from(cutoffResult.querySelectorAll('dl dt')).map((dt) => {
    const dd = dt.nextElementSibling;
    const t = dd ? dd.querySelector('time') : null;
    return {
      term: dt.textContent.trim(),
      dd: dd ? attrSnap(dd) : null,
      timeEl: t ? attrSnap(t) : null,
    };
  }) : null;

  const controls = {};
  const recordCtrl = (key, el) => {
    if (el) {
      controls[key] = {
        tag: el.tagName.toLowerCase(),
        text: (el.textContent || '').replace(/\s+/g, ' ').trim(),
        href: el.getAttribute('href'),
        type: el.getAttribute('type'),
        rect: rectOf(el),
      };
    }
  };
  recordCtrl('safety_911', document.querySelector('a[href="tel:911"]'));
  recordCtrl('safety_campus', document.querySelector('a[href^="tel:555"]'));
  recordCtrl('safety_help', document.querySelector('a[href="/emergency-help"]'));
  recordCtrl('storm_open_card', document.querySelector('section.storm a[href^="/console?card="]'));
  recordCtrl('cna_summary', document.querySelector('details summary'));
  recordCtrl('ledger_cutoff_input', led ? led.querySelector('form.ledger-cutoff input') : null);
  recordCtrl('ledger_apply_btn', led ? led.querySelector('form.ledger-cutoff button[type="submit"]') : null);
  recordCtrl('ledger_return_btn', led ? led.querySelector('form.ledger-cutoff button[type="button"]') : null);
  recordCtrl('ledger_export_link', led ? led.querySelector('a.sealbtn') : null);
  recordCtrl('rail_freeze_cover', document.querySelector('.rail .freezecover'));

  return {
    viewport: {
      innerWidth: window.innerWidth,
      innerHeight: window.innerHeight,
      scrollY: Math.round(window.scrollY * 100) / 100,
      docScrollWidth: document.documentElement.scrollWidth,
      docClientWidth: document.documentElement.clientWidth,
      horizontalOverflow: document.documentElement.scrollWidth > document.documentElement.clientWidth,
      surfaceClipRight,
      surfaceOverflow: surface ? getComputedStyle(surface).overflow : null,
    },
    caseroomPresent: Boolean(caseroom),
    caseroomText: caseroom ? visText(caseroom) : '',
    notices,
    ledgerPresent: Boolean(led),
    chainChip: chainEl ? attrSnap(chainEl) : null,
    ledgerEntries: entries,
    cutoffDetails,
    controls,
    activeElement: document.activeElement ? {
      tag: document.activeElement.tagName.toLowerCase(),
      id: document.activeElement.id || null,
      text: (document.activeElement.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 60),
    } : null,
  };
})()
"""

JS_EXTRACT_NOTICE_PAGE = r"""
(() => {
  const rectOf = (el) => {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    return {
      x: Math.round(r.x * 100) / 100,
      y: Math.round(r.y * 100) / 100,
      w: Math.round(r.width * 100) / 100,
      h: Math.round(r.height * 100) / 100,
      scrollWidth: el.scrollWidth,
      clientWidth: el.clientWidth,
      clippedX: el.scrollWidth > el.clientWidth + 1,
    };
  };
  const main = document.querySelector('main');
  const blocks = main ? Array.from(main.children).map((el, idx) => ({
    index: idx,
    tag: el.tagName.toLowerCase(),
    text: (el.textContent || '').replace(/\s+/g, ' ').trim(),
    ariaLabelledby: el.getAttribute('aria-labelledby'),
    title: el.getAttribute('title'),
    tabIndexAttr: el.getAttribute('tabindex'),
    rect: rectOf(el),
  })) : [];
  const interactive = Array.from(
    document.querySelectorAll('a, button, input, select, textarea, [tabindex]')
  ).map((el) => ({
    tag: el.tagName.toLowerCase(),
    href: el.getAttribute('href'),
    text: (el.textContent || '').replace(/\s+/g, ' ').trim(),
    rect: rectOf(el),
  }));
  return {
    title: document.title,
    viewport: {
      innerWidth: window.innerWidth,
      innerHeight: window.innerHeight,
      docScrollWidth: document.documentElement.scrollWidth,
      docClientWidth: document.documentElement.clientWidth,
      horizontalOverflow: document.documentElement.scrollWidth > document.documentElement.clientWidth,
    },
    timeTagCount: document.querySelectorAll('time').length,
    blocks,
    interactive,
    activeElement: document.activeElement ? document.activeElement.tagName.toLowerCase() : null,
  };
})()
"""

JS_HYDRATION_OBSERVER_INIT = r"""
(() => {
  window.__sweep1840 = {
    clsTotal: 0,
    clsEntries: [],
    samples: [],
  };
  try {
    const po = new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (!entry.hadRecentInput) {
          window.__sweep1840.clsTotal += entry.value;
          const srcs = (entry.sources || []).slice(0, 6).map((s) => ({
            node: s.node ? (s.node.tagName || s.node.nodeName) : null,
            cls: s.node && s.node.className ? String(s.node.className) : null,
            prevY: s.previousRect ? Math.round(s.previousRect.y * 100) / 100 : null,
            currY: s.currentRect ? Math.round(s.currentRect.y * 100) / 100 : null,
          }));
          window.__sweep1840.clsEntries.push({
            t: Math.round(entry.startTime * 10) / 10,
            value: Math.round(entry.value * 100000) / 100000,
            sources: srcs,
          });
        }
      }
    });
    po.observe({ type: 'layout-shift', buffered: true });
  } catch (e) {}

  const capture = (label) => {
    const pick = (sel) => {
      const el = document.querySelector(sel);
      if (!el) return null;
      const r = el.getBoundingClientRect();
      return {
        x: Math.round(r.x * 100) / 100,
        y: Math.round(r.y * 100) / 100,
        w: Math.round(r.width * 100) / 100,
        h: Math.round(r.height * 100) / 100,
      };
    };
    window.__sweep1840.samples.push({
      label,
      t: Math.round(performance.now() * 10) / 10,
      hasCaseroom: Boolean(document.querySelector('section.caseroom article.casenote')),
      hasLedger: Boolean(document.querySelector('section.ledgrid article.lentry')),
      hasStorm: Boolean(document.querySelector('section.storm')),
      safety_911: pick('a[href="tel:911"]'),
      rail_card: pick('.rail .railcard'),
      rail_freeze_cover: pick('.rail .freezecover'),
      caseroom_first: pick('section.caseroom article.casenote'),
      ledger_input: pick('form.ledger-cutoff input'),
      ledger_apply: pick('form.ledger-cutoff button[type="submit"]'),
      ledger_export: pick('a.sealbtn'),
    });
  };

  let moCount = 0;
  const startObserve = () => {
    capture('domcontentloaded');
    const mo = new MutationObserver(() => {
      if (moCount < 40) {
        moCount += 1;
        capture('mut-' + moCount);
      }
    });
    if (document.body) {
      mo.observe(document.body, { childList: true, subtree: true });
    }
  };
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', startObserve, { once: true });
  } else {
    startObserve();
  }
})();
"""


def _summarize_ax_tree(nodes: list[dict]) -> list[dict]:
    """Return compact accessible role/name/description list from Chrome AXTree."""
    out = []
    for n in nodes:
        if n.get("ignored"):
            continue
        role = (n.get("role") or {}).get("value", "")
        name = (n.get("name") or {}).get("value", "")
        desc = (n.get("description") or {}).get("value", "")
        if role in ("RootWebArea", "main", "heading", "time", "StaticText",
                    "link", "button", "textbox", "generic", "article", "blockquote"):
            if name or desc or role in ("time", "button", "link", "textbox"):
                out.append({"role": role, "name": name, "description": desc})
    return out


class Sweep1840ClocksBaselineTest(unittest.TestCase):
    """5-part live PG18 + Chrome 159 receiving-side integration baseline for #1840."""

    @classmethod
    def setUpClass(cls):
        # 1. Start real PostgreSQL 18 on isolated worker container (SPINE_TEST_WORKER=5850).
        db_util.start_db()
        cls.addClassCleanup(db_util.remove_container)
        cls.addClassCleanup(db_util.stop_db)
        cls.addClassCleanup(db_util.reset_clock)

        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

        # Verify restricted runtime role spine_app (NOSUPERUSER NOBYPASSRLS) + FORCE RLS.
        cls.app_dsn = _app_dsn()
        cls.app_conn = psycopg.connect(cls.app_dsn, autocommit=True)
        cls.addClassCleanup(cls.app_conn.close)
        with cls.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            role_row = cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            ).fetchone()
            assert role_row == ("spine_app", False, False), f"unexpected role: {role_row}"
            rls_rows = cur.execute(
                "SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'spine' "
                "AND c.relname IN ('reports', 'notices', 'approvals', 'events', 'delivery_projections') "
                "ORDER BY c.relname"
            ).fetchall()
            assert all(r[1] and r[2] for r in rls_rows), f"FORCE RLS missing: {rls_rows}"
            cls.role_verification = {
                "runtime_role": role_row[0],
                "rolsuper": role_row[1],
                "rolbypassrls": role_row[2],
                "force_rls_tables": [r[0] for r in rls_rows],
            }

        # 2. Seed fictional campus fixture (campus TZ = America/Los_Angeles).
        cls._seed_fictional_campus()

        # 3. Start real live FastAPI/uvicorn subprocess serving built web/dist + API
        #    over loopback using restricted spine_app runtime role.
        cls.port = _free_loopback_port()
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        cls.server_proc = cls._start_uvicorn(cls.port, cls.app_dsn)
        cls.addClassCleanup(cls._stop_uvicorn)

        cls.http = httpx.Client(base_url=cls.base_url, timeout=20.0)
        cls.addClassCleanup(cls.http.close)

        # 4. Launch real headless Chrome 159 over loopback CDP.
        cls.chrome = HeadlessChromeCDP()
        cls.chrome.start()
        cls.addClassCleanup(cls.chrome.close)

        # 5. Drive the full 5-timestamp real notice + correction + confession lifecycle,
        #    recording every simulated clock step and capturing pre- & post-correction
        #    member notice pages live in Chrome 159.
        cls.results: dict = {
            "simulated_setup": {
                "campus_timezone_simulated": SIMULATED_CAMPUS_TZ,
                "browser_timezones_simulated": list(SIMULATED_BROWSER_TZS),
                "viewports_simulated": SIMULATED_VIEWPORTS,
                "clock_steps_simulated_utc": {},
            },
            "role_verification": cls.role_verification,
        }
        cls._run_five_timestamp_lifecycle()

    @classmethod
    def _seed_fictional_campus(cls) -> None:
        _set_db_clock(SIMULATED_SEED_AS_OF_UTC, cls.su_conn, cls.app_conn)
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            ontology = cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1"
            ).fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'sweep-1840-fixture', '2026-12-23', 'fictional clock fixture')",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic fixture\",\"run\":\"sweep-1840\"}')",
                (T1, RELEASE, ontology),
            )
            for node, kind, label in (
                (HALL, "space", "Aspen Hall"),
                (ANNEX, "space", "Cedar Hall"),
                (DESK, "duty_seat", "Operations Desk"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                    "node_id, node_type, label, epistemic_class, provenance) "
                    "VALUES (%s, %s, %s, %s, %s, %s, 'asserted_fact', '{\"source\":\"fixture\"}')",
                    (T1, RELEASE, ontology, node, kind, label),
                )
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, ontology_release, "
                "edge_type, src_node, dst_node, epistemic_class, provenance, attrs) "
                "VALUES (%s, %s, %s, 'route_to', %s, %s, 'asserted_fact', "
                "'{\"source\":\"fixture\"}', '{\"issue_class\":\"utility.electric_power\"}')",
                (T1, RELEASE, ontology, HALL, DESK),
            )
            for ref in (RES_1, RES_2, RES_3, RES_4):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                    "relation, valid_from, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                    (T1, ref, HALL, SIMULATED_SEED_AS_OF_UTC - timedelta(days=30),
                     SIMULATED_SEED_AS_OF_UTC - timedelta(hours=1), SIMULATED_SEED_AS_OF_UTC),
                )
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                    "endpoint, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                    (T1, ref, PHONES[ref], SIMULATED_SEED_AS_OF_UTC - timedelta(hours=1),
                     SIMULATED_SEED_AS_OF_UTC),
                )
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                    "endpoint, source, as_of, mirrored_at, opted_out) "
                    "VALUES (%s, %s, 'email', %s, 'sis.contacts', %s, %s, %s)",
                    (T1, ref, EMAILS[ref], SIMULATED_SEED_AS_OF_UTC - timedelta(hours=1),
                     SIMULATED_SEED_AS_OF_UTC, ref == RES_3),
                )
            cur.execute(
                "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                (SIMULATED_CAMPUS_TZ, T1),
            )
            cur.execute(
                "INSERT INTO spine.declared_dependencies (tenant_id, member_ref, target_ref, "
                "target_kind, relation, placed_at) VALUES (%s, %s, %s, 'space', 'depends on it', %s)",
                (T1, RES_1, HALL, SIMULATED_SEED_AS_OF_UTC - timedelta(days=5)),
            )

    @classmethod
    def _start_uvicorn(cls, port: int, app_dsn: str) -> subprocess.Popen:
        env = os.environ.copy()
        env["SPINE_DATABASE_URL"] = app_dsn
        env["SPINE_TENANT_ID"] = T1
        env["SPINE_SESSION_SECRET"] = "sweep-1840-fictional-session-secret"
        env["SPINE_PUBLIC_BASE_URL"] = f"http://127.0.0.1:{port}"
        proc = subprocess.Popen(
            [
                sys.executable, "-B", "-m", "uvicorn",
                "packages.spine.api.app:app",
                "--host", "127.0.0.1",
                "--port", str(port),
                "--log-level", "warning",
            ],
            cwd=str(REPO),
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        deadline = time.monotonic() + 20.0
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                err = (proc.stderr.read() if proc.stderr else b"").decode(errors="replace")
                raise RuntimeError(f"uvicorn exited early ({proc.returncode}): {err}")
            try:
                r = httpx.get(f"http://127.0.0.1:{port}/console", timeout=1.0)
                if r.status_code == 200 and "<div id=\"root\">" in r.text:
                    return proc
            except httpx.HTTPError:
                pass
            time.sleep(0.1)
        proc.terminate()
        raise RuntimeError("uvicorn did not become ready on loopback within 20s")

    @classmethod
    def _stop_uvicorn(cls) -> None:
        proc = getattr(cls, "server_proc", None)
        if proc is None:
            return
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            proc.wait(timeout=5.0)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait(timeout=2.0)
        if proc.stderr is not None:
            try:
                proc.stderr.close()
            except OSError:
                pass

    @classmethod
    def _understanding(cls) -> worker.Understanding:
        def call(step, prompt, on_progress):
            return _confident_understanding_answer(step)

        return worker.Understanding(
            call=call,
            prompts_for=_scripted_prompt,
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=lambda now: "business_hours",
            health=DbProviderHealth(lambda: psycopg.connect(cls.app_dsn, autocommit=True)),
        )

    @classmethod
    def _beat(cls, *, wire=None, mail=None, understanding=True, now=None, send_clock=None) -> dict:
        out = worker.beat(
            cls.app_conn,
            tenant_id=T1,
            adapter=wire,
            email_adapter=mail,
            understanding=(cls._understanding() if understanding else None),
            now=now,
            send_clock=send_clock,
        )
        assert out["errors"] == {}, f"worker.beat reported errors: {out}"
        return out

    @classmethod
    def _sign_in_http(cls) -> None:
        cls.http.cookies.clear()
        r = cls.http.post("/api/console/session/login", json={"handle": SEAT, "password": PW})
        assert r.status_code == 200, f"login failed: {r.status_code} {r.text}"

    @classmethod
    def _capture_notice_page_browser(cls, token: str, label: str) -> dict:
        """Observe GET /n/{token} in fresh unauthenticated Chrome context across TZs & viewports."""
        url = f"{cls.base_url}/n/{token}"
        out: dict = {"url_path": f"/n/{token}", "label": label, "by_timezone": {}, "by_viewport": {}}
        ctx, target, sid = cls.chrome.new_isolated_page()
        try:
            for tz in SIMULATED_BROWSER_TZS:
                cls.chrome.send("Emulation.setTimezoneOverride", {"timezoneId": tz}, session_id=sid)
                cls.chrome.send("Emulation.setDeviceMetricsOverride", SIMULATED_VIEWPORTS["ordinary"], session_id=sid)
                cls.chrome.navigate_and_wait(sid, url, "Boolean(document.querySelector('main h1'))")
                dom = cls.chrome.eval_js(sid, JS_EXTRACT_NOTICE_PAGE)
                ax = _summarize_ax_tree(cls.chrome.get_ax_nodes(sid))
                out["by_timezone"][tz] = {"dom": dom, "ax": ax}
            cls.chrome.send("Emulation.setTimezoneOverride", {"timezoneId": "America/New_York"}, session_id=sid)
            for vp_name, vp in SIMULATED_VIEWPORTS.items():
                cls.chrome.send("Emulation.setDeviceMetricsOverride", vp, session_id=sid)
                cls.chrome.navigate_and_wait(sid, url, "Boolean(document.querySelector('main h1'))")
                before_dom = cls.chrome.eval_js(sid, JS_EXTRACT_NOTICE_PAGE)
                ax = _summarize_ax_tree(cls.chrome.get_ax_nodes(sid))
                # Real keyboard Tab traversal (no activation!).
                tab_stops = []
                for _ in range(5):
                    cls.chrome.dispatch_tab(sid)
                    ae = cls.chrome.eval_js(
                        sid,
                        "document.activeElement ? document.activeElement.tagName.toLowerCase() : null",
                    )
                    tab_stops.append(ae)
                # Refresh geometry check (no activation).
                cls.chrome.send(
                    "Page.addScriptToEvaluateOnNewDocument",
                    {"source": JS_HYDRATION_OBSERVER_INIT},
                    session_id=sid,
                )
                cls.chrome.reload_and_wait(sid, "Boolean(document.querySelector('main h1'))")
                after_dom = cls.chrome.eval_js(sid, JS_EXTRACT_NOTICE_PAGE)
                cls_info = cls.chrome.eval_js(sid, "window.__sweep1840")
                out["by_viewport"][vp_name] = {
                    "before": before_dom,
                    "after_reload": after_dom,
                    "ax": ax,
                    "tab_stops": tab_stops,
                    "cls_total": cls_info["clsTotal"] if cls_info else None,
                }
        finally:
            cls.chrome.close_isolated_page(ctx, target)
        return out

    @classmethod
    def _run_five_timestamp_lifecycle(cls) -> None:
        steps_log = cls.results["simulated_setup"]["clock_steps_simulated_utc"]

        # 0. Resident 3 opts out via real SMS inbound webhook.
        r_stop = cls.http.post(
            "/webhooks/sms/inbound",
            json={"from_number": PHONES[RES_3], "body": "STOP"},
        )
        assert r_stop.status_code == 200, r_stop.text

        # 1. Day 1b (2026-12-25 14:05 -05:00): real report intake carrying explicit
        #    non-UTC occurred_at on Day 1 (2026-12-24T15:05:00-04:00 == 14:05 -05:00).
        t1 = _set_db_clock(SIMULATED_DAY1_INTAKE_UTC, cls.su_conn, cls.app_conn)
        steps_log["day1_occurred_at_submitted"] = SIMULATED_OCCURRED_AT_ISO
        steps_log["day1b_intake_and_beat1_db_clock"] = t1.isoformat()
        r_rep = cls.http.post(
            "/api/reports",
            json={
                "reporter_ref": REPORTER_EMAIL,
                "content_text": "Aspen Hall north stair lighting panel is dark and exit sign is out.",
                "occurred_at": SIMULATED_OCCURRED_AT_ISO,
            },
        )
        assert r_rep.status_code == 200, r_rep.text
        cls.card_id = r_rep.json()["card_id"]
        cls._beat(wire=LocalFakeSmsWire(), now=SIMULATED_DAY1_INTAKE_UTC,
                  send_clock=SIMULATED_DAY1_INTAKE_UTC)

        with cls.app_conn.cursor() as cur:
            row = cur.execute(
                "SELECT notice_id::text, state FROM spine.notices "
                "WHERE tenant_id = %s AND card_id = %s AND harm_correction = false",
                (T1, cls.card_id),
            ).fetchone()
            assert row is not None and row[1] == "draft", f"unexpected draft: {row}"
            cls.primary_notice_id = row[0]

            rep_row = cur.execute(
                "SELECT occurred_at, received_at FROM spine.reports "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, cls.card_id),
            ).fetchone()
            cls.db_report_times = {
                "occurred_at": rep_row[0].astimezone(timezone.utc).isoformat(),
                "received_at": rep_row[1].astimezone(timezone.utc).isoformat(),
            }

        # 2. Day 2 (2026-12-26 14:05 -05:00): real operator approval (staged, NOT folded yet).
        t2 = _set_db_clock(SIMULATED_DAY2_APPROVAL_UTC, cls.su_conn, cls.app_conn)
        steps_log["day2_approval_db_clock"] = t2.isoformat()
        cls._sign_in_http()
        r_pre = cls.http.get(f"/api/console/cards/{cls.card_id}/notices")
        assert r_pre.status_code == 200, r_pre.text
        rendering_hash = next(
            n["rendering_hash"]
            for n in r_pre.json()["notices"]
            if n["notice_id"] == cls.primary_notice_id
        )
        r_app = cls.http.post(
            f"/api/console/notices/{cls.primary_notice_id}/approve",
            json={
                "reason": "Aspen Hall residents need immediate stair lighting guidance.",
                "rendering_hash": rendering_hash,
            },
        )
        assert r_app.status_code == 200, r_app.text

        # 3. Day 3 (2026-12-27 14:05 -05:00): Beat 2 dispatches primary notice via local
        #    fake SMS wire (setting expiry = send_clock + 7 days = 2027-01-03 14:05 -05:00)
        #    AND folds notice.approved/notice.dispatched at Day 3 recording time!
        t3 = _set_db_clock(SIMULATED_DAY3_FOLD_AND_SEND_UTC, cls.su_conn, cls.app_conn)
        steps_log["day3_fold_and_send_db_clock"] = t3.isoformat()
        sms_wire_1 = LocalFakeSmsWire(refuse={PHONES[RES_1]})
        cls._beat(
            wire=sms_wire_1,
            now=SIMULATED_DAY3_FOLD_AND_SEND_UTC,
            send_clock=SIMULATED_DAY3_FOLD_AND_SEND_UTC,
        )
        with cls.app_conn.cursor() as cur:
            tok_row = cur.execute(
                "SELECT page_token::text, delivery_id::text, state "
                "FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s AND channel = 'sms'",
                (T1, cls.primary_notice_id, RES_2),
            ).fetchone()
            assert tok_row is not None, "no delivery row for RES_2"
            cls.primary_token = tok_row[0]
            assert f"/n/{cls.primary_token}" in sms_wire_1.messages[PHONES[RES_2]]

        # Capture PRE-CORRECTION Member Notice raw wire HTML & real Chrome 159 observations.
        cls.http.cookies.clear()
        r_n_before = cls.http.get(f"/n/{cls.primary_token}")
        assert r_n_before.status_code == 200, r_n_before.text
        cls.raw_notice_html_before_correction = r_n_before.text
        cls.browser_notice_before = cls._capture_notice_page_browser(
            cls.primary_token, "primary_before_correction"
        )

        # 4. Day 4 (2026-12-28 14:05 -05:00): real correction via POST /corrections,
        #    folded by Beat 3 at Day 4 so correction.issued.recorded_at == corrected_at.
        t4 = _set_db_clock(SIMULATED_DAY4_CORRECTION_UTC, cls.su_conn, cls.app_conn)
        steps_log["day4_correction_db_clock"] = t4.isoformat()
        cls._sign_in_http()
        r_led_pre = cls.http.get(f"/api/console/cards/{cls.card_id}/ledger")
        assert r_led_pre.status_code == 200, r_led_pre.text
        approved_event_id = next(
            e["event_id"]
            for e in r_led_pre.json()["entries"]
            if e["literal"] == "notice.approved"
        )
        r_corr = cls.http.post(
            f"/api/console/cards/{cls.card_id}/corrections",
            json={
                "reason": "Earlier notice named the north stair instead of the south stair.",
                "corrects_event_id": approved_event_id,
                "corrects_notice_id": cls.primary_notice_id,
                "harmed_recipients": [RES_2],
            },
        )
        assert r_corr.status_code == 200, r_corr.text
        cls._beat(
            wire=LocalFakeSmsWire(),
            understanding=False,
            now=SIMULATED_DAY4_CORRECTION_UTC,
            send_clock=SIMULATED_DAY4_CORRECTION_UTC,
        )
        r_led_corr = cls.http.get(f"/api/console/cards/{cls.card_id}/ledger")
        assert r_led_corr.status_code == 200, r_led_corr.text
        cls.correction_event_id = next(
            e["event_id"]
            for e in r_led_corr.json()["entries"]
            if e["literal"] == "correction.issued"
        )

        # 5a. Day 5 (2026-12-29 14:05 -05:00): real confession authorization with
        #     cross-UTC-midnight expiry (2027-01-05T03:05:00+00:00 == Jan 4 22:05 -05:00).
        t5 = _set_db_clock(SIMULATED_DAY5_CONFESSION_AUTH_UTC, cls.su_conn, cls.app_conn)
        steps_log["day5_confession_auth_db_clock"] = t5.isoformat()
        steps_log["confession_expiry_submitted"] = SIMULATED_CONFESSION_EXPIRY_ISO
        r_conf = cls.http.post(
            f"/api/console/cards/{cls.card_id}/confessions",
            json={
                "correction_event_id": cls.correction_event_id,
                "expiry": SIMULATED_CONFESSION_EXPIRY_ISO,
            },
        )
        assert r_conf.status_code == 200, r_conf.text
        with cls.app_conn.cursor() as cur:
            conf_row = cur.execute(
                "SELECT notice_id::text FROM spine.notices "
                "WHERE tenant_id = %s AND card_id = %s AND harm_correction = true",
                (T1, cls.card_id),
            ).fetchone()
            assert conf_row is not None
            cls.confession_notice_id = conf_row[0]

        # 5b. Day 6 (2026-12-30T03:05:00Z == Dec 29 22:05 -05:00 NY == Dec 29 19:05 -08:00 LA):
        #     Beat 4 dispatches confession via local fake wires & folds confession events
        #     at a cross-UTC-midnight recording timestamp.
        t6 = _set_db_clock(SIMULATED_DAY6_CONFESSION_FOLD_UTC, cls.su_conn, cls.app_conn)
        steps_log["day6_confession_fold_db_clock"] = t6.isoformat()
        sms_wire_2 = LocalFakeSmsWire()
        mail_wire_2 = LocalFakeEmailWire()
        cls._beat(
            wire=sms_wire_2,
            mail=mail_wire_2,
            understanding=False,
            now=SIMULATED_DAY6_CONFESSION_FOLD_UTC,
            send_clock=SIMULATED_DAY6_CONFESSION_FOLD_UTC,
        )
        with cls.app_conn.cursor() as cur:
            ctok = cur.execute(
                "SELECT page_token::text FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s AND channel = 'sms'",
                (T1, cls.confession_notice_id, RES_2),
            ).fetchone()
            assert ctok is not None
            cls.confession_token = ctok[0]

        # Capture POST-CORRECTION raw wire JSON & HTML from live spine_app uvicorn server.
        cls._sign_in_http()
        cls.raw_queue_json = cls.http.get("/api/console/queue").json()
        cls.raw_evidence_json = cls.http.get(f"/api/console/cards/{cls.card_id}/evidence").json()
        cls.raw_notices_json = cls.http.get(f"/api/console/cards/{cls.card_id}/notices").json()
        cls.raw_ledger_json = cls.http.get(f"/api/console/cards/{cls.card_id}/ledger").json()
        cls.raw_ledger_with_ignored_query_json = cls.http.get(
            f"/api/console/cards/{cls.card_id}/ledger",
            params={"recorded_before": SIMULATED_LEDGER_CUTOFF_ISO},
        ).json()
        cls.raw_ledger_as_recorded_json = cls.http.get(
            f"/api/console/cards/{cls.card_id}/ledger/as-recorded",
            params={"recorded_before": SIMULATED_LEDGER_CUTOFF_ISO},
        ).json()

        cls.http.cookies.clear()
        r_n_after = cls.http.get(f"/n/{cls.primary_token}")
        assert r_n_after.status_code == 200, r_n_after.text
        cls.raw_notice_html_after_correction = r_n_after.text
        r_n_conf = cls.http.get(f"/n/{cls.confession_token}")
        assert r_n_conf.status_code == 200, r_n_conf.text
        cls.raw_confession_html = r_n_conf.text

        # Capture POST-CORRECTION & CONFESSION Member Notice pages in real Chrome 159.
        cls.browser_notice_after = cls._capture_notice_page_browser(
            cls.primary_token, "primary_after_correction"
        )
        cls.browser_confession = cls._capture_notice_page_browser(
            cls.confession_token, "confession_notice"
        )

        # Open ONE authenticated Chrome browser context for /console?card={card_id}.
        cls._capture_console_matrix()

        # Optional structured dump to caller-specified scratch path (outside repo).
        dump_path = os.environ.get("SWEEP_1840_DUMP_JSON")
        if dump_path:
            pathlib.Path(dump_path).parent.mkdir(parents=True, exist_ok=True)
            pathlib.Path(dump_path).write_text(
                json.dumps(cls.results, indent=2, default=str),
                encoding="utf-8",
            )

    @classmethod
    def _authenticate_console_page(cls, sid: str) -> None:
        """Sign into /console in Chrome via real POST /api/console/session/login."""
        cls.chrome.navigate_and_wait(
            sid,
            f"{cls.base_url}/console?card={cls.card_id}",
            "Boolean(document.querySelector('main.console'))",
        )
        status = cls.chrome.eval_js(
            sid,
            f"""(async () => {{
              const r = await fetch('/api/console/session/login', {{
                method: 'POST',
                headers: {{'Content-Type': 'application/json'}},
                body: JSON.stringify({{handle: {SEAT!r}, password: {PW!r}}}),
              }});
              return r.status;
            }})()""",
        )
        assert status == 200, f"browser console login failed: {status}"

    @classmethod
    def _console_ready_expr(cls) -> str:
        return (
            "Boolean(document.querySelector('section.caseroom article.casenote')"
            " && document.querySelectorAll('section.caseroom article.casenote').length >= 2"
            " && document.querySelector('section.ledgrid article.lentry')"
            " && document.querySelector('section.ledgrid a.sealbtn')"
            " && document.querySelector('.rail .freezecover'))"
        )

    @classmethod
    def _capture_console_matrix(cls) -> None:
        url = f"{cls.base_url}/console?card={cls.card_id}"
        ctx, target, sid = cls.chrome.new_isolated_page()
        console_by_tz: dict = {}
        console_by_vp: dict = {}
        refresh_measurements: dict = {}
        try:
            cls._authenticate_console_page(sid)

            # Part 2 & Part 3: Inspect /console?card=... across all 3 simulated TZs at 1280x800.
            for tz in SIMULATED_BROWSER_TZS:
                cls.chrome.send("Emulation.setTimezoneOverride", {"timezoneId": tz}, session_id=sid)
                cls.chrome.send(
                    "Emulation.setDeviceMetricsOverride",
                    SIMULATED_VIEWPORTS["ordinary"],
                    session_id=sid,
                )
                cls.chrome.navigate_and_wait(sid, url, cls._console_ready_expr())
                dom_current = cls.chrome.eval_js(sid, JS_EXTRACT_CASEROOM_AND_LEDGER)
                ax_current = _summarize_ax_tree(cls.chrome.get_ax_nodes(sid))

                # Exercise read-only Ledger cutoff query (Apply cutoff -> AsRecordedDetails -> Return).
                cls.chrome.eval_js(
                    sid,
                    f"""(() => {{
                      const inp = document.querySelector('form.ledger-cutoff input');
                      const setter = Object.getOwnPropertyDescriptor(
                        window.HTMLInputElement.prototype, 'value'
                      ).set;
                      setter.call(inp, {SIMULATED_LEDGER_CUTOFF_ISO!r});
                      inp.dispatchEvent(new Event('input', {{bubbles: true}}));
                      document.querySelector('form.ledger-cutoff button[type="submit"]').click();
                    }})()""",
                )
                deadline = time.monotonic() + 15.0
                while time.monotonic() < deadline:
                    if cls.chrome.eval_js(sid, "Boolean(document.querySelector('.ledger-cutoff-result'))"):
                        break
                    time.sleep(0.08)
                dom_cutoff = cls.chrome.eval_js(sid, JS_EXTRACT_CASEROOM_AND_LEDGER)
                ax_cutoff = _summarize_ax_tree(cls.chrome.get_ax_nodes(sid))

                # Return to current ledger (read-only).
                cls.chrome.eval_js(
                    sid,
                    "document.querySelector('form.ledger-cutoff button[type=\"button\"]').click()",
                )
                deadline = time.monotonic() + 15.0
                while time.monotonic() < deadline:
                    if cls.chrome.eval_js(
                        sid,
                        "Boolean(!document.querySelector('.ledger-cutoff-result') && document.querySelector('a.sealbtn'))",
                    ):
                        break
                    time.sleep(0.08)

                console_by_tz[tz] = {
                    "current": {"dom": dom_current, "ax": ax_current},
                    "cutoff": {"dom": dom_cutoff, "ax": ax_cutoff},
                }

            # Part 4 & Part 5: Narrow (360x800) vs Ordinary (1280x800) under America/New_York,
            # including real keyboard Tab traversal, hydration CLS/shift, reload control movement,
            # and read-only Ledger cutoff toggle geometry shift.
            cls.chrome.send(
                "Emulation.setTimezoneOverride",
                {"timezoneId": "America/New_York"},
                session_id=sid,
            )
            script_id = cls.chrome.send(
                "Page.addScriptToEvaluateOnNewDocument",
                {"source": JS_HYDRATION_OBSERVER_INIT},
                session_id=sid,
            )["identifier"]
            try:
                for vp_name, vp in SIMULATED_VIEWPORTS.items():
                    cls.chrome.send("Emulation.setDeviceMetricsOverride", vp, session_id=sid)
                    cls.chrome.navigate_and_wait(sid, url, cls._console_ready_expr())
                    time.sleep(0.4)  # allow all async console panels to settle
                    before_dom = cls.chrome.eval_js(sid, JS_EXTRACT_CASEROOM_AND_LEDGER)
                    ax_vp = _summarize_ax_tree(cls.chrome.get_ax_nodes(sid))

                    # Focus the Ledger cutoff input (no activation!) and walk real Tab stops.
                    cls.chrome.eval_js(
                        sid,
                        "document.querySelector('a[href=\"tel:911\"]').focus()",
                    )
                    tab_sequence = []
                    seen_keys = set()
                    for step_idx in range(45):
                        ae = cls.chrome.eval_js(
                            sid,
                            """(() => {
                              const el = document.activeElement;
                              if (!el) return null;
                              const r = el.getBoundingClientRect();
                              const cs = getComputedStyle(el);
                              return {
                                tag: el.tagName.toLowerCase(),
                                id: el.id || null,
                                cls: el.className ? String(el.className) : '',
                                href: el.getAttribute('href'),
                                title: el.getAttribute('title'),
                                text: (el.textContent || '').replace(/\\s+/g, ' ').trim().slice(0, 70),
                                outlineStyle: cs.outlineStyle,
                                outlineWidth: cs.outlineWidth,
                                boxShadow: cs.boxShadow,
                                inViewportX: r.left >= -1 && r.right <= window.innerWidth + 1,
                                rect: {
                                  x: Math.round(r.x * 100) / 100,
                                  y: Math.round(r.y * 100) / 100,
                                  w: Math.round(r.width * 100) / 100,
                                  h: Math.round(r.height * 100) / 100,
                                },
                              };
                            })()""",
                        )
                        tab_sequence.append(ae)
                        key = (ae["tag"], ae["id"], ae["href"], ae["text"]) if ae else None
                        if step_idx > 2 and key == tab_sequence[0]:
                            break
                        if key in seen_keys and step_idx > 25:
                            break
                        seen_keys.add(key)
                        cls.chrome.dispatch_tab(sid)

                    # Focus the read-only Ledger cutoff input right before full reload
                    # to measure activeElement focus behavior & control geometry across reload.
                    cls.chrome.eval_js(
                        sid,
                        "document.querySelector('form.ledger-cutoff input').focus()",
                    )
                    pre_reload_dom = cls.chrome.eval_js(sid, JS_EXTRACT_CASEROOM_AND_LEDGER)

                    cls.chrome.reload_and_wait(sid, cls._console_ready_expr())
                    time.sleep(0.5)  # allow async hydration to settle completely
                    post_reload_dom = cls.chrome.eval_js(sid, JS_EXTRACT_CASEROOM_AND_LEDGER)
                    hydration = cls.chrome.eval_js(sid, "window.__sweep1840")

                    # Read-only Ledger cutoff toggle geometry shift (no external activation).
                    cls.chrome.eval_js(
                        sid,
                        f"""(() => {{
                          const inp = document.querySelector('form.ledger-cutoff input');
                          const setter = Object.getOwnPropertyDescriptor(
                            window.HTMLInputElement.prototype, 'value'
                          ).set;
                          setter.call(inp, {SIMULATED_LEDGER_CUTOFF_ISO!r});
                          inp.dispatchEvent(new Event('input', {{bubbles: true}}));
                          document.querySelector('form.ledger-cutoff button[type="submit"]').click();
                        }})()""",
                    )
                    deadline = time.monotonic() + 15.0
                    while time.monotonic() < deadline:
                        if cls.chrome.eval_js(sid, "Boolean(document.querySelector('.ledger-cutoff-result'))"):
                            break
                        time.sleep(0.08)
                    cutoff_dom = cls.chrome.eval_js(sid, JS_EXTRACT_CASEROOM_AND_LEDGER)

                    cls.chrome.eval_js(
                        sid,
                        "document.querySelector('form.ledger-cutoff button[type=\"button\"]').click()",
                    )
                    deadline = time.monotonic() + 15.0
                    while time.monotonic() < deadline:
                        if cls.chrome.eval_js(
                            sid,
                            "Boolean(!document.querySelector('.ledger-cutoff-result') && document.querySelector('a.sealbtn'))",
                        ):
                            break
                        time.sleep(0.08)
                    returned_dom = cls.chrome.eval_js(sid, JS_EXTRACT_CASEROOM_AND_LEDGER)

                    console_by_vp[vp_name] = {
                        "dom": before_dom,
                        "ax": ax_vp,
                        "tab_sequence": tab_sequence,
                    }
                    refresh_measurements[vp_name] = {
                        "pre_reload_scroll_y": pre_reload_dom["viewport"]["scrollY"],
                        "post_reload_scroll_y": post_reload_dom["viewport"]["scrollY"],
                        "pre_reload_controls": pre_reload_dom["controls"],
                        "pre_reload_active": pre_reload_dom["activeElement"],
                        "post_reload_controls": post_reload_dom["controls"],
                        "post_reload_active": post_reload_dom["activeElement"],
                        "hydration_cls_total": hydration["clsTotal"] if hydration else None,
                        "hydration_cls_entries": hydration["clsEntries"] if hydration else [],
                        "hydration_samples": hydration["samples"] if hydration else [],
                        "cutoff_controls": cutoff_dom["controls"],
                        "cutoff_first_entry_rect": (
                            cutoff_dom["ledgerEntries"][0]["entryRect"]
                            if cutoff_dom["ledgerEntries"] else None
                        ),
                        "returned_controls": returned_dom["controls"],
                        "returned_first_entry_rect": (
                            returned_dom["ledgerEntries"][0]["entryRect"]
                            if returned_dom["ledgerEntries"] else None
                        ),
                    }
            finally:
                cls.chrome.send(
                    "Page.removeScriptToEvaluateOnNewDocument",
                    {"identifier": script_id},
                    session_id=sid,
                )
        finally:
            cls.chrome.close_isolated_page(ctx, target)

        cls.results.update({
            "card_id": cls.card_id,
            "primary_notice_id": cls.primary_notice_id,
            "confession_notice_id": cls.confession_notice_id,
            "correction_event_id": cls.correction_event_id,
            "db_report_times": cls.db_report_times,
            "wire": {
                "queue": cls.raw_queue_json,
                "evidence": cls.raw_evidence_json,
                "notices": cls.raw_notices_json,
                "ledger": cls.raw_ledger_json,
                "ledger_with_ignored_recorded_before_query": cls.raw_ledger_with_ignored_query_json,
                "ledger_as_recorded": cls.raw_ledger_as_recorded_json,
                "notice_html_before_correction": cls.raw_notice_html_before_correction,
                "notice_html_after_correction": cls.raw_notice_html_after_correction,
                "confession_html": cls.raw_confession_html,
            },
            "browser": {
                "console_by_timezone": console_by_tz,
                "console_by_viewport": console_by_vp,
                "console_refresh": refresh_measurements,
                "notice_before_correction": cls.browser_notice_before,
                "notice_after_correction": cls.browser_notice_after,
                "confession_notice_page": cls.browser_confession,
            },
        })

    # ── PART 1: 5-Timestamp Multi-Day & Cross-Offset Wire & DB Separation ──
    def test_part1_five_timestamps_wire_and_db_separation(self):
        # Verify spine_app + FORCE RLS proof.
        self.assertEqual(self.role_verification["runtime_role"], "spine_app")
        self.assertFalse(self.role_verification["rolsuper"])
        self.assertFalse(self.role_verification["rolbypassrls"])
        self.assertEqual(len(self.role_verification["force_rls_tables"]), 5)

        # 1. Occurrence time stored in DB normalized to UTC (original -04:00 discarded),
        #    present in /api/console/queue, ABSENT from /evidence, /notices, /ledger, /n/{token}.
        self.assertEqual(self.db_report_times["occurred_at"], "2026-12-24T19:05:00+00:00")
        self.assertTrue(self.db_report_times["received_at"].startswith("2026-12-25T19:05:"))
        q_row = next(r for r in self.raw_queue_json["rows"] if r["card_id"] == self.card_id)
        self.assertTrue(q_row["occurred_at"].startswith("2026-12-24T19:05:00"))
        self.assertTrue(q_row["received_at"].startswith("2026-12-25T19:05:"))
        for ev_row in self.raw_evidence_json:
            self.assertNotIn("occurred_at", ev_row)
        for notice in self.raw_notices_json["notices"]:
            self.assertNotIn("occurred_at", notice)

        # 2-5. Separate calendar days at identical 14:05 (-05:00) / 19:05 UTC across all 5 timestamps.
        primary = next(
            n for n in self.raw_notices_json["notices"]
            if n["notice_id"] == self.primary_notice_id
        )
        confession = next(
            n for n in self.raw_notices_json["notices"]
            if n["notice_id"] == self.confession_notice_id
        )
        # Approval (Day 2: 2026-12-26 19:05Z), Expiry (2027-01-03 19:05Z).
        self.assertTrue(primary["approval"]["approved_at"].startswith("2026-12-26T19:05:"))
        self.assertTrue(primary["expiry"].startswith("2027-01-03T19:05:00"))
        # Correction (Day 4: 2026-12-28 19:05Z) & Confession approval (Day 5) & cross-midnight expiry.
        self.assertIsNotNone(confession["confession"])
        self.assertEqual(confession["confession"]["correction_event_id"], self.correction_event_id)
        self.assertTrue(confession["confession"]["corrected_at"].startswith("2026-12-28T19:05:"))
        self.assertTrue(confession["approval"]["approved_at"].startswith("2026-12-29T19:05:"))
        self.assertTrue(confession["expiry"].startswith("2027-01-05T03:05:00"))

        # Recording times in Card Ledger are empirically separated across days:
        entries = self.raw_ledger_json["entries"]
        by_lit: dict[str, list[dict]] = {}
        for e in entries:
            by_lit.setdefault(e["literal"], []).append(e)
        self.assertTrue(by_lit["report.received"][0]["recorded_at"].startswith("2026-12-25T19:05:"))
        self.assertNotIn("occurred_at", by_lit["report.received"][0]["payload_keys"])
        # Primary notice.approved was approved Dec 26 19:05Z, folded/recorded Dec 27 19:05Z!
        self.assertTrue(by_lit["notice.approved"][0]["recorded_at"].startswith("2026-12-27T19:05:"))
        self.assertTrue(by_lit["correction.issued"][0]["recorded_at"].startswith("2026-12-28T19:05:"))
        # Confession notice.approved was approved Dec 29 19:05Z, folded/recorded Dec 30 03:05Z!
        self.assertTrue(by_lit["notice.approved"][1]["recorded_at"].startswith("2026-12-30T03:05:"))

        # Query param `?recorded_before=...` on `/ledger` is ignored (returns full ledger),
        # whereas `/ledger/as-recorded?recorded_before=...` filters to <= 2026-12-28T19:06:00Z!
        self.assertEqual(
            len(self.raw_ledger_with_ignored_query_json["entries"]),
            len(entries),
        )
        as_rec_entries = self.raw_ledger_as_recorded_json["entries"]
        self.assertLess(len(as_rec_entries), len(entries))
        self.assertTrue(any(e["literal"] == "correction.issued" for e in as_rec_entries))
        self.assertTrue(
            all(e["recorded_at"] <= "2026-12-28T19:06:00Z" for e in as_rec_entries)
        )
        # Observed subtlety: /ledger chain.at uses Python wall clock (datetime.now(utc)),
        # while /ledger/as-recorded observed_at & chain_at_read.at use PostgreSQL statement_timestamp()!
        self.assertTrue(
            self.raw_ledger_as_recorded_json["observed_at"].startswith("2026-12-30T03:05:")
        )
        self.assertEqual(
            self.raw_ledger_as_recorded_json["chain_at_read"]["at"],
            self.raw_ledger_as_recorded_json["observed_at"],
        )

        # Member Notice HTML BEFORE vs AFTER correction:
        self.assertIn("Approved by ops-lead on 2026-12-26 19:05:", self.raw_notice_html_before_correction)
        self.assertIn("This notice is valid until 2027-01-03 19:05:00+00:00.", self.raw_notice_html_before_correction)
        self.assertIn("<blockquote", self.raw_notice_html_before_correction)
        self.assertNotIn("2026-12-24", self.raw_notice_html_before_correction)

        self.assertIn("This notice was corrected. Its words are not shown here.", self.raw_notice_html_after_correction)
        self.assertNotIn("<blockquote", self.raw_notice_html_after_correction)
        # Post-#4006: verified approval line stays visible when withheld="corrected";
        # correction time (2026-12-28) never appears on /n/{token}.
        self.assertIn("Approved by ops-lead on 2026-12-26 19:05:", self.raw_notice_html_after_correction)
        self.assertNotIn("2026-12-28", self.raw_notice_html_after_correction)
        self.assertNotIn("2026-12-27", self.raw_notice_html_after_correction)

        # Confession page carries cross-UTC-midnight expiry in raw server UTC:
        self.assertIn("Approved by ops-lead on 2026-12-29 19:05:", self.raw_confession_html)
        self.assertIn("This notice is valid until 2027-01-05 03:05:00+00:00.", self.raw_confession_html)

    # ── PART 2: Side-by-Side Keyboard-User vs AXTree Chronology (3 Surfaces) ──
    def test_part2_keyboard_vs_axtree_chronology_across_three_surfaces(self):
        ny_current = self.results["browser"]["console_by_timezone"]["America/New_York"]["current"]
        ny_cutoff = self.results["browser"]["console_by_timezone"]["America/New_York"]["cutoff"]
        dom = ny_current["dom"]

        # Surface 1: CaseRoom.tsx (post-#4006) renders YYYY-MM-DD HH:MM ±HH:MM in plain <span>
        # (no <time> tag, no title, non-focusable). Occurrence & recording times absent.
        self.assertEqual(len(dom["notices"]), 2)
        n0, n1 = dom["notices"]
        n0_kv = {kv["label"]: kv["value"] for kv in n0["kvs"]}
        n1_kv = {kv["label"]: kv["value"] for kv in n1["kvs"]}
        self.assertEqual(n0_kv["Approved"]["visibleText"], "2026-12-26 14:05 -05:00")
        self.assertEqual(n0_kv["Approved"]["tag"], "span")
        self.assertIsNone(n0_kv["Approved"]["dateTime"])
        self.assertIsNone(n0_kv["Approved"]["title"])
        self.assertEqual(n0_kv["Expiry"]["visibleText"], "2027-01-03 14:05 -05:00")
        self.assertEqual(n0["hasTimeTag"], 0)

        self.assertEqual(n1_kv["Approved"]["visibleText"], "2026-12-29 14:05 -05:00")
        self.assertEqual(n1_kv["Expiry"]["visibleText"], "2027-01-04 22:05 -05:00")
        self.assertIsNotNone(n1["confession"])
        self.assertIn("sealed 2026-12-28 14:05 -05:00", n1["confession"]["visibleText"])
        self.assertEqual(n1["hasTimeTag"], 0)
        # Neither occurrence time (Dec 24) nor recording times (Dec 25/27/30) appear in CaseRoom.
        self.assertNotIn("2026-12-24", dom["caseroomText"])
        self.assertNotIn("2026-12-25", dom["caseroomText"])
        self.assertNotIn("2026-12-27", dom["caseroomText"])

        # Surface 2: Ledger.tsx — sighted keyboard-only user sees IDENTICAL "14:05"
        # across 3 distinct calendar days (Dec 25, Dec 27, Dec 28) with NO date, NO offset,
        # and unfocusable mouse-only <time title="...">; AXTree carries raw UTC ISO via .sr-only!
        entries = dom["ledgerEntries"]
        same_clock_entries = [
            e for e in entries if e["when"]["visibleText"] == "14:05"
        ]
        distinct_days_colliding_at_1405 = {
            e["when"]["dateTime"][:10] for e in same_clock_entries
        }
        self.assertEqual(
            distinct_days_colliding_at_1405,
            {"2026-12-25", "2026-12-27", "2026-12-28"},
            f"expected 3 distinct days colliding visibly at '14:05': {distinct_days_colliding_at_1405}",
        )
        for e in same_clock_entries:
            self.assertEqual(e["when"]["tag"], "time")
            self.assertEqual(e["when"]["visibleText"], "14:05")
            self.assertEqual(e["whenVisibleSpan"]["ariaHidden"], "true")
            self.assertEqual(e["whenSrSpan"]["text"], e["when"]["dateTime"])
            self.assertEqual(e["when"]["title"], e["when"]["dateTime"])
            self.assertIsNone(e["when"]["tabIndexAttr"])
            self.assertEqual(e["when"]["tabIndexProp"], -1)
            # Sealchip carries HH:MM:SS only (no date, no offset, no title, no <time>).
            self.assertRegex(e["sealchip"]["visibleText"], r"· sealed 14:05:\d{2}$")
            self.assertIsNone(e["sealchip"]["title"])

        # Chain header sealchip carries HH:MM only (no date, no offset, no <time>).
        self.assertRegex(
            dom["chainChip"]["visibleText"],
            r"^chain verified \d{2}:\d{2} · \d+ entries · 0 breaks$",
        )
        self.assertIsNone(dom["chainChip"]["title"])

        # Verify Chrome AXTree contains full ISO from .sr-only for Ledger <time> nodes
        # AND does NOT contain bare "14:05" as a StaticText (hidden by aria-hidden="true").
        ax_names = [n["name"] for n in ny_current["ax"]]
        self.assertTrue(any("2026-12-25T19:05:" in name for name in ax_names))
        self.assertTrue(any("2026-12-27T19:05:" in name for name in ax_names))
        self.assertTrue(any("2026-12-28T19:05:" in name for name in ax_names))
        self.assertTrue(any("2026-12-30T03:05:" in name for name in ax_names))
        self.assertFalse(any(name == "14:05" for name in ax_names))
        # Meanwhile CSS `text-transform: uppercase` on `.sealchip` causes Chrome's AXTree
        # to expose `· SEALED 14:05:xx` and `· SEALED 22:05:xx` (local EST, NO offset!)
        # inside the same entry whose `<time>` announces raw UTC ISO (`2026-12-30T03:05:...Z`).
        self.assertTrue(any("· SEALED 14:05:" in name for name in ax_names))
        self.assertTrue(any("· SEALED 22:05:" in name for name in ax_names))

        # Cutoff mode AsRecordedDetails exposes full UTC ISO in visible <time> elements,
        # while entry .when remains bare HH:MM ("14:05").
        cutoff_terms = {d["term"]: d for d in ny_cutoff["dom"]["cutoffDetails"]}
        self.assertEqual(
            cutoff_terms["Cutoff returned by the server"]["timeEl"]["visibleText"],
            "2026-12-28T19:06:00Z",
        )
        self.assertTrue(
            cutoff_terms["Read started"]["timeEl"]["visibleText"].startswith("2026-12-30T03:05:")
        )
        self.assertEqual(
            ny_cutoff["dom"]["chainChip"]["visibleText"].split(" · ")[0],
            "chain verified 22:05",  # PG statement_timestamp() 03:05Z rendered in NY EST!
        )

        # Surface 3: Member Notice /n/{token} (pre- & post-correction) has 0 <time> tags,
        # plain <p> text identical between visible DOM and AXTree, raw UTC Python str(dt).
        for snap in (self.browser_notice_before, self.browser_notice_after):
            ndom = snap["by_timezone"]["America/New_York"]["dom"]
            nax = [n["name"] for n in snap["by_timezone"]["America/New_York"]["ax"]]
            self.assertEqual(ndom["timeTagCount"], 0)
            self.assertTrue(
                any("Approved by ops-lead on 2026-12-26 19:05:" in b["text"] for b in ndom["blocks"])
            )
            self.assertTrue(
                any("This notice is valid until 2027-01-03 19:05:00+00:00." in b["text"] for b in ndom["blocks"])
            )
            self.assertTrue(
                any("Approved by ops-lead on 2026-12-26 19:05:" in name for name in nax)
            )

    # ── PART 3: Cross-Offset / Timezone Matrix ──
    def test_part3_cross_offset_timezone_matrix(self):
        by_tz = self.results["browser"]["console_by_timezone"]

        # CaseRoom.tsx adapts to browser timezone override (showing local date + time + offset),
        # splitting cross-UTC-midnight confession expiry (2027-01-05T03:05:00Z) across calendar days!
        exp_by_tz = {}
        for tz in SIMULATED_BROWSER_TZS:
            n1_kv = {kv["label"]: kv["value"]["visibleText"] for kv in by_tz[tz]["current"]["dom"]["notices"][1]["kvs"]}
            exp_by_tz[tz] = n1_kv["Expiry"]
        self.assertEqual(exp_by_tz["America/New_York"], "2027-01-04 22:05 -05:00")
        self.assertEqual(exp_by_tz["UTC"], "2027-01-05 03:05 +00:00")
        self.assertEqual(exp_by_tz["America/Los_Angeles"], "2027-01-04 19:05 -08:00")

        # Server-rendered /n/{confession_token} IGNORES both browser TZ and campus TZ (America/Los_Angeles),
        # emitting raw UTC 2027-01-05 03:05:00+00:00 across ALL 3 browser timezones!
        for tz in SIMULATED_BROWSER_TZS:
            c_blocks = [b["text"] for b in self.browser_confession["by_timezone"][tz]["dom"]["blocks"]]
            self.assertIn("This notice is valid until 2027-01-05 03:05:00+00:00.", c_blocks)

        # Ledger.tsx cross-midnight fold (2026-12-30T03:05:xxZ):
        #   - In NY (-05:00): visible .when = "22:05" (Dec 29 local), AXTree .sr-only = "2026-12-30T03:05:...Z" (Dec 30 UTC!),
        #     and sealchip = "sealed 22:05:xx" (local EST, NO offset!).
        #   - In UTC (+00:00): visible .when = "03:05" (Dec 30), earlier entries = "19:05".
        #   - In LA (-08:00, campus TZ): visible .when = "19:05" (Dec 29 PST) — COLLIDING at "19:05"
        #     with earlier events' UTC clock "19:05"!
        ny_conf_entry = [
            e for e in by_tz["America/New_York"]["current"]["dom"]["ledgerEntries"]
            if e["when"]["dateTime"].startswith("2026-12-30T03:05:")
        ][0]
        utc_conf_entry = [
            e for e in by_tz["UTC"]["current"]["dom"]["ledgerEntries"]
            if e["when"]["dateTime"].startswith("2026-12-30T03:05:")
        ][0]
        la_conf_entry = [
            e for e in by_tz["America/Los_Angeles"]["current"]["dom"]["ledgerEntries"]
            if e["when"]["dateTime"].startswith("2026-12-30T03:05:")
        ][0]
        self.assertEqual(ny_conf_entry["when"]["visibleText"], "22:05")
        self.assertTrue(ny_conf_entry["whenSrSpan"]["text"].startswith("2026-12-30T03:05:"))
        self.assertRegex(ny_conf_entry["sealchip"]["visibleText"], r"· sealed 22:05:\d{2}$")

        self.assertEqual(utc_conf_entry["when"]["visibleText"], "03:05")
        self.assertEqual(la_conf_entry["when"]["visibleText"], "19:05")
        # Earlier Dec 27 event in UTC is ALSO "19:05": same bare HH:MM across two different instants/offsets!
        utc_dec27_entry = [
            e for e in by_tz["UTC"]["current"]["dom"]["ledgerEntries"]
            if e["when"]["dateTime"].startswith("2026-12-27T19:05:")
        ][0]
        self.assertEqual(utc_dec27_entry["when"]["visibleText"], "19:05")
        self.assertEqual(la_conf_entry["when"]["visibleText"], utc_dec27_entry["when"]["visibleText"])

    # ── PART 4: Narrow (360x800) vs Ordinary (1280x800) Viewports & Keyboard Traversal ──
    def test_part4_narrow_vs_ordinary_viewports_and_keyboard_traversal(self):
        by_vp = self.results["browser"]["console_by_viewport"]
        for vp_name, expected_w in (("narrow", 360), ("ordinary", 1280)):
            dom = by_vp[vp_name]["dom"]
            self.assertEqual(dom["viewport"]["innerWidth"], expected_w)
            self.assertFalse(
                dom["viewport"]["horizontalOverflow"],
                f"/console overflowed horizontally at {vp_name}: {dom['viewport']}",
            )
            # Document-level horizontalOverflow stays False at both widths, BUT at 360px
            # `.console .surface` (`overflow: hidden`) silently clips CaseRoom timestamps
            # and Ledger `.sealchip` because `<Ledger>` widens the `1fr` grid track past 359px!
            self.assertEqual(dom["viewport"]["surfaceOverflow"], "hidden")
            for notice in dom["notices"]:
                for kv in notice["kvs"]:
                    if kv["label"] in ("Approved", "Expiry"):
                        self.assertFalse(kv["value"]["rect"]["clippedX"])
                        self.assertGreater(kv["value"]["rect"]["h"], 0)
                        if vp_name == "narrow":
                            self.assertTrue(
                                kv["value"]["rect"]["clippedBySurface"],
                                f"expected 360px surface clip on {kv['label']}: {kv['value']['rect']}",
                            )
                        else:
                            self.assertFalse(kv["value"]["rect"]["clippedBySurface"])
            if vp_name == "narrow":
                self.assertTrue(dom["ledgerEntries"][0]["sealchip"]["rect"]["clippedBySurface"])
            else:
                self.assertFalse(dom["ledgerEntries"][0]["sealchip"]["rect"]["clippedBySurface"])
            # Real keyboard Tab traversal never lands on any <time> element (mouse-only title unreachable!).
            tab_seq = [t for t in by_vp[vp_name]["tab_sequence"] if t is not None]
            self.assertGreater(len(tab_seq), 5)
            self.assertFalse(any(t["tag"] == "time" for t in tab_seq))
            self.assertFalse(
                any(t["title"] and "2026-12-" in t["title"] for t in tab_seq),
                "keyboard Tab unexpectedly reached a timestamp title attribute",
            )
            # Member Notice pages at both widths: zero horizontal overflow, zero interactive controls.
            for snap in (self.browser_notice_before, self.browser_notice_after, self.browser_confession):
                ndom = snap["by_viewport"][vp_name]["before"]
                self.assertEqual(ndom["viewport"]["innerWidth"], expected_w)
                self.assertFalse(ndom["viewport"]["horizontalOverflow"])
                self.assertEqual(ndom["interactive"], [])
                self.assertTrue(all(s == "body" for s in snap["by_viewport"][vp_name]["tab_stops"]))

    # ── PART 5: Control Movement on Refresh (Without Activating Real Destinations) ──
    def test_part5_control_movement_on_refresh_and_hydration(self):
        ref = self.results["browser"]["console_refresh"]
        for vp_name in ("narrow", "ordinary"):
            m = ref[vp_name]
            # Before reload we focused the Ledger cutoff input (scrolling down);
            # after full reload focus resets to body and scrollY resets to 0.
            self.assertEqual(m["pre_reload_active"]["tag"], "input")
            self.assertEqual(m["post_reload_active"]["tag"], "body")
            self.assertGreater(m["pre_reload_scroll_y"], 1000)
            self.assertEqual(m["post_reload_scroll_y"], 0)

            # Settled pre- vs post-reload document-relative coordinates match (0px docY drift
            # once hydrated), while viewport Y shifts by full scroll reset and mid-load
            # hydration shifts controls dynamically as async panels mount!
            for key in ("safety_911", "safety_campus", "safety_help",
                        "ledger_cutoff_input", "ledger_apply_btn", "ledger_return_btn",
                        "ledger_export_link", "rail_freeze_cover"):
                self.assertIn(key, m["pre_reload_controls"], f"missing pre {key} at {vp_name}")
                self.assertIn(key, m["post_reload_controls"], f"missing post {key} at {vp_name}")
                pre_r = m["pre_reload_controls"][key]["rect"]
                post_r = m["post_reload_controls"][key]["rect"]
                self.assertLessEqual(abs(post_r["docY"] - pre_r["docY"]), 2.0, f"{key} docY drifted at {vp_name}")

            # Hydration observer captured CLS metric and mutation samples during /console load.
            self.assertIsNotNone(m["hydration_cls_total"])
            self.assertGreater(len(m["hydration_samples"]), 0)

            # Read-only Ledger cutoff toggle unmounts Export link and shifts first ledger entry down
            # when AsRecordedDetails mounts, then restores Export link on Return to current ledger.
            self.assertNotIn("ledger_export_link", m["cutoff_controls"])
            self.assertIn("ledger_export_link", m["returned_controls"])
            self.assertIsNotNone(m["cutoff_first_entry_rect"])
            self.assertIsNotNone(m["returned_first_entry_rect"])
            self.assertGreater(
                m["cutoff_first_entry_rect"]["y"],
                m["returned_first_entry_rect"]["y"],
                "AsRecordedDetails did not push ledger entries downward when cutoff was applied",
            )

            # Member Notice pages have 0.0 CLS and exact 0px reload movement.
            for snap in (self.browser_notice_before, self.browser_notice_after):
                vp_snap = snap["by_viewport"][vp_name]
                self.assertEqual(vp_snap["cls_total"], 0)
                for b_pre, b_post in zip(vp_snap["before"]["blocks"], vp_snap["after_reload"]["blocks"]):
                    self.assertEqual(b_pre["rect"], b_post["rect"])


if __name__ == "__main__":
    unittest.main()
