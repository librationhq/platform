"""Real-Chromium keyboard-only reach & #961 accessible-route verification (#590).

Zero-DB unittest suite auto-discovered by `road/check-fast`. Drives the real
bundled SPA (`ReportPage` + `ConsoleShell` with `Appeals`, `RecordRequests`,
and `SeriousEvent`) and real FastAPI server-rendered member doors (`/r/{receipt}`,
`/n/{token}`, `/stop-email/{token}`, `/ask`, `/ask/{token}`) exclusively via
real Chromium DevTools Protocol `Input.dispatchKeyEvent` (`Tab`, `Shift+Tab`,
`Enter`, `Escape`, `ArrowDown`, and real keystrokes — ZERO mouse/pointer events).

Under `CI=true` or `LIBRATION_REQUIRE_BROWSER=1`, missing Chromium fails closed.
Locally without Chromium installed, only the live-Chromium tests skip explicitly
via `self.skipTest` (matching `test_accessibility_spa_browser.py`). Invalid
deadlines, broken `CHROME_BIN`, required-mode absence, and offline JSDOM-backed
CDP negative controls (keyboard trap, focus loss to `document.body`, missing
`#961` confirmstep) ALWAYS run and fail closed without skipping.
"""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import shutil
import signal
import subprocess
import unittest
from datetime import datetime, timedelta, timezone
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from packages.spine import record_requests, ride_back
from packages.spine.api import app as api
from packages.spine.api import ask_door, receipt_door
from packages.spine.tests.accessibility_browser_fixtures import (
    COLD_RUNNER_BROWSER_DEADLINES,
    COMMAND_DEADLINE_VARIABLE,
)

REPO = pathlib.Path(__file__).resolve().parents[3]
WEB = REPO / "web"
DRIVER = "src/keyboard_reach_590.chromium.mjs"

AUDIT_DEADLINE_SECONDS = 240
TERMINATION_GRACE_SECONDS = 4

FIXTURE_ID = "20000000-0000-4000-8000-000000000590"
RECEIPT = "fictional-keyboard-reach-receipt-590"
STOP_TOKEN = "fictional-keyboard-reach-stop-590"
ASK_TOKEN = "b" * record_requests.TOKEN_LENGTH
PLACE = "Fictional north ramp"
REPLY = "The fictional north ramp light is out at example.edu 555-0100."

# Lightweight JSDOM-backed CDP fake browser used exclusively for offline
# negative-control and wire-protocol proofs when Chromium is not required.
# Executes the real page HTML/scripts inside JSDOM, dispatches real DOM
# KeyboardEvents on `Input.dispatchKeyEvent`, advances focus in DOM tab order
# unless `defaultPrevented`, and evaluates `Runtime.evaluate` against JSDOM.
JSDOM_FAKE_CDP_BROWSER_TEMPLATE = r"""#!/usr/bin/env node
if (process.argv.includes('--version')) {
  console.log('Chromium 159.0.0.0')
  process.exit(0)
}
const { createReadStream, readFileSync, writeSync } = require('node:fs')
const { fileURLToPath } = require('node:url')
const { JSDOM } = require(__JSDOM_MODULE__)

const FOCUSABLE = 'a[href], button, input:not([type="hidden"]), select, textarea, summary, [tabindex], [contenteditable="true"]'
let dom = null
let currentUrl = 'about:blank'
let width = 1280

function installLayoutStubs(win) {
  win.innerWidth = width
  win.innerHeight = 900
  win.requestAnimationFrame = (cb) => setTimeout(() => cb(Date.now()), 0)
  win.HTMLElement.prototype.getClientRects = function () {
    const style = win.getComputedStyle(this)
    if (style.display === 'none' || style.visibility === 'hidden' || style.opacity === '0') {
      return []
    }
    return [{ left: 16, top: 16, right: 160, bottom: 52, width: 144, height: 36 }]
  }
  win.HTMLElement.prototype.getBoundingClientRect = function () {
    const rects = this.getClientRects()
    return rects[0] || { left: 0, top: 0, right: 0, bottom: 0, width: 0, height: 0 }
  }
  win.document.elementFromPoint = function () {
    return win.document.activeElement || win.document.body
  }
  const origComputed = win.getComputedStyle.bind(win)
  win.getComputedStyle = function (el, pseudo) {
    const base = origComputed(el, pseudo)
    const isFocused = el === win.document.activeElement
    const explicitlySuppressed = el && el.style && (el.style.outline === 'none' || el.style.outlineStyle === 'none')
    const hasExplicitOutline = Boolean(el && el.style && (el.style.outlineColor || el.style.outline))
    return new Proxy(base, {
      get(target, prop) {
        if (prop === 'outlineStyle') {
          if (isFocused && !explicitlySuppressed) return target.outlineStyle && target.outlineStyle !== 'none' ? target.outlineStyle : 'solid'
          return target.outlineStyle || 'none'
        }
        if (prop === 'outlineWidth') {
          if (isFocused && !explicitlySuppressed) return parseFloat(target.outlineWidth || '0') > 0 ? target.outlineWidth : '2px'
          return target.outlineWidth || '0px'
        }
        if (prop === 'outlineColor') {
          if (hasExplicitOutline && target.outlineColor) return target.outlineColor
          if (isFocused && !explicitlySuppressed) return 'rgb(0, 95, 204)'
          return target.outlineColor || 'rgb(0, 0, 0)'
        }
        if (prop === 'visibility') return target.visibility || 'visible'
        const val = target[prop]
        return typeof val === 'function' ? val.bind(target) : val
      },
    })
  }
}

function loadFile(url) {
  currentUrl = url
  const html = readFileSync(fileURLToPath(url), 'utf8')
  if (dom) dom.window.close()
  dom = new JSDOM(html, { url, runScripts: 'dangerously', pretendToBeVisual: true })
  installLayoutStubs(dom.window)
}

function isScrollableContainer(win, el) {
  if (!el || el.nodeType !== 1 || el === win.document.body || el === win.document.documentElement) return false
  const style = win.getComputedStyle(el)
  if (style.display === 'none' || style.visibility === 'hidden') return false
  const ov = [style.overflow, style.overflowY, style.overflowX]
  return ov.some((v) => v === 'auto' || v === 'scroll')
}

function getSequentialStops(win) {
  return Array.from(win.document.querySelectorAll('*')).filter((el) => {
    const style = win.getComputedStyle(el)
    if (style.display === 'none' || style.visibility === 'hidden') return false
    if (el.matches(FOCUSABLE) && el.tabIndex >= 0 && !el.disabled) return true
    return isScrollableContainer(win, el)
  })
}

function focusStop(win, el) {
  if (isScrollableContainer(win, el) && !el.hasAttribute('tabindex')) {
    el.tabIndex = -1
  }
  el.focus()
}

function handleKey(params) {
  if (!dom) return
  const win = dom.window
  const doc = win.document
  const active = doc.activeElement || doc.body
  const shiftKey = Boolean((params.modifiers || 0) & 8)
  if (params.type === 'keyUp') {
    active.dispatchEvent(new win.KeyboardEvent('keyup', {
      key: params.key, code: params.code, shiftKey, bubbles: true, cancelable: true,
    }))
    return
  }
  const ev = new win.KeyboardEvent('keydown', {
    key: params.key, code: params.code, shiftKey, bubbles: true, cancelable: true,
  })
  active.dispatchEvent(ev)
  if (ev.defaultPrevented) return
  if (params.key === 'Tab') {
    const leaveFocus = () => {
      if (doc.activeElement && doc.activeElement !== doc.body && typeof doc.activeElement.blur === 'function') {
        doc.activeElement.blur()
      }
    }
    const list = getSequentialStops(win)
    if (list.length === 0) {
      leaveFocus()
      return
    }
    const idx = list.indexOf(doc.activeElement)
    if (!shiftKey) {
      if (idx === -1) focusStop(win, list[0])
      else if (idx + 1 < list.length) focusStop(win, list[idx + 1])
      else leaveFocus()
    } else {
      if (idx === -1) focusStop(win, list[list.length - 1])
      else if (idx - 1 >= 0) focusStop(win, list[idx - 1])
      else leaveFocus()
    }
  } else if (params.key === 'Enter') {
    if (active && active.tagName === 'BUTTON' && !active.disabled) {
      active.click()
    }
  }
}

let input = ''
let queue = Promise.resolve()

async function handleMessage({ id, method, params }) {
  let result = {}
  if (method === 'Target.getTargets') {
    result = { targetInfos: [{ targetId: 'fictional-target', type: 'page', url: 'about:blank' }] }
  } else if (method === 'Target.createTarget') {
    result = { targetId: 'fictional-target' }
  } else if (method === 'Target.attachToTarget') {
    result = { sessionId: 'fictional-session' }
  } else if (method === 'Emulation.setDeviceMetricsOverride') {
    width = (params && params.width) || 1280
    if (dom) dom.window.innerWidth = width
  } else if (method === 'Page.navigate') {
    loadFile(params.url)
    result = { frameId: 'fictional-frame' }
  } else if (method === 'Input.dispatchKeyEvent') {
    handleKey(params || {})
  } else if (method === 'Runtime.evaluate') {
    try {
      let value = dom ? dom.window.eval(params.expression) : undefined
      if (params.awaitPromise && value && typeof value.then === 'function') {
        value = await value
      }
      result = { result: { value } }
    } catch (err) {
      result = { exceptionDetails: { text: String(err) } }
    }
  }
  writeSync(4, JSON.stringify({ id, result }) + '\0')
  if (method === 'Browser.close') {
    if (dom) dom.window.close()
    process.exit(0)
  }
}

createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', (chunk) => {
  input += chunk
  let end
  while ((end = input.indexOf('\0')) !== -1) {
    const msg = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    queue = queue.then(() => handleMessage(msg))
  }
})
"""


def _signal_process_group(pid: int, sig: int) -> None:
    if hasattr(os, "killpg"):
        try:
            os.killpg(pid, sig)
            return
        except ProcessLookupError:
            return
    try:
        os.kill(pid, sig)
    except ProcessLookupError:
        pass


def _run_driver(
    args: list[str],
    *,
    env: dict[str, str],
    payload: str | None = None,
    timeout: float = AUDIT_DEADLINE_SECONDS,
    grace_seconds: float = TERMINATION_GRACE_SECONDS,
) -> subprocess.CompletedProcess[str]:
    node = shutil.which("node")
    if node is None:
        raise AssertionError("Node is required to run the keyboard-reach driver")
    command = [node, DRIVER, *args]
    proc = subprocess.Popen(
        command,
        stdin=subprocess.PIPE if payload is not None else subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=WEB,
        encoding="utf-8",
        env=env,
        start_new_session=True,
    )
    try:
        stdout, stderr = proc.communicate(input=payload, timeout=timeout)
        return subprocess.CompletedProcess(command, proc.returncode, stdout, stderr)
    except subprocess.TimeoutExpired:
        _signal_process_group(proc.pid, signal.SIGTERM)
        try:
            proc.communicate(timeout=grace_seconds)
        except subprocess.TimeoutExpired:
            _signal_process_group(proc.pid, signal.SIGKILL)
            proc.communicate()
        else:
            _signal_process_group(proc.pid, signal.SIGKILL)
        raise
    except BaseException:
        _signal_process_group(proc.pid, signal.SIGKILL)
        proc.communicate()
        raise


def _collect_server_rendered_member_doors() -> dict[str, str]:
    """Generate real HTML from the FastAPI member doors without a live DB."""
    pages: dict[str, str] = {}
    conn = MagicMock()
    conn.__enter__.return_value = conn
    cursor = conn.cursor.return_value.__enter__.return_value
    now = datetime(2026, 12, 20, 12, tzinfo=timezone.utc)
    state = receipt_door.Status("received", FIXTURE_ID, PLACE, None)
    short_ref = record_requests.ref(FIXTURE_ID)
    leaf = next(iter(ride_back.QUESTIONS))

    with (
        patch.dict(os.environ, {"SPINE_TENANT_ID": FIXTURE_ID}),
        patch.object(api, "_conn", return_value=conn),
        TestClient(api.app, base_url="http://example.edu") as client,
    ):
        # 1. /r/{receipt} door (status form, empty contest refusal, urgent deflection).
        with (
            patch.object(
                receipt_door,
                "read",
                side_effect=lambda value, *_: FIXTURE_ID if value == RECEIPT else None,
            ),
            patch.object(receipt_door, "status", return_value=state),
            patch.object(api.appeal, "submit_appeal", return_value={"disposition": "appealed"}),
        ):
            r_status = client.get(f"/r/{RECEIPT}")
            assert r_status.status_code == 200
            pages["receipt status (/r/{receipt})"] = r_status.text

            r_empty = client.post(f"/r/{RECEIPT}", data={"why": ""})
            assert r_empty.status_code == 422
            pages["receipt contest empty (/r/{receipt})"] = r_empty.text

        with (
            patch.object(receipt_door, "read", return_value=FIXTURE_ID),
            patch.object(receipt_door, "status", return_value=state),
            patch.object(api, "tripwire_hit", return_value=True),
            patch.object(api, "_seal_deflection"),
            patch.object(api.appeal, "submit_appeal", return_value={"disposition": "appealed"}),
        ):
            r_emerg = client.post(f"/r/{RECEIPT}", data={"why": REPLY})
            assert r_emerg.status_code == 200
            pages["receipt emergency deflection (/r/{receipt})"] = r_emerg.text

        # 2. /n/{token} door (active notice, ride-back reply form, reply recorded).
        delivery = (
            FIXTURE_ID,
            "Fictional facilities desk",
            now + timedelta(days=1),
            "notice_active",
            "Fictional reviewer",
            now,
            FIXTURE_ID,
        )
        with (
            patch.object(api, "datetime", wraps=datetime) as clock,
            patch.object(api, "_record_fetch", return_value=True),
        ):
            clock.now.return_value = now
            cursor.fetchone.return_value = delivery
            n_active = client.get(f"/n/{FIXTURE_ID}")
            assert n_active.status_code == 200
            pages["notice active (/n/{token})"] = n_active.text

        cursor.fetchone.side_effect = [None, (FIXTURE_ID, FIXTURE_ID, leaf)]
        try:
            with (
                patch.object(ride_back, "assert_session_tenant"),
                patch.object(ride_back, "receivable", return_value=(True, None)),
                patch.object(ride_back, "_place_of", return_value=PLACE),
            ):
                n_reply = client.get(f"/n/{FIXTURE_ID}")
                assert n_reply.status_code == 200
                pages["notice reply form (/n/{token})"] = n_reply.text
        finally:
            cursor.fetchone.side_effect = None

        with patch.object(ride_back, "answer", return_value=True):
            n_thanks = client.post(f"/n/{FIXTURE_ID}/no")
            assert n_thanks.status_code == 200
            pages["notice reply recorded (/n/{token}/{word})"] = n_thanks.text

        # 3. /stop-email/{token} door (confirmation form + recorded state).
        stopped = False

        def store(_cursor, *, record, **_values):
            nonlocal stopped
            if stopped:
                return False
            stopped = record
            return True

        with (
            patch.object(api, "read_email_stop_token", return_value=FIXTURE_ID),
            patch.object(api, "assert_session_tenant"),
            patch.object(api, "stop_email_by_link", side_effect=store),
        ):
            stop_confirm = client.get(f"/stop-email/{STOP_TOKEN}")
            assert stop_confirm.status_code == 200
            pages["email opt-out confirmation (/stop-email/{token})"] = stop_confirm.text

            stop_done = client.post(f"/stop-email/{STOP_TOKEN}")
            assert stop_done.status_code == 200
            pages["email opt-out recorded (/stop-email/{token})"] = stop_done.text

        # 4. /ask and /ask/{token} door (form, filed link, emergency filed form, status waiting, report sent).
        with (
            patch.object(ask_door, "_conn", return_value=conn),
            patch.object(ask_door, "assert_session_tenant"),
            patch.object(record_requests, "fictional", return_value=True),
            patch.object(record_requests, "file_request", return_value=(ASK_TOKEN, FIXTURE_ID)),
            patch.object(
                record_requests,
                "her_state",
                side_effect=lambda _c, *, token, **_: (short_ref, "waiting") if token == ASK_TOKEN else None,
            ),
            patch.object(
                api,
                "submit_report",
                return_value={"disposition": "admitted", "card_id": FIXTURE_ID, "report_id": FIXTURE_ID},
            ),
            patch.object(receipt_door, "token", return_value=RECEIPT),
        ):
            ask_form = client.get("/ask")
            assert ask_form.status_code == 200
            pages["ask form (/ask)"] = ask_form.text

            with patch.object(ask_door, "tripwire_hit", return_value=False):
                ask_filed = client.post("/ask", data={"words": REPLY})
                assert ask_filed.status_code == 200
                pages["ask filed (/ask)"] = ask_filed.text

            with patch.object(ask_door, "tripwire_hit", return_value=True):
                ask_emerg = client.post("/ask", data={"words": REPLY})
                assert ask_emerg.status_code == 200
                pages["ask emergency filed (/ask)"] = ask_emerg.text

            ask_waiting = client.get(f"/ask/{ASK_TOKEN}")
            assert ask_waiting.status_code == 200
            pages["ask status waiting (/ask/{token})"] = ask_waiting.text

            cursor.fetchone.return_value = ("none",)
            with patch.object(ask_door, "tripwire_hit", return_value=False):
                ask_report_sent = client.post("/ask/report", data={"words": REPLY})
                assert ask_report_sent.status_code == 200
                pages["ask report sent (/ask/report)"] = ask_report_sent.text

    return pages


class KeyboardReach590BrowserTest(unittest.TestCase):
    # ── Group A: Fail-closed & Offline Negative-Control Proofs (NEVER skip) ──

    def test_driver_refuses_invalid_command_deadline(self):
        for mode, payload in (("--spa", None), ("--server", "{}")):
            for bad_value in ("0", "not-a-number"):
                with self.subTest(mode=mode, deadline=bad_value):
                    env = {**os.environ, COMMAND_DEADLINE_VARIABLE: bad_value}
                    env.pop("CI", None)
                    env.pop("LIBRATION_REQUIRE_BROWSER", None)
                    run = _run_driver([mode], env=env, payload=payload, timeout=30)
                    self.assertNotEqual(run.returncode, 0, f"expected refusal, got stdout={run.stdout!r}")
                    self.assertIn("must be a whole number", run.stderr)
                    self.assertNotIn("unavailable", run.stdout)

    def test_driver_refuses_broken_chrome_bin_without_skipping(self):
        false_bin = shutil.which("false") or "/usr/bin/false"
        for mode, payload in (("--spa", None), ("--server", "{}")):
            with self.subTest(mode=mode):
                env = {
                    **os.environ,
                    **COLD_RUNNER_BROWSER_DEADLINES,
                    "CHROME_BIN": false_bin,
                }
                env.pop("CI", None)
                env.pop("LIBRATION_REQUIRE_BROWSER", None)
                env.pop("LIBRATION_BROWSER_SHELL", None)
                run = _run_driver([mode], env=env, payload=payload, timeout=30)
                self.assertNotEqual(run.returncode, 0, f"broken CHROME_BIN must fail closed, got stdout={run.stdout!r}")
                self.assertNotIn("unavailable", run.stdout)

    def test_driver_fails_closed_when_required_and_chromium_absent(self):
        with TemporaryDirectory(prefix="libration-empty-path-") as empty_dir:
            for flag in ("CI", "LIBRATION_REQUIRE_BROWSER"):
                for mode, payload in (("--spa", None), ("--server", "{}")):
                    with self.subTest(flag=flag, mode=mode):
                        env = {
                            "PATH": empty_dir,
                            **COLD_RUNNER_BROWSER_DEADLINES,
                            flag: "1" if flag == "LIBRATION_REQUIRE_BROWSER" else "true",
                        }
                        run = _run_driver([mode], env=env, payload=payload, timeout=30)
                        self.assertNotEqual(run.returncode, 0, f"{flag} must fail closed when Chromium absent")
                        self.assertIn("Chromium unavailable", run.stderr)
                        self.assertNotIn("unavailable", run.stdout)

    def test_driver_catches_keyboard_trap_focus_loss_and_missing_961_negative_controls(self):
        with TemporaryDirectory(prefix="libration-kb590-neg-") as folder:
            root = pathlib.Path(folder)
            fake_browser = root / "jsdom-cdp-browser"
            jsdom_path = str(WEB / "node_modules" / "jsdom")
            fake_browser.write_text(
                JSDOM_FAKE_CDP_BROWSER_TEMPLATE.replace("__JSDOM_MODULE__", json.dumps(jsdom_path)),
                encoding="utf-8",
            )
            fake_browser.chmod(0o700)
            node_dir = str(pathlib.Path(shutil.which("node") or "/usr/bin/node").parent)
            env = {
                **os.environ,
                "PATH": f"{node_dir}:/usr/bin:/bin",
                "NODE_PATH": str(WEB / "node_modules"),
                "LIBRATION_BROWSER_SHELL": str(fake_browser),
                "LIBRATION_REQUIRE_BROWSER": "1",
                **COLD_RUNNER_BROWSER_DEADLINES,
            }

            # 1. Built-in negative-control probe suite catches all defects RED & passes positive scroller control.
            probe = _run_driver(["--probe-negative-controls"], env=env, timeout=60)
            self.assertEqual(
                probe.returncode,
                0,
                f"--probe-negative-controls failed: stderr={probe.stderr!r} stdout={probe.stdout!r}",
            )
            probe_data = json.loads(probe.stdout)
            self.assertEqual(
                probe_data["negativeControls"],
                {
                    "keyboardTrapCaught": True,
                    "singleControlTrapCaught": True,
                    "lastElementForwardTrapCaught": True,
                    "firstElementReverseTrapCaught": True,
                    "readonlyTrapCaught": True,
                    "twoControlWrapLoopCaught": True,
                    "transparentOutlineCaught": True,
                    "scrollerBrokenTailCaught": True,
                    "twoValidScrollersPassed": True,
                    "focusLossCaught": True,
                    "missing961Caught": True,
                    "codes": {
                        "keyboardTrap": "keyboard-trap",
                        "singleControlTrap": "keyboard-trap",
                        "lastElementForwardTrap": "keyboard-trap",
                        "firstElementReverseTrap": "keyboard-trap",
                        "readonlyTrap": "keyboard-trap",
                        "twoControlWrapLoop": "keyboard-trap",
                        "transparentOutline": "missing-focus-indicator",
                        "scrollerBrokenTail": "missing-focus-indicator",
                        "focusLoss": "focus-dropped-to-body",
                        "missing961": "missing-961-confirmstep",
                    },
                },
            )

            # 2. Feeding synthetic keyboard-trap pages (middle, 1-control, last-forward, first-reverse)
            # to --server MUST exit non-zero RED with code == "keyboard-trap".
            synthetic_traps = {
                "synthetic middle trap": (
                    '<!doctype html><html lang="en"><head><meta charset="utf-8">'
                    "<title>Synthetic keyboard trap</title></head><body><main>"
                    '<button id="first" type="button">First</button>'
                    '<button id="trap" type="button">Trap</button>'
                    '<button id="last" type="button">Last</button>'
                    "<script>document.getElementById('trap').addEventListener('keydown', function(e){"
                    "if(e.key==='Tab'){e.preventDefault();e.currentTarget.focus();}});</script>"
                    "</main></body></html>"
                ),
                "synthetic single-control trap": (
                    '<!doctype html><html lang="en"><head><meta charset="utf-8">'
                    "<title>Synthetic single-control trap</title></head><body><main>"
                    '<button id="only-trap" type="button">Only trapped control</button>'
                    "<script>document.getElementById('only-trap').addEventListener('keydown', function(e){"
                    "if(e.key==='Tab'){e.preventDefault();e.currentTarget.focus();}});</script>"
                    "</main></body></html>"
                ),
                "synthetic last-element forward trap": (
                    '<!doctype html><html lang="en"><head><meta charset="utf-8">'
                    "<title>Synthetic last-element forward trap</title></head><body><main>"
                    '<button id="first-ok" type="button">First</button>'
                    '<button id="last-trap" type="button">Last trapped forward</button>'
                    "<script>document.getElementById('last-trap').addEventListener('keydown', function(e){"
                    "if(e.key==='Tab'&&!e.shiftKey){e.preventDefault();e.currentTarget.focus();}});</script>"
                    "</main></body></html>"
                ),
                "synthetic first-element reverse trap": (
                    '<!doctype html><html lang="en"><head><meta charset="utf-8">'
                    "<title>Synthetic first-element reverse trap</title></head><body><main>"
                    '<button id="first-trap" type="button">First trapped reverse</button>'
                    '<button id="second-ok" type="button">Second</button>'
                    "<script>document.getElementById('first-trap').addEventListener('keydown', function(e){"
                    "if(e.key==='Tab'&&e.shiftKey){e.preventDefault();e.currentTarget.focus();}});</script>"
                    "</main></body></html>"
                ),
                "synthetic read-only trap": (
                    '<!doctype html><html lang="en"><head><meta charset="utf-8">'
                    "<title>Synthetic read-only trap</title></head><body><main>"
                    '<div id="ro-trap" tabindex="-1">Read-only trapped container</div>'
                    "<script>document.addEventListener('keydown', function(e){"
                    "if(e.key==='Tab'){e.preventDefault();document.getElementById('ro-trap').focus();}});</script>"
                    "</main></body></html>"
                ),
                "synthetic 2-control wrap loop": (
                    '<!doctype html><html lang="en"><head><meta charset="utf-8">'
                    "<title>Synthetic 2-control wrap loop</title></head><body><main>"
                    '<button id="m0" type="button">Modal first</button>'
                    '<button id="m1" type="button">Modal second</button>'
                    "<script>var m0=document.getElementById('m0'),m1=document.getElementById('m1');"
                    "m1.addEventListener('keydown', function(e){if(e.key==='Tab'&&!e.shiftKey){e.preventDefault();m0.focus();}});"
                    "m0.addEventListener('keydown', function(e){if(e.key==='Tab'&&e.shiftKey){e.preventDefault();m1.focus();}});</script>"
                    "</main></body></html>"
                ),
            }
            for trap_name, trap_html in synthetic_traps.items():
                with self.subTest(trap=trap_name):
                    trap_run = _run_driver(
                        ["--server"],
                        env=env,
                        payload=json.dumps({trap_name: trap_html}),
                        timeout=60,
                    )
                    self.assertNotEqual(trap_run.returncode, 0, f"{trap_name} MUST fail RED")
                    trap_report = json.loads(trap_run.stdout)
                    self.assertTrue(trap_report["failures"], f"{trap_name}: expected keyboard-trap failure entries")
                    self.assertTrue(
                        all(item["code"] == "keyboard-trap" for item in trap_report["failures"]),
                        trap_report["failures"],
                    )

            # 2b. Feeding buttons with suppressed or zero-alpha outlines (P2-1 + P1-2)
            # MUST fail RED with code == "missing-focus-indicator".
            invisible_ring_cases = {
                "synthetic suppressed focus ring": (
                    '<!doctype html><html lang="en"><head><meta charset="utf-8">'
                    "<title>Synthetic suppressed focus ring</title></head><body><main>"
                    '<button id="no-ring" type="button" style="outline: none; box-shadow: 0 2px 6px rgba(0,0,0,0.4)">No ring</button>'
                    "</main></body></html>"
                ),
                "synthetic transparent focus ring": (
                    '<!doctype html><html lang="en"><head><meta charset="utf-8">'
                    "<title>Synthetic transparent focus ring</title></head><body><main>"
                    '<button id="b" type="button" style="outline: 2px solid transparent">Invisible ring</button>'
                    "</main></body></html>"
                ),
                "synthetic rgba-zero focus ring": (
                    '<!doctype html><html lang="en"><head><meta charset="utf-8">'
                    "<title>Synthetic rgba-zero focus ring</title></head><body><main>"
                    '<button id="b" type="button" style="outline: 2px solid rgba(0, 0, 0, 0)">Invisible rgba ring</button>'
                    "</main></body></html>"
                ),
            }
            for ring_name, ring_html in invisible_ring_cases.items():
                with self.subTest(ring=ring_name):
                    ring_run = _run_driver(
                        ["--server"],
                        env=env,
                        payload=json.dumps({ring_name: ring_html}),
                        timeout=60,
                    )
                    self.assertNotEqual(ring_run.returncode, 0, f"{ring_name} MUST fail RED")
                    ring_report = json.loads(ring_run.stdout)
                    self.assertTrue(ring_report["failures"], f"{ring_name}: expected missing-focus-indicator failure entries")
                    self.assertTrue(
                        all(item["code"] == "missing-focus-indicator" for item in ring_report["failures"]),
                        ring_report["failures"],
                    )

            # 2c. P1-1 KeyboardFocusableScrollers / tabindex="-1" witnesses:
            # Witness 1: scroller between b0 and broken b1 MUST NOT hide b1 (MUST fail RED!).
            scroller_broken_tail_html = (
                '<!doctype html><html lang="en"><head><meta charset="utf-8">'
                "<title>Scroller before broken tail button</title></head><body><main>"
                '<button id="b0" type="button">First</button>'
                '<div id="scroller" style="height: 40px; overflow: auto"><div style="height: 200px">Scrollable prose</div></div>'
                '<button id="b1" type="button" style="outline: none">Broken tail</button>'
                "</main></body></html>"
            )
            broken_tail_run = _run_driver(
                ["--server"],
                env=env,
                payload=json.dumps({"scroller hiding broken tail": scroller_broken_tail_html}),
                timeout=60,
            )
            self.assertNotEqual(
                broken_tail_run.returncode,
                0,
                "scroller before broken button#b1 MUST fail RED instead of skipping #b1",
            )
            broken_tail_report = json.loads(broken_tail_run.stdout)
            self.assertTrue(broken_tail_report["failures"], broken_tail_report)
            self.assertTrue(
                all(item["code"] == "missing-focus-indicator" for item in broken_tail_report["failures"]),
                broken_tail_report["failures"],
            )

            # Witness 2: valid accessible page with 2 scrollable containers + 3 buttons MUST PASS cleanly.
            two_scrollers_valid_html = (
                '<!doctype html><html lang="en"><head><meta charset="utf-8">'
                "<title>Two valid scrollers and three buttons</title></head><body><main>"
                '<button id="b0" type="button">First</button>'
                '<div id="sc1" style="height: 40px; overflow: auto"><div style="height: 200px">Scrollable one</div></div>'
                '<button id="b1" type="button">Middle</button>'
                '<div id="sc2" style="height: 40px; overflow: auto"><div style="height: 200px">Scrollable two</div></div>'
                '<button id="b2" type="button">Last</button>'
                "</main></body></html>"
            )
            two_scrollers_run = _run_driver(
                ["--server"],
                env=env,
                payload=json.dumps({"two valid scrollers": two_scrollers_valid_html}),
                timeout=60,
            )
            self.assertEqual(
                two_scrollers_run.returncode,
                0,
                f"valid 2-scroller + 3-button page MUST pass: {two_scrollers_run.stderr or two_scrollers_run.stdout}",
            )
            two_scrollers_report = json.loads(two_scrollers_run.stdout)
            self.assertEqual(two_scrollers_report["failures"], [])
            for row in two_scrollers_report["rows"]:
                self.assertEqual(row["tabbableCount"], 3)
                self.assertEqual(row["forwardReached"], ["button#b0", "button#b1", "button#b2"])
                self.assertEqual(row["reverseReached"], ["button#b2", "button#b1", "button#b0"])

            # 3. Feeding the real FastAPI-generated member door HTML through --server passes cleanly.
            member_doors = _collect_server_rendered_member_doors()
            doors_run = _run_driver(
                ["--server"],
                env=env,
                payload=json.dumps(member_doors),
                timeout=60,
            )
            self.assertEqual(
                doors_run.returncode,
                0,
                f"real member doors failed under offline CDP check: {doors_run.stderr or doors_run.stdout}",
            )
            doors_report = json.loads(doors_run.stdout)
            self.assertEqual(doors_report["failures"], [])
            self.assertEqual(doors_report["pages"], list(member_doors.keys()))
            by_surface = {(row["surface"], row["width"]): row for row in doors_report["rows"]}
            self.assertEqual(len(by_surface), len(member_doors) * 2)
            # Verify interactive doors actually traversed their real controls forward and backward.
            self.assertEqual(by_surface[("receipt status (/r/{receipt})", 1280)]["tabbableCount"], 2)
            self.assertEqual(by_surface[("notice reply form (/n/{token})", 1280)]["tabbableCount"], 3)
            self.assertEqual(by_surface[("email opt-out confirmation (/stop-email/{token})", 1280)]["tabbableCount"], 1)
            self.assertEqual(by_surface[("ask form (/ask)", 1280)]["tabbableCount"], 2)
            self.assertEqual(by_surface[("ask emergency filed (/ask)", 1280)]["tabbableCount"], 2)

    # ── Group B: Real-Chromium #590 SPA & Server-Door Verification ───────────

    def test_spa_keyboard_reach_and_961_journeys_in_chromium(self):
        run = _run_driver(
            ["--spa"],
            env={**os.environ, **COLD_RUNNER_BROWSER_DEADLINES},
            timeout=AUDIT_DEADLINE_SECONDS,
        )
        self.assertEqual(
            run.returncode,
            0,
            f"keyboard_reach_590.chromium.mjs --spa exited {run.returncode}: {run.stderr.strip() or run.stdout.strip()}",
        )
        result = json.loads(run.stdout)
        if "unavailable" in result:
            if os.environ.get("CI") or os.environ.get("LIBRATION_REQUIRE_BROWSER") == "1":
                self.fail(f"Chromium unavailable in required mode: {result['unavailable']}")
            self.skipTest(result["unavailable"])

        # Journey 1: Member Report -> Receipt -> Contest -> Urgent Deflection -> 1-Tab 911.
        j1 = result["journey1"]
        self.assertGreaterEqual(j1["tabsToContent"], 1)
        self.assertGreaterEqual(j1["tabsToSubmit"], 1)
        self.assertNotEqual(j1["postReportFocus"], "document.body")
        self.assertGreaterEqual(j1["tabsToContest"], 1)
        self.assertGreaterEqual(j1["tabsToContestSubmit"], 1)
        self.assertIn("h1", j1["deflectionHeadingFocus"])
        self.assertTrue(j1["oneTabToTel911"], f"expected 1 Tab from deflection h1 to tel:911: {j1}")
        self.assertEqual(j1["reportSubmissions"], 2)
        self.assertGreaterEqual(j1["deflectionSeals"], 1)
        self.assertEqual(j1["readErrors"], [])

        # Journey 2: Console Sign-In -> #961 Keyboard-Only Routes on Appeals, RecordRequests, SeriousEvent.
        j2 = result["journey2"]
        self.assertTrue(j2["signedIn"])
        self.assertEqual(j2["readErrors"], [])
        for key in ("appeals", "recordRequests", "seriousEvent"):
            panel = j2[key]
            with self.subTest(panel=key):
                self.assertEqual(panel["postCount"], 1, panel)
                self.assertNotEqual(panel["escapeReturnedTo"], "document.body", panel)
                self.assertNotEqual(panel["cancelReturnedTo"], "document.body", panel)
                self.assertNotEqual(panel["postCommitFocus"], "document.body", panel)
        self.assertTrue(j2["appeals"]["answered"])
        self.assertTrue(j2["recordRequests"]["answered"])
        self.assertTrue(j2["seriousEvent"]["active"])

        # Real-Chromium Negative Controls + Scroller Positive Control.
        neg = result["negativeControls"]
        self.assertTrue(neg["keyboardTrapCaught"])
        self.assertTrue(neg["singleControlTrapCaught"])
        self.assertTrue(neg["lastElementForwardTrapCaught"])
        self.assertTrue(neg["firstElementReverseTrapCaught"])
        self.assertTrue(neg["readonlyTrapCaught"])
        self.assertTrue(neg["twoControlWrapLoopCaught"])
        self.assertTrue(neg["transparentOutlineCaught"])
        self.assertTrue(neg["scrollerBrokenTailCaught"])
        self.assertTrue(neg["twoValidScrollersPassed"])
        self.assertTrue(neg["focusLossCaught"])
        self.assertTrue(neg["missing961Caught"])

    def test_server_rendered_member_doors_keyboard_reach_in_chromium(self):
        member_doors = _collect_server_rendered_member_doors()
        run = _run_driver(
            ["--server"],
            env={**os.environ, **COLD_RUNNER_BROWSER_DEADLINES},
            payload=json.dumps(member_doors),
            timeout=AUDIT_DEADLINE_SECONDS,
        )
        self.assertEqual(
            run.returncode,
            0,
            f"keyboard_reach_590.chromium.mjs --server exited {run.returncode}: {run.stderr.strip() or run.stdout.strip()}",
        )
        result = json.loads(run.stdout)
        if "unavailable" in result:
            if os.environ.get("CI") or os.environ.get("LIBRATION_REQUIRE_BROWSER") == "1":
                self.fail(f"Chromium unavailable in required mode: {result['unavailable']}")
            self.skipTest(result["unavailable"])
        self.assertEqual(result["failures"], [], result["failures"])
        self.assertEqual(result["pages"], list(member_doors.keys()))
        expected_hashes = {
            (name, width): hashlib.sha256(html_body.encode("utf-8")).hexdigest()
            for name, html_body in member_doors.items()
            for width in (1280, 320)
        }
        observed_hashes = {
            (row["surface"], row["width"]): row["sha256"]
            for row in result["rows"]
        }
        self.assertEqual(observed_hashes, expected_hashes)
        interactive_minimums = {
            "receipt status (/r/{receipt})": 2,
            "receipt contest empty (/r/{receipt})": 2,
            "notice reply form (/n/{token})": 3,
            "email opt-out confirmation (/stop-email/{token})": 1,
            "ask form (/ask)": 2,
            "ask filed (/ask)": 1,
            "ask emergency filed (/ask)": 2,
            "ask report sent (/ask/report)": 1,
        }
        for row in result["rows"]:
            surface = row["surface"]
            with self.subTest(surface=surface, width=row["width"]):
                if surface in interactive_minimums:
                    self.assertGreaterEqual(row["tabbableCount"], interactive_minimums[surface])
                    self.assertEqual(len(row["forwardReached"]), row["tabbableCount"])
                    self.assertEqual(len(row["reverseReached"]), row["tabbableCount"])
                else:
                    self.assertEqual(row["tabbableCount"], 0)
                    self.assertTrue(row.get("readonlyUnblocked"))


if __name__ == "__main__":
    unittest.main()
