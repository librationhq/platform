"""Independent FD1c behavioral witnesses; all cases remain UNRUN.

A separately qualified caller injects fresh fixtures into the selected class.
This module supplies HTTP, SQL observations and assertions, not servers, a
controller, product imports, acquisition or permission to execute.
"""
from __future__ import annotations

import base64
import hashlib
import difflib
import hmac
import http.client
import json
import threading
import time
import unittest
import urllib.parse
from datetime import datetime, timezone
from html.parser import HTMLParser
from http.cookies import SimpleCookie

from .contracts import (
    ApparatusFailure, BASIS, BINDING, BODY_LIMIT, CHALLENGE_LIMIT,
    CONTACT_LIMIT, CONTENT_LIMIT, COOKIE_NAME, DATE_LIMIT, FICTIONAL_POLICY,
    JOIN, POLL, PROTOCOL, RESPONSE_LIMIT, WAIT, VECTOR_A, VECTOR_G, VECTOR_I,
    VECTOR_KID, VECTOR_N, VECTOR_SECRET, VECTOR_T, Phase,
)

TABLES = (
    "spine.cards", "spine.reports", "spine.event_staging",
    "spine.intake_overflow", "spine.staging_quarantine",
    "spine.member_web_attempts",
)
CSP = {
    "default-src": "'none'", "base-uri": "'none'", "object-src": "'none'",
    "frame-ancestors": "'none'", "form-action": "'self'",
    "script-src": "'self'", "script-src-attr": "'none'", "style-src": "'self'",
    "style-src-attr": "'none'", "img-src": "'self'", "connect-src": "'self'",
}
STORY = "Fictional access-outage report at example.edu."
CONTACT = "member@example.edu"
ADVERSE = "<script>alert('fictional')</script>&\"' 🧭"

def E(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")

def b64(value):
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")

def unb64(value):
    try:
        raw = base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))
    except Exception as exc:
        raise AssertionError("noncanonical capability encoding") from exc
    if b64(raw) != value:
        raise AssertionError("noncanonical capability encoding")
    return raw

def V(t, a, kid, generation, nonce, issued):
    return ["fd1c-credential-v2", t, a, "2", "1", kid, generation, nonce, issued]

def C(t, a, kid, generation, nonce, issued, story, contact=None,
      time_kind=None, time_value=None):
    return ["fd1c-request-v2", t, a, "2", "1", kid, generation, nonce, issued,
            "member_web", "unverified", story, contact, time_kind, time_value]

def csrf_payload(t, a, kid, generation, nonce, issued, verifier):
    return ["fd1c-csrf-v2", t, a, "2", "1", kid, generation, nonce, issued,
            b64(verifier)]

def secret_digest(secret, value):
    return hmac.new(secret, E(value), hashlib.sha256).digest()

class Document(HTMLParser):
    """Parse actual markup, preserving form values separately from diagnostics."""
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.forms, self.controls, self.links, self.assets = [], {}, [], []
        self.messages, self.text, self.raw = [], [], text
        self._capture, self._value, self._message = None, [], None
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form":
            self.forms.append(a)
        if tag in ("input", "textarea"):
            name = a.get("name")
            if name:
                self.controls[name] = a.get("value", "")
                if tag == "textarea":
                    self._capture, self._value = name, []
        if tag == "a" and "href" in a:
            self.links.append(a["href"])
        if tag in ("script", "link", "img"):
            value = a.get("src") or a.get("href")
            if value:
                self.assets.append(value)
        if a.get("role") == "alert" or "data-field-error" in a:
            self._message = (tag, a.get("data-field-error", ""), [])

    def handle_data(self, data):
        self.text.append(data)
        if self._capture is not None:
            self._value.append(data)
        if self._message is not None:
            self._message[2].append(data)

    def handle_endtag(self, tag):
        if tag == "textarea" and self._capture is not None:
            self.controls[self._capture] = "".join(self._value)
            self._capture = None
        if self._message is not None and self._message[0] == tag:
            self.messages.append((self._message[1], "".join(self._message[2])))
            self._message = None

class Response:
    def __init__(self, status, headers, body):
        self.status, self.headers, self.body = status, headers, body
        self.text = body.decode("utf-8", errors="strict")
    def header(self, name):
        matches = [v for k, v in self.headers if k.lower() == name.lower()]
        return ", ".join(matches)
    def document(self):
        return Document(self.text)
    def json(self):
        return json.loads(self.text)

class NativeCase(unittest.TestCase):
    """No automatic discovery execution: qualified caller supplies fixtures."""
    fixtures = {}
    evidence = {}

    def need(self, condition, message):
        if not condition:
            raise AssertionError(message)

    def observed(self, phase, **values):
        self.evidence.setdefault(self.id(), []).append(
            Phase(phase, self.id(), datetime.now(timezone.utc), values))

    def pin_bytes(self, pin):
        try:
            raw = pin.path.read_bytes()
        except OSError as exc:
            raise ApparatusFailure("qualified retained capture inaccessible") from exc
        if (len(raw), hashlib.sha256(raw).hexdigest()) != (pin.size, pin.digest):
            raise ApparatusFailure("actual retained capture pin differs")
        return raw

    def bind_record(self, pin, expected):
        try:
            payload = json.loads(self.pin_bytes(pin))
        except (ValueError, UnicodeError) as exc:
            raise ApparatusFailure("retained native record is not its declared codec") from exc
        if payload.get("schema") != "fd1c-native-record-v1" or payload.get("record") != expected:
            raise ApparatusFailure("asserted record is not bound to actual retained bytes")
        native = payload.get("native_records")
        if not isinstance(native, list) or not native:
            raise ApparatusFailure("original native records absent")
        for record in native:
            spec = record.get("capture")
            if not isinstance(spec, dict) or set(spec) != {"path", "size", "digest"}:
                raise ApparatusFailure("original native record custody absent")
            from .contracts import FilePin
            from pathlib import Path
            self.pin_bytes(FilePin(Path(spec["path"]), spec["size"], spec["digest"]))
            if not record.get("tool") or not record.get("call") or "result" not in record:
                raise ApparatusFailure("original actual tool call/result absent")
        return native

    def control_receipt(self, r, operation):
        expected = {"operation": r.operation, "actor_pid": r.actor_pid,
                    "native_steps": list(r.native_steps),
                    "source_pins": [{"path": str(x.path), "size": x.size, "digest": x.digest}
                                    for x in r.source_pins],
                    "original_errors": list(r.original_errors),
                    "completed_utc": r.completed_utc.isoformat()}
        native = self.bind_record(r.actual_pin, expected)
        if r.operation != operation or r.completed_utc.tzinfo is None:
            raise ApparatusFailure("actual fixture operation identity differs")
        for pin in r.source_pins:
            self.pin_bytes(pin)
        for step in r.native_steps:
            index = step.get("native_record_index")
            if type(index) is not int or not 0 <= index < len(native):
                raise ApparatusFailure("fixture step lacks original native record join")
        self.observed("bound-control-receipt", receipt=r)
        return r

    def actual_deadline(self, f, a):
        # This SELECT is the exact future-qualified policy/clock join. Its source,
        # relations, parameters and read role are fixed by the constructor door.
        if not f.clock_query.lstrip().upper().startswith("SELECT "):
            raise ApparatusFailure("qualified native policy clock query absent")
        rows = f.observer.execute(f.clock_query, (f.tenant_id, a["id"])).fetchall()
        if len(rows) != 1 or len(rows[0]) != 3:
            raise ApparatusFailure("native policy deadline/clock association absent")
        deadline, now, policy_ref = rows[0]
        if not isinstance(deadline, datetime) or not isinstance(now, datetime) or (
                deadline.tzinfo is None or now.tzinfo is None):
            raise ApparatusFailure("actual native clock types differ")
        self.need(policy_ref == f.expected_profile["policy_ref"], "actual policy clock association differs")
        self.observed("native-policy-clock", rows=rows)
        return deadline, now

    def actual_generation(self, f):
        raw = f.generation_file.read_bytes()
        value = json.loads(raw)
        from uuid import UUID
        generation = value.get("generation_id")
        if not generation or str(UUID(generation)) != generation:
            raise ApparatusFailure("qualified external generation custody malformed")
        self.observed("external-generation", digest=hashlib.sha256(raw).hexdigest(),
                      generation=generation)
        return generation

    def schedules(self, mode, names=("main",)):
        value = self.fixtures.get(self._testMethodName)
        if value is None:
            raise ApparatusFailure("qualified selected-method fixture absent")
        fixtures = value if isinstance(value, tuple) else (value,)
        if tuple(f.schedule for f in fixtures) != tuple(names):
            raise ApparatusFailure("fresh schedule inventory differs")
        handles = []
        for f in fixtures:
            q = f.qualification
            if f.mode != mode or q.mode != mode or q.source_basis != BASIS:
                raise ApparatusFailure("fixture mode or frozen source basis differs")
            if not q.source_pins or not q.admission_pins or not q.actor:
                raise ApparatusFailure("source and distinct authority evidence absent")
            pins = (*q.source_pins, *q.admission_pins, q.construction_pin)
            if f.expected_words_pin is not None:
                pins += (f.expected_words_pin,)
            for pin in pins:
                raw = pin.path.read_bytes()
                if (len(raw), hashlib.sha256(raw).hexdigest()) != (pin.size, pin.digest):
                    raise ApparatusFailure("actual fixture custody pin differs")
            if q.completed_utc.tzinfo is None or q.completed_utc > datetime.now(timezone.utc):
                raise ApparatusFailure("construction chronology differs")
            parsed = urllib.parse.urlsplit(f.origin)
            if parsed.scheme not in ("http", "https") or parsed.query or parsed.fragment:
                raise ApparatusFailure("qualified literal origin malformed")
            if mode == "future" and (parsed.scheme != "https" or f.ssl_context is None):
                raise ApparatusFailure("secure-cookie future origin not qualified")
            if (mode == "future" or self._testMethodName == "test_incumbent_substantive_native_help"):
                if not f.expected_help or not f.expected_words_pin:
                    raise ApparatusFailure("governed substantive help evidence absent")
            if mode == "future":
                if f.expected_profile != FICTIONAL_POLICY:
                    raise ApparatusFailure("registered fictional profile differs")
                if any(x is None for x in (f.owner, f.observer, f.drainer, f.damper,
                                           f.lifecycle, f.browser, f.faults,
                                           f.controls, f.request_pid)):
                    raise ApparatusFailure("actual future fixture adapter absent")
                try:
                    columns = f.observer.execute(
                        "SELECT column_name FROM information_schema.columns WHERE "
                        "table_schema='spine' AND table_name='member_web_attempts'").fetchall()
                    if not {"attempt_id", "state", "credential_verifier", "request_commitment",
                            "current_report_id", "origin_overflow_id"} <= {r[0] for r in columns}:
                        raise ApparatusFailure("qualified future schema absent")
                except f.driver.Error as exc:
                    raise ApparatusFailure("qualified future schema inaccessible") from exc
                for h in (f.owner, f.observer, f.drainer):
                    if h in handles:
                        raise ApparatusFailure("schedule connection handle reused")
                    handles.append(h)
            self.observed("construction", schedule=f.schedule, custody=q.construction_pin,
                          source=q.source_pins, admissions=q.admission_pins)
        if len({f.tenant_id for f in fixtures}) != len(fixtures):
            raise ApparatusFailure("fresh schedule tenant reused")
        return fixtures

    def http(self, f, method, path, fields=None, *, cookie=None,
             extra=None, raw=None, media="application/x-www-form-urlencoded",
             read=True):
        base = urllib.parse.urlsplit(f.origin)
        if not path.startswith("/") or path.startswith("//") or "\r" in path or "\n" in path:
            raise ApparatusFailure("nonlocal request target")
        cls = http.client.HTTPSConnection if base.scheme == "https" else http.client.HTTPConnection
        options = {"timeout": JOIN}
        if base.scheme == "https":
            options["context"] = f.ssl_context
        conn = cls(base.hostname, base.port, **options)
        headers = {"Accept": "text/html"}
        if method == "POST":
            headers.update({"Origin": f.origin, "Content-Type": media})
        if cookie is not None:
            headers["Cookie"] = cookie
        if extra:
            headers.update(extra)
        if fields is not None:
            raw = (E(fields) if media == "application/json"
                   else urllib.parse.urlencode(fields).encode("utf-8"))
        try:
            conn.request(method, path, body=raw, headers=headers)
            if not read:
                return conn
            actual = conn.getresponse()
            body = actual.read(RESPONSE_LIMIT + 1)
            self.need(len(body) <= RESPONSE_LIMIT, "native response exceeds fixed bound")
            response = Response(actual.status, tuple(actual.getheaders()), body)
            self.observed("http", method=method, path=path, status=response.status,
                          headers=response.headers, body=body)
            return response
        finally:
            if read:
                conn.close()

    def privacy_headers(self, r):
        self.need("no-store" in r.header("Cache-Control"), "document cache protection absent")
        self.need(r.header("Referrer-Policy") == "no-referrer", "referrer protection differs")
        self.need(r.header("X-Content-Type-Options") == "nosniff", "nosniff protection absent")
        actual = {}
        for directive in r.header("Content-Security-Policy").split(";"):
            bits = directive.strip().split(None, 1)
            if bits:
                actual[bits[0]] = bits[1] if len(bits) == 2 else ""
        self.need(actual == CSP, "native CSP contract differs")

    def help(self, f, r):
        if r.status != 200:
            raise ApparatusFailure("mounted help document unavailable")
        self.need("text/html" in r.header("Content-Type"), "mounted help is not HTML")
        text = " ".join(r.document().text)
        for phrase in f.expected_help:
            self.need(phrase in text, "governed substantive help missing")

    def issue(self, f):
        self._worker_fixture = f
        baseline = self.facts(f)
        r = self.http(f, "GET", "/report")
        self.need(r.status == 303, "issuer does not canonicalize fresh attempt")
        path = r.header("Location")
        prefix, suffix = "/report/attempts/", "/form"
        self.need(path.startswith(prefix) and path.endswith(suffix), "canonical form locator differs")
        a = path[len(prefix):-len(suffix)]
        import uuid
        self.need(str(uuid.UUID(a)) == a, "attempt locator is not canonical UUID")
        cookies = SimpleCookie()
        for k, value in r.headers:
            if k.lower() == "set-cookie":
                cookies.load(value)
        self.need(COOKIE_NAME in cookies, "attempt capability cookie absent")
        morsel = cookies[COOKIE_NAME]
        self.need(bool(morsel["secure"]) and bool(morsel["httponly"])
                  and morsel["samesite"].lower() == "lax", "capability cookie protection differs")
        self.need(morsel["path"] == prefix + a + "/" and not morsel["domain"]
                  and not morsel["max-age"], "attempt cookie scope differs")
        secret = unb64(morsel.value)
        self.need(len(secret) == 32, "attempt secret length differs")
        cookie = COOKIE_NAME + "=" + morsel.value
        form = self.http(f, "GET", path, cookie=cookie)
        self.need(form.status == 200, "issued canonical form unavailable")
        self.privacy_headers(form)
        d = form.document()
        action = prefix + a + "/submissions"
        self.need(any(x.get("method", "").lower() == "post" and x.get("action") == action
                      for x in d.forms), "native form action or method missing")
        self.need({"csrf_token", "content_text", "reporter_ref", "occurred_at"} <= set(d.controls),
                  "native submission controls incomplete")
        self.need(len(d.controls["csrf_token"]) <= CHALLENGE_LIMIT, "challenge bound differs")
        if f.mode == "future":
            if not callable(getattr(f, "select_attempt", None)):
                raise ApparatusFailure("concrete selected-attempt observation interface absent")
            f.select_attempt(a)
        return {"baseline": baseline, "id": a, "cookie": cookie, "secret": secret,
                "token": d.controls["csrf_token"], "form": path, "action": action,
                "receipt": prefix + a + "/receipt"}

    def submit(self, f, a, story=STORY, *, contact=CONTACT, occurred="",
               extra=None, media="application/x-www-form-urlencoded", read=True):
        fields = {"csrf_token": a["token"], "content_text": story,
                  "reporter_ref": contact, "occurred_at": occurred}
        return self.http(f, "POST", a["action"], fields, cookie=a["cookie"],
                         extra=extra, media=media, read=read)

    def facts(self, f, *, ledger=True):
        result = {}
        for table in TABLES if ledger else TABLES[:-1]:
            rows = f.observer.execute(
                "SELECT to_jsonb(t) FROM " + table + " t WHERE tenant_id=%s ORDER BY to_jsonb(t)::text",
                (f.tenant_id,)).fetchall()
            result[table] = [r[0] if isinstance(r[0], dict) else json.loads(r[0]) for r in rows]
        self.observed("native-facts", rows=result)
        return result

    def row(self, f, a):
        rows = f.observer.execute(
            "SELECT to_jsonb(a) FROM spine.member_web_attempts a "
            "WHERE tenant_id=%s AND attempt_id=%s", (f.tenant_id, a["id"])).fetchall()
        self.need(len(rows) == 1, "required native eligibility row missing")
        return rows[0][0] if isinstance(rows[0][0], dict) else json.loads(rows[0][0])

    def outcome(self, f, a, *, initial=None, current=None):
        r = self.http(f, "GET", a["receipt"], cookie=a["cookie"],
                      extra={"Accept": "application/json"})
        self.need(r.status == 200, "protected committed receipt missing")
        self.privacy_headers(r)
        v = r.json()
        self.need({"initial_outcome", "current_resolution", "report_id"} <= set(v)
                  and set(v) <= {"initial_outcome", "current_resolution", "report_id", "card_id"},
                  "minimum protected resolution model differs")
        if v.get("card_id") is not None:
            rows = f.observer.execute("SELECT card_id FROM spine.reports "
                                      "WHERE tenant_id=%s AND report_id=%s",
                                      (f.tenant_id, v["report_id"])).fetchall()
            self.need(len(rows) == 1 and str(rows[0][0]) == v["card_id"],
                      "optional card projection not earned from same lawful report")
        o = v["initial_outcome"]
        self.need(set(o) == {"attempt_id", "initial_disposition", "committed_at",
                            "initial_report_id", "receipt_path"}, "initial outcome model differs")
        parsed_commit = datetime.fromisoformat(o["committed_at"].replace("Z", "+00:00"))
        self.need(parsed_commit.tzinfo is not None, "receipt commit time is not an earned instant")
        self.need(o["attempt_id"] == a["id"] and o["receipt_path"] == a["receipt"],
                  "receipt identity differs")
        if initial:
            self.need(o["initial_disposition"] == initial, "initial outcome differs")
        if current:
            self.need(v["current_resolution"] == current, "current resolution differs")
        self.need(STORY not in r.text and CONTACT not in r.text
                  and a["secret"].hex() not in r.text and a["cookie"] not in r.text,
                  "receipt disclosed source or capability")
        return v

    def committed(self, f, a, r, expected="admitted"):
        self.need(r.status == 303 and r.header("Location") == a["receipt"],
                  "native committed submission did not produce receipt locator")
        row = self.row(f, a)
        self.need(row["state"] == "COMMITTED" and row["initial_disposition"] == expected,
                  "native committed ledger outcome differs")
        outcome = self.outcome(f, a, initial=expected, current=expected)
        facts = self.facts(f)
        baseline = a["baseline"]
        self.need(len(facts["spine.member_web_attempts"]) == len(baseline["spine.member_web_attempts"]) + 1,
                  "single-attempt ledger count differs")
        if expected == "admitted":
            self.need(len(facts["spine.reports"]) == len(baseline["spine.reports"]) + 1
                      and len(facts["spine.cards"]) == len(baseline["spine.cards"]) + 1
                      and len(facts["spine.event_staging"]) == len(baseline["spine.event_staging"]) + 1
                      and facts["spine.intake_overflow"] == baseline["spine.intake_overflow"], "admitted producer effects differ")
        else:
            self.need(len(facts["spine.intake_overflow"]) == len(baseline["spine.intake_overflow"]) + 1
                      and facts["spine.cards"] == baseline["spine.cards"]
                      and facts["spine.reports"] == baseline["spine.reports"]
                      and facts["spine.event_staging"] == baseline["spine.event_staging"], "queued producer effects differ")
        self.need(facts["spine.staging_quarantine"] == baseline["spine.staging_quarantine"],
                  "submission produced quarantine")
        return outcome, facts

    def unavailable(self, f, a, response):
        self.need(response.status in (403, 404, 410, 503), "lost authority was not refused")
        self.need(not response.header("Location"), "refusal silently navigated to new admission")
        self.need(a["cookie"] not in response.text and a["token"] not in response.text,
                  "refusal echoed credentials")

    def act(self, f, operation, *args, **kwargs):
        receipt = getattr(f.lifecycle, operation)(*args, **kwargs)
        self.control_receipt(receipt, operation)
        if receipt.operation != operation or not receipt.native_steps or receipt.original_errors:
            raise ApparatusFailure("qualified lifecycle act did not complete")
        self.observed("lifecycle", receipt=receipt)
        return receipt

    def eventually(self, predicate):
        end = time.monotonic() + WAIT
        while time.monotonic() < end:
            value = predicate()
            if value:
                return value
            time.sleep(POLL)
        raise ApparatusFailure("bounded native synchronization not earned")

    def worker(self, operation):
        box = {}
        def run():
            try:
                box["value"] = operation()
            except BaseException as exc:
                box["error"] = exc
        thread = threading.Thread(target=run, daemon=True)
        fixture = getattr(self,"_worker_fixture",None)
        if fixture is not None and fixture.mode=="future":
            fixture.register_worker(thread)
        thread.start()
        return thread, box

    def finish(self, thread, box):
        thread.join(JOIN)
        if thread.is_alive():
            raise ApparatusFailure("native worker did not terminate in bound")
        if "error" in box:
            raise box["error"]
        return box["value"]

    def blocked(self, f, actor_pid, blocker_pid):
        rows = f.observer.execute(
            "SELECT pid,pg_blocking_pids(pid),wait_event_type,wait_event "
            "FROM pg_stat_activity WHERE pid=%s", (actor_pid,)).fetchall()
        self.observed("native-wait", rows=rows)
        return rows and blocker_pid in rows[0][1] and rows[0][2] == "Lock"

    def browser_record(self, f, operation, *, values=None, attempts=()):
        r = f.browser.observe(operation, origins=(f.origin,), values=values or {},
                              attempts=tuple(a["id"] for a in attempts))
        expected = {"operation": r.operation, "backend": r.backend,
                    "scripts_enabled": r.scripts_enabled, "actions": list(r.actions),
                    "before": r.before, "after": r.after, "requests": list(r.requests),
                    "console": list(r.console), "observations": list(r.observations),
                    "original_errors": list(r.original_errors),
                    "started_utc": r.started_utc.isoformat(), "completed_utc": r.completed_utc.isoformat()}
        native = self.bind_record(r.actual_pin, expected)
        if (r.backend != f.expected_browser_backend or r.started_utc.tzinfo is None
                or r.completed_utc.tzinfo is None or r.started_utc < f.qualification.completed_utc):
            raise ApparatusFailure("actual browser backend/chronology differs")
        if operation == "scripts-disabled" and r.scripts_enabled:
            raise ApparatusFailure("disabled-script actual browser mode not earned")
        for observation in r.observations:
            index = observation.get("native_record_index")
            if type(index) is not int or not 0 <= index < len(native):
                raise ApparatusFailure("browser assertion lacks original native observation join")
        for request in r.requests:
            url = urllib.parse.urlsplit(request.get("url", ""))
            if url.scheme + "://" + url.netloc != f.origin:
                raise AssertionError("native browser made a third-party request")
        for a in attempts:
            if not any("/report/attempts/" + a + "/" in q.get("url", "") for q in r.requests):
                raise ApparatusFailure("browser request is not bound to selected attempt")
        if r.operation != operation or not r.actions or not r.observations or r.original_errors:
            raise ApparatusFailure("actual supported browser observation incomplete")
        if r.completed_utc < r.started_utc:
            raise ApparatusFailure("browser chronology differs")
        if operation == "screen-reader-errors" and not r.backend.startswith("native-at:"):
            raise ApparatusFailure("actual native assistive-technology observation absent")
        if not {"dom", "network", "focus"} <= {x.get("kind") for x in r.observations}:
            raise ApparatusFailure("actual DOM/network/focus records absent")
        self.observed("browser", record=r)
        return r

class Incumbent(NativeCase):
    """Mounted existing document only: no future table/schema/API is assumed."""
    def test_incumbent_substantive_native_help(self):
        f, = self.schedules("incumbent")
        entry = self.http(f, "GET", f.mounted_entry)
        if entry.status != 200 or "text/html" not in entry.header("Content-Type"):
            raise ApparatusFailure("existing mounted HTML document unavailable")
        self.help(f, self.http(f, "GET", "/emergency-help"))
        self.need(any(phrase in " ".join(entry.document().text) for phrase in f.expected_help),
                  "initial document lacks substantive script-independent help")

    def test_incumbent_native_form(self):
        f, = self.schedules("incumbent")
        r = self.http(f, "GET", f.mounted_entry)
        if r.status != 200 or "text/html" not in r.header("Content-Type"):
            raise ApparatusFailure("existing mounted HTML document unavailable")
        if f.incumbent_document_pin is None:
            raise ApparatusFailure("authenticated incumbent built-document pin absent")
        expected = self.pin_bytes(f.incumbent_document_pin)
        if r.body != expected:
            raise ApparatusFailure("served incumbent document differs from qualified buffer")
        d = r.document()
        self.need(any(x.get("method", "").lower() == "post"
                      and x.get("action", "").startswith("/") for x in d.forms)
                  and "content_text" in d.controls,
                  "mounted document has no script-independent reporting form")
        # No absent future route/schema/import or fixture POST refusal is counted.

class Future(NativeCase):
    def test_native_documents_and_asset_failures(self):
        f, = self.schedules("future")
        self.help(f, self.http(f, "GET", "/emergency-help"))
        a = self.issue(f)
        for operation in ("scripts-disabled", "assets-absent", "assets-failed", "assets-delayed"):
            r = self.browser_record(f, operation, values={"story": STORY}, attempts=(a,))
            self.need(r.after["document_status"] == 200 and r.after["form_action"] == a["action"],
                      "asset outage removed native form")
            self.need(r.after["help_text"] and all(x in r.after["help_text"] for x in f.expected_help),
                      "asset outage removed substantive help")
            self.need(r.after["submission_status"] == 303
                      and r.after["receipt_path"] == a["receipt"], "asset outage prevented native receipt")
            self.outcome(f, a, initial="admitted")
            # Each operation has a new attempt; no automatic replay of a committed form.
            if operation != "assets-delayed":
                a = self.issue(f)

    def test_existing_eligibility_and_absence_never_recreates(self):
        fs = self.schedules("future", ("ordinary-erasure", "early-source-erasure",
                                       "expiry-unswept", "nonce-replacement"))
        for f in fs:
            a = self.issue(f)
            deadline, now = self.actual_deadline(f, a)
            self.need(deadline > now, "fresh actual issued clock already expired")
            if f.schedule in ("ordinary-erasure", "early-source-erasure"):
                self.committed(f, a, self.submit(f, a))
                self.act(f, "erase", a["id"], source=f.schedule == "early-source-erasure")
            elif f.schedule == "expiry-unswept":
                self.act(f, "expire_unswept", a["id"])
                deadline, now = self.actual_deadline(f, a)
                self.need(deadline <= now, "actual unswept deadline is not expired")
            else:
                # Immutable issuance context is never UPDATEd by the fixture.
                # Sign a wrong nonce under the actual fictional signer instead.
                import os
                row=self.row(f,a)
                payload=json.loads(unb64(a["token"].split(".")[0]))
                self.need(payload[7]==row["issuance_nonce"],"actual challenge nonce differs")
                payload[7]=b64(os.urandom(32))
                self.need(payload[7]!=row["issuance_nonce"],"adverse nonce setup collided")
                a={**a,"token":b64(E(payload))+"."+b64(secret_digest(f.signing_keys[row["key_id"]],payload))}
            before = self.facts(f)
            r = self.submit(f, a)
            self.unavailable(f, a, r)
            self.need(self.facts(f) == before, "ineligible request recreated authority or producer")

    def test_erasure_and_submission_native_ordering(self):
        fs = self.schedules("future", ("erase-first", "submit-first"))
        for f in fs:
            a = self.issue(f)
            if f.schedule == "erase-first":
                with f.owner.transaction():
                    f.owner.execute(
                        "SELECT attempt_id FROM spine.member_web_attempts "
                        "WHERE tenant_id=%s AND attempt_id=%s FOR UPDATE",
                        (f.tenant_id, a["id"])).fetchone()
                    blocker = f.owner.info.backend_pid
                    thread, box = self.worker(lambda: self.submit(f, a))
                    pid = self.eventually(lambda: f.request_pid(a["id"]))
                    self.eventually(lambda: self.blocked(f, pid, blocker))
                    # This is the admitted fictional metadata-erasure act only.
                    f.owner.execute("DELETE FROM spine.member_web_attempts "
                                    "WHERE tenant_id=%s AND attempt_id=%s",
                                    (f.tenant_id, a["id"]))
                self.unavailable(f, a, self.finish(thread, box))
                facts = self.facts(f)
                self.need(not any(facts.values()), "erase-first created durable effects")
            else:
                with f.faults.commit_boundary("after-eligibility-lock-before-producer") as cut:
                    thread, box = self.worker(lambda: self.submit(f, a))
                    actual = cut.wait(WAIT)
                    self.need(actual["attempt_id"] == a["id"] and actual["lock_held"],
                              "submit-first native lock cut not earned")
                    eraser, eraser_box = self.worker(lambda: f.lifecycle.erase(a["id"], source=False))
                    self.eventually(lambda: self.blocked(f, cut.eraser_pid(), actual["backend_pid"]))
                    cut.release()
                    r = self.finish(thread, box)
                    self.need(r.status == 303, "submit-first did not commit its outcome")
                    receipt = self.finish(eraser, eraser_box)
                    self.need(not receipt.original_errors, "ordered metadata erase failed")
                before = self.facts(f)
                self.unavailable(f, a, self.submit(f, a))
                self.need(self.facts(f) == before and len(before["spine.reports"]) == 1,
                          "submit-first replay created a second admission")

    def test_restore_restart_and_key_lifecycle(self):
        fs = self.schedules("future", ("ordinary-restart", "restore-issued", "restore-erased",
                                       "restore-committed", "key-overlap", "key-revocation"))
        for f in fs:
            a = self.issue(f)
            original = self.row(f, a)
            generation = self.actual_generation(f)
            self.need(original["generation_id"] == generation, "issued row lacks current actual generation")
            if f.schedule == "ordinary-restart":
                self.act(f, "restart")
                self.need(self.row(f, a) == original and self.actual_generation(f) == generation,
                          "ordinary restart rotated issued context")
                self.committed(f, a, self.submit(f, a))
            elif f.schedule.startswith("restore"):
                if f.schedule == "restore-committed":
                    self.committed(f, a, self.submit(f, a))
                self.act(f, "snapshot")
                if f.schedule == "restore-erased":
                    self.act(f, "erase", a["id"], source=False)
                restoration = self.act(f, "restore_under_new_generation")
                phases = {step.get("phase") for step in restoration.native_steps}
                if not {"quiesced", "inflight-zero", "generation-advanced", "restore-complete",
                        "serving-resumed"} <= phases:
                    raise ApparatusFailure("actual restore serving cuts incomplete")
                self.need(self.actual_generation(f) != generation, "restore did not advance actual external generation")
                before = self.facts(f)
                self.unavailable(f, a, self.submit(f, a))
                self.need(self.facts(f) == before, "restored old attempt admitted")
                read = self.http(f, "GET", a["receipt"], cookie=a["cookie"])
                self.unavailable(f, a, read)
                if f.schedule == "restore-committed":
                    self.act(f, "certify_old_generation_read_only")
                    self.outcome(f, a, initial="admitted")
                    self.unavailable(f, a, self.submit(f, a))
                new = self.issue(f)
                self.need(self.row(f, new)["generation_id"] == self.actual_generation(f),
                          "new issuance did not bind restored generation")
                self.committed(f, new, self.submit(f, new))
            else:
                self.act(f, "rotate_key", revoke_old=f.schedule == "key-revocation")
                self.need(self.row(f, a) == original, "rotation rewrote old context")
                if f.schedule == "key-overlap":
                    self.committed(f, a, self.submit(f, a))
                    new = self.issue(f)
                    self.need(self.row(f, new)["key_id"] != original["key_id"],
                              "new issuance did not use new key")
                else:
                    before = self.facts(f)
                    self.unavailable(f, a, self.submit(f, a))
                    self.need(self.facts(f) == before, "revoked authority admitted")

    def test_tabs_scoped_cookies_and_history(self):
        f, = self.schedules("future")
        r = self.browser_record(f, "two-first-tabs-reversed-cookie-arrival", values={"story": STORY})
        self.need(len(r.after["attempts"]) == 2 and len(set(r.after["attempts"])) == 2,
                  "first tabs did not retain distinct identities")
        self.need(r.after["cookie_paths"] == [
            "/report/attempts/" + a + "/" for a in r.after["attempts"]],
            "tab cookie scope differs")
        self.need(r.after["admissions"] == 2 and r.after["protected_receipts"] == 2,
                  "reversed cookie arrival broke two native submissions")
        first_facts = self.facts(f)
        self.need(len(first_facts["spine.reports"]) == 2
                  and len(first_facts["spine.member_web_attempts"]) == 2,
                  "tab DOM observations lack matching native outcomes")
        r = self.browser_record(f, "same-attempt-reload-back-help-double-action",
                                values={"story": STORY})
        self.need(r.after["issuer_requests"] == 1 and r.after["admissions"] == 1
                  and r.after["stable_challenge"] and r.after["stable_cookie"],
                  "history/help silently reissued or same-attempt tabs duplicated")
        second_facts = self.facts(f)
        self.need(len(second_facts["spine.reports"]) == 3,
                  "same-attempt tab observation lacks one additional native outcome")
        r = self.browser_record(f, "cookie-loss-no-silent-rekey", values={"story": STORY})
        self.need(r.after["unconfirmed"] and r.after["new_issuer_requests"] == 0
                  and r.after["new_submissions"] == 0 and not r.after["replacement_cookie"],
                  "cookie loss silently recreated authority")
        self.need(self.facts(f) == second_facts, "cookie loss browser flow changed durable state")

    def test_canonical_vectors_and_actual_mac_domains(self):
        f, = self.schedules("future")
        cases = (
            ("A\u030a", None, None, None, "e1b48673f1bc1cd6c20b37738bd2acfa2d162b836f574a389dcffb7c34066dff"),
            ("Å", None, None, None, "4f19a73d61ff741ea17e0aeb666371adda95076bb37f0889a74a8bf04292d8dd"),
            ('x",null,["y', "", None, None, "ebd512cc511bb20c8fd3ded13c876de6830ef48891a6d25b56ffbf4314bcea4c"),
            (" 🧭 \n", CONTACT, None, None, "258e87f57ba8b6b6ede924c5eac24e33fef5692022a7c8b4ae59c3828ab12679"),
            ("date", None, "naive", "2026-10-04T00:00:00.000000",
             "75370af25a9152f55b3028f216c29ce294f99a4d6e615fd2bc017659dc5fbd0c"),
            ("date", None, "aware-utc", "2026-10-04T00:00:00.000000Z",
             "6919676f4cf1cdbea8d2a5218b895377f04d5973d151ea66c1e18b9066838c1c"),
        )
        with f.faults.issuer_entropy(secret=VECTOR_SECRET):
            a = self.issue(f)
        if a["secret"] != VECTOR_SECRET:
            raise ApparatusFailure("real issuer entropy control did not earn declared bytes")
        row = self.row(f, a)
        # SQL timestamp display is normalized to the frozen issuance bytes.
        row["issued_at_canonical"] = datetime.fromisoformat(row["issued_at_canonical"].replace("Z", "+00:00")).astimezone(
            timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")
        vc = V(f.tenant_id, a["id"], row["key_id"], row["generation_id"],
               row["issuance_nonce"], row["issued_at_canonical"])
        verifier = secret_digest(a["secret"], vc)
        self.need(bytes.fromhex(row["credential_verifier"].removeprefix("\\x")) == verifier,
                  "actual stored credential verifier uses wrong bytes/domain")
        token = a["token"].split(".")
        self.need(len(token) == 2, "challenge structure differs")
        payload = csrf_payload(
            f.tenant_id, a["id"], row["key_id"], row["generation_id"],
            row["issuance_nonce"], row["issued_at_canonical"], verifier)
        self.need(unb64(token[0]) == E(payload)
                  and unb64(token[1]) == secret_digest(f.signing_keys[row["key_id"]], payload),
                  "actual challenge payload/MAC differs")
        all_vectors = []
        for story, contact, kind, clock, expected_mac in cases:
            value = C(VECTOR_T, VECTOR_A, VECTOR_KID, VECTOR_G, VECTOR_N, VECTOR_I,
                      story, contact, kind, clock)
            all_vectors.append(secret_digest(VECTOR_SECRET, value))
            self.need(all_vectors[-1].hex() == expected_mac, "fixed canonical byte/MAC vector differs")
            self.observed("canonical-vector", value=value, encoded=E(value),
                          mac=all_vectors[-1])
        self.need(len(set(all_vectors)) == len(all_vectors), "canonical Unicode/null/delimiter collapsed")
        for story, contact, kind, clock, expected_mac in cases:
            actual_attempt = self.issue(f)
            actual_contact = None if not contact else contact.strip()
            self.committed(f, actual_attempt, self.submit(f, actual_attempt, story=story,
                contact=contact or "", occurred=clock or ""))
            actual_row = self.row(f, actual_attempt)
            issued = datetime.fromisoformat(actual_row["issued_at_canonical"].replace("Z", "+00:00")).astimezone(
                timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")
            expected = C(f.tenant_id, actual_attempt["id"], actual_row["key_id"],
                         actual_row["generation_id"], actual_row["issuance_nonce"], issued,
                         story, actual_contact, kind, clock)
            self.need(bytes.fromhex(actual_row["request_commitment"].removeprefix("\\x"))
                      == secret_digest(actual_attempt["secret"], expected),
                      "actual product vector commitment differs")
        # These fresh product observations complement the fixed byte vectors.

        a["baseline"] = self.facts(f)
        a["baseline"]["spine.member_web_attempts"] = [r for r in a["baseline"]["spine.member_web_attempts"]
                                                     if r["attempt_id"] != a["id"]]
        self.committed(f, a, self.submit(f, a, story="A\u030a", contact="  member@example.edu  ",
                                        occurred="2026-10-04T02:00:00+02:00"))
        row = self.row(f, a)
        row["issued_at_canonical"] = datetime.fromisoformat(row["issued_at_canonical"].replace("Z", "+00:00")).astimezone(
            timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")
        cc = C(f.tenant_id, a["id"], row["key_id"], row["generation_id"],
               row["issuance_nonce"], row["issued_at_canonical"], "A\u030a", CONTACT,
               "aware-utc", "2026-10-04T00:00:00.000000Z")
        self.need(bytes.fromhex(row["request_commitment"].removeprefix("\\x"))
                  == secret_digest(a["secret"], cc), "actual request commitment differs")
        before = self.facts(f)
        r = self.submit(f, a, story="A\u030a", contact=CONTACT,
                        occurred="2026-10-04T00:00:00Z")
        self.need(r.status == 303 and self.facts(f) == before,
                  "equivalent aware-time retry was not idempotent")
        self.need(self.submit(f, a, story="Å", contact=CONTACT,
                              occurred="2026-10-04T00:00:00Z").status == 409,
                  "distinct combining-text request was merged")
        # Same-secret cross-context evidence is earned against actual issuer rows.
        with f.faults.issuer_entropy(secret=VECTOR_SECRET):
            b = self.issue(f)
        self.need(self.row(f, b)["credential_verifier"] != row["credential_verifier"],
                  "same-secret different-attempt verifier collapsed")
        if f.peer is None:
            raise ApparatusFailure("fresh cross-tenant issuer fixture absent")
        if (f.peer.qualification.source_basis != BASIS or f.peer.mode != "future"
                or f.peer.tenant_id == f.tenant_id or f.peer.owner is f.owner
                or not f.peer.ssl_context or not f.peer.qualification.admission_pins):
            raise ApparatusFailure("cross-tenant fixture basis differs")
        for pin in (*f.peer.qualification.source_pins, *f.peer.qualification.admission_pins,
                    f.peer.qualification.construction_pin):
            raw = pin.path.read_bytes()
            if (len(raw), hashlib.sha256(raw).hexdigest()) != (pin.size, pin.digest):
                raise ApparatusFailure("cross-tenant fixture custody differs")
        with f.peer.faults.issuer_entropy(secret=VECTOR_SECRET):
            p = self.issue(f.peer)
        self.need(self.row(f.peer, p)["credential_verifier"] != row["credential_verifier"],
                  "same-secret cross-tenant verifier collapsed")

    def correction(self, f):
        a = self.issue(f)
        before = self.facts(f)
        r = self.submit(f, a, story=ADVERSE, contact=ADVERSE, occurred="not-a-date")
        self.need(r.status == 422, "known native model error not rendered as correction")
        self.privacy_headers(r)
        d = r.document()
        self.need(d.controls["content_text"] == ADVERSE and d.controls["reporter_ref"] == ADVERSE
                  and d.controls["occurred_at"] == "not-a-date",
                  "authorized form controls were not losslessly refilled")
        self.need(d.controls["csrf_token"] == a["token"]
                  and any(x.get("action") == a["action"] for x in d.forms),
                  "422 changed attempt identity")
        self.need(d.messages and all(message == f.expected_field_messages[field]
                                     for field, message in d.messages),
                  "native diagnostics did not use fixed field reasons")
        self.need("<script>alert(" not in r.text and "&lt;script&gt;" in r.text,
                  "native refill was not escaped")
        self.need(self.facts(f) == before and self.row(f, a)["state"] == "ISSUED",
                  "422 stored a draft/commitment or admitted")
        self.committed(f, a, self.submit(f, a, story=ADVERSE, contact=ADVERSE))
        self.need(self.submit(f, a, story=ADVERSE, contact=ADVERSE).status == 303,
                  "corrected same-body retry failed")
        committed_facts = self.facts(f)
        original_outcome = self.outcome(f, a)
        for fields in (("",ADVERSE,""),(ADVERSE,ADVERSE,"not-a-date")):
            conflict = self.submit(f,a,story=fields[0],contact=fields[1],occurred=fields[2])
            self.need(conflict.status==409 and not conflict.document().forms,
                      "committed invalid body became correction/unavailable instead of conflict")
            self.need(a["receipt"] in conflict.document().links,
                      "committed conflict lost its protected outcome locator")
            self.need(self.facts(f)==committed_facts and self.outcome(f,a)==original_outcome,
                      "committed invalid request changed durable admission or outcome")
        self.need(self.submit(f,a,story=ADVERSE,contact=ADVERSE).status==303,
                  "restored committed request no longer resolves same receipt")
        self.need(self.facts(f)==committed_facts,"restored committed request duplicated effects")
        return a

    def test_protected_refill_and_corrected_one_admission(self):
        fs = self.schedules("future", ("correction", "forged-cookie", "wrong-origin"))
        for f in fs:
            if f.schedule == "correction":
                self.correction(f)
                continue
            a = self.issue(f)
            before = self.facts(f)
            headers = {"Origin": "https://other.example.edu"} if f.schedule == "wrong-origin" else {}
            if f.schedule == "forged-cookie":
                a = {**a, "cookie": COOKIE_NAME + "=" + b64(b"\0" * 32)}
            r = self.submit(f, a, story=ADVERSE, occurred="not-a-date", extra=headers)
            self.need(r.status == 403 and ADVERSE not in r.text and "&lt;script&gt;" not in r.text,
                      "unauthorized request received protected refill")
            self.need(self.facts(f) == before, "forged correction mutated durable state")

    def same_attempt(self, f):
        a = self.issue(f)
        threads = [self.worker(lambda: self.submit(f, a)) for _ in range(2)]
        replies = [self.finish(*work) for work in threads]
        self.need(all(r.status == 303 and r.header("Location") == a["receipt"] for r in replies),
                  "same-attempt contender did not get common outcome")
        self.committed(f, a, replies[0])
        before = self.facts(f)
        conflict = self.submit(f, a, story="A different fictional report")
        self.need(conflict.status == 409 and not conflict.document().forms
                  and a["receipt"] in conflict.document().links,
                  "committed changed-body request became a correction/resubmit")
        self.need(self.facts(f) == before, "committed conflict admitted another report")
        return a

    def test_concurrent_double_action_and_response_loss(self):
        fs = self.schedules("future", ("same-attempt", "response-loss"))
        for f in fs:
            if f.schedule == "same-attempt":
                self.same_attempt(f)
            else:
                a = self.issue(f)
                conn = self.submit(f, a, read=False)
                try:
                    self.eventually(lambda: self.row(f, a)["state"] == "COMMITTED")
                finally:
                    conn.close()  # actual response is deliberately not read
                original = self.outcome(f, a, initial="admitted")
                self.act(f, "restart")
                self.need(self.outcome(f, a) == original, "restart changed ambiguous-commit resolution")
                self.need(self.submit(f, a).status == 303, "protected retry failed after response loss")
                self.need(len(self.facts(f)["spine.reports"]) == 1, "response loss duplicated producer")

    def test_native_transaction_and_postcommit_faults(self):
        names = ("before-producer", "after-producer", "after-queue-or-report",
                 "ledger-update", "commit-exit", "postcommit-render",
                 "postcommit-health", "postcommit-close")
        for f in self.schedules("future", names):
            a = self.issue(f)
            before = self.facts(f)
            with f.faults.commit_boundary(f.schedule) as cut:
                try:
                    r = self.submit(f, a)
                    self.observed("boundary-http", status=r.status)
                except (OSError, http.client.HTTPException) as exc:
                    self.observed("original-transport-error", exception=exc)
                receipt = cut.receipt()
                if not receipt.native_steps or receipt.original_errors:
                    raise ApparatusFailure("real transaction boundary was not earned")
                self.observed("boundary-cut", receipt=receipt)
            if f.schedule.startswith("postcommit"):
                self.outcome(f, a, initial="admitted")
                self.need(len(self.facts(f)["spine.reports"]) == 1,
                          "postcommit fault lost or duplicated committed producer")
            else:
                self.need(self.facts(f) == before and self.row(f, a)["state"] == "ISSUED",
                          "definite failed transaction retained partial producer/ledger")
                self.committed(f, a, self.submit(f, a))

    def queued(self, f):
        self.act(f, "fill_admission_window")
        a = self.issue(f)
        self.committed(f, a, self.submit(f, a), "queued")
        self.act(f, "age_admission_window")
        return a

    def drain(self, f):
        return f.damper.drain_overflow(f.drainer, tenant_id=f.tenant_id,
                              source_channel="member_web", limit=1)

    def lineage(self, f, kind):
        a = self.queued(f)
        before = self.facts(f)
        caught = None
        with f.faults.real_lineage_fault(kind) as fault:
            try:
                self.drain(f)
            except BaseException as exc:
                caught = exc
                frames = []
                tb = exc.__traceback__
                while tb is not None:
                    frames.append(tb.tb_frame.f_code)
                    tb = tb.tb_next
                self.need(f.damper._drain_locked.__code__ in frames,
                          "lineage error did not originate in actual ordinary drain")
                self.observed("original-lineage-exception", exception=exc,
                              traceback=exc.__traceback__, cause=exc.__cause__,
                              context=exc.__context__)
                expected = {"check": "23514", "foreign-key": "23503",
                            "lookup": "42P01", "transaction-exit": "23503"}.get(kind)
                if expected:
                    self.need(isinstance(exc, f.driver.Error) and exc.sqlstate == expected,
                              "lineage failure was not expected native SQLSTATE")
                else:
                    self.need(not isinstance(exc, f.driver.Error)
                              and isinstance(exc, RuntimeError),
                              "affected-row invariant did not propagate original application error")
                self.need(not any(getattr(exc, name, None) for name in (
                    "rollback_error", "cleanup_error", "guard_cleanup_error",
                    "owned_phase_error", "witness_cleanup_error")),
                    "lineage original failure has unresolved cleanup attachment")
            else:
                self.fail("matched lineage fault was swallowed or quarantined")
            receipt = self.control_receipt(fault.receipt(), "lineage-" + kind)
            phases = {step.get("phase") for step in receipt.native_steps}
            target = [step for step in receipt.native_steps
                      if step.get("target_relation") == "spine.member_web_attempts"]
            if not target or "new-lineage-path" not in phases:
                raise ApparatusFailure("actual error is not joined to new mapping target/phase")
            if kind in ("check", "foreign-key", "transaction-exit"):
                name = getattr(caught.diag, "constraint_name", None)
                self.need(name is not None and any(step.get("constraint_name") == name for step in target),
                          "native constraint diagnostic does not match fixture target")
                rows = f.owner.execute(
                    "SELECT n.nspname,t.relname,c.conname,pg_get_constraintdef(c.oid) "
                    "FROM pg_constraint c JOIN pg_class t ON t.oid=c.conrelid "
                    "JOIN pg_namespace n ON n.oid=t.relnamespace WHERE c.conname=%s", (name,)).fetchall()
                self.need(len(rows) == 1 and rows[0][:3] == ("spine", "member_web_attempts", name),
                          "actual constraint catalog is not the new mapping relation")
                self.observed("actual-fault-constraint", rows=rows)
            if kind == "cursor-acquisition":
                self.need(caught is fault.original_fault,
                          "linkage cursor cut replaced the actual original exception")
                self.need(any(step.get("failed_cursor")=="new-linkage-acquisition"
                              and step.get("helper_query_entered") is False for step in target),
                          "failed linkage cursor/query cut lacks exact phase evidence")
            if kind == "lookup":
                self.need("lookup-before-new-context" in phases,
                          "lookup fault did not earn the before-context phase")
                self.need("member_web_attempts" in caught.diag.message_primary,
                          "native lookup error names unrelated relation")
            if not receipt.native_steps or receipt.original_errors:
                raise ApparatusFailure("real native constraint/cut not established")
            if kind == "transaction-exit":
                self.need(receipt.native_steps[-1]["phase"] == "transaction-exit",
                          "deferred constraint did not fail at transaction exit")
            self.observed("fault-custody", receipt=receipt)
        self.need(self.facts(f) == before, "lineage fault altered full queue/report/event/ledger/quarantine")
        return a

    def test_atomic_queue_lineage_and_original_native_failures(self):
        names = ("success", "check", "foreign-key", "affected-row", "lookup", "transaction-exit", "cursor-acquisition")
        for f in self.schedules("future", names):
            if f.schedule != "success":
                self.lineage(f, f.schedule)
                continue
            a = self.queued(f)
            original = self.outcome(f, a, initial="queued", current="queued")["initial_outcome"]
            before = self.facts(f)
            out = self.drain(f)
            self.need(len(out) == 1, "lawful ordinary drain did not land queue")
            facts = self.facts(f)
            self.need(not facts["spine.intake_overflow"]
                      and len(facts["spine.reports"]) == len(before["spine.reports"]) + 1
                      and len(facts["spine.event_staging"]) == len(before["spine.event_staging"]) + 1
                      and not facts["spine.staging_quarantine"], "drain durable effects differ")
            projected = self.outcome(f, a, initial="queued", current="admitted")
            landed_report = facts["spine.reports"][-1] if len(facts["spine.reports"]) == 1 else next(
                row for row in facts["spine.reports"] if row["report_id"] == out[0]["report_id"])
            landed_events = [row for row in facts["spine.event_staging"]
                             if row["card_id"] == out[0]["card_id"]]
            self.need(landed_report["card_id"] == out[0]["card_id"]
                      and len(landed_events) == 1 and landed_events[0]["literal"] == "report.received",
                      "ordinary landing card/report/event identity differs")
            self.need(projected["initial_outcome"] == original
                      and projected["report_id"] == out[0]["report_id"],
                      "ordinary drain rewrote initial outcome or lost current pointer")
            self.need(self.row(f, a)["origin_overflow_id"]
                      == before["spine.intake_overflow"][0]["overflow_id"],
                      "queue origin lineage changed")

    def test_legacy_poison_world_and_closed_mapping(self):
        names = ("legacy", "poison", "world", "closed-mapping")
        for f in self.schedules("future", names):
            if f.schedule == "legacy":
                self.act(f, "fill_admission_window")
                r = self.http(f, "POST", "/api/reports",
                              {"content_text": STORY},
                              media="application/json", extra=f.legacy_headers)
                self.need(r.status in (201, 202), "legacy report interface failed")
                self.need(not self.facts(f)["spine.member_web_attempts"], "legacy route acquired attempt identity")
                self.act(f, "age_admission_window")
                self.need(len(self.drain(f)) == 1, "NO_WEB_MAPPING legacy drain failed")
            else:
                a = self.queued(f)
                if f.schedule == "poison":
                    overflow = self.row(f, a)["origin_overflow_id"]
                    receipt = f.faults.poison_queued_payload(overflow)
                    self.need(not receipt.original_errors and receipt.native_steps,
                              "actual prehook poison fixture failed")
                    before = self.facts(f)
                    self.need(self.drain(f) == [], "actual prehook poison was not removed")
                    facts = self.facts(f)
                    self.need(not facts["spine.intake_overflow"]
                              and facts["spine.reports"] == before["spine.reports"]
                              and len(facts["spine.staging_quarantine"]) == len(before["spine.staging_quarantine"]) + 1,
                              "prehook poison quarantine/delete contract differs")
                elif f.schedule == "world":
                    before = self.facts(f)
                    with f.faults.world_lock() as lock:
                        thread, box = self.worker(lambda: self.drain(f))
                        self.eventually(lambda: self.blocked(
                            f, f.drainer.info.backend_pid, lock.backend_pid))
                        thread.join(JOIN)
                        self.need(not thread.is_alive() and "error" in box,
                                  "native WORLD lock failure was not observed")
                        exc = box["error"]
                        self.need(isinstance(exc, f.driver.Error) and exc.sqlstate == "55P03",
                                  "WORLD did not propagate native lock timeout")
                        self.observed("original-world-exception", exception=exc)
                    self.need(self.facts(f) == before, "WORLD altered queue or quarantined")
                else:
                    self.act(f, "expire_unswept", a["id"])
                    out = self.drain(f)
                    self.need(len(out) == 1, "closed mapping blocked lawful ordinary drain")
                    self.need(self.row(f, a)["current_report_id"] is None,
                              "closed mapping was renewed by drain")
                    self.unavailable(f, a, self.http(f, "GET", a["receipt"], cookie=a["cookie"]))

    def test_transport_and_model_bounds(self):
        names = ("max-valid", "one-byte-over", "duplicate", "extra",
                 "file", "charset", "unsupported-media", "nul", "duplicate-cookie",
                 "content-over", "contact-over", "date-over", "challenge-over",
                 "malformed-escape", "invalid-utf8")
        for f in self.schedules("future", names):
            a = self.issue(f)
            before = self.facts(f)
            if f.schedule == "max-valid":
                # The maximum URL-encoded model includes Unicode and reserved punctuation.
                text = "🧭" * CONTENT_LIMIT
                body = urllib.parse.urlencode({
                    "csrf_token": a["token"], "content_text": text,
                    "reporter_ref": "🧭" * CONTACT_LIMIT, "occurred_at": ""}).encode()
                self.need(len(body) <= BODY_LIMIT, "declared body limit excludes valid maximal encoding")
                r = self.http(f, "POST", a["action"], raw=body, cookie=a["cookie"])
                self.committed(f, a, r)
                continue
            if f.schedule in ("content-over", "contact-over", "date-over"):
                story = "x" * (CONTENT_LIMIT + 1) if f.schedule == "content-over" else STORY
                contact = "x" * (CONTACT_LIMIT + 1) if f.schedule == "contact-over" else CONTACT
                occurred = "2" * (DATE_LIMIT + 1) if f.schedule == "date-over" else ""
                r = self.submit(f, a, story=story, contact=contact, occurred=occurred)
                self.need(r.status == 422, "one-over model bound did not produce fixed correction")
                field = {"content-over": "content_text", "contact-over": "reporter_ref",
                         "date-over": "occurred_at"}[f.schedule]
                self.need(r.document().controls.get(field, "") !=
                          {"content_text": story, "reporter_ref": contact, "occurred_at": occurred}[field],
                          "oversized control was echoed or silently truncated")
                self.need(self.facts(f) == before and self.row(f, a)["state"] == "ISSUED",
                          "one-over model bound changed durable state")
                continue
            fields = {"csrf_token": a["token"], "content_text": STORY}
            raw = urllib.parse.urlencode(fields).encode()
            media = "application/x-www-form-urlencoded"
            cookie = a["cookie"]
            if f.schedule == "one-byte-over":
                raw = b"x" * (BODY_LIMIT + 1)
                expected = 413
            elif f.schedule == "duplicate":
                raw += b"&content_text=other"
                expected = 400
            elif f.schedule == "extra":
                raw += b"&tenant_id=00000000-0000-4000-8000-000000000099"
                expected = 400
            elif f.schedule == "file":
                raw, media, expected = b"--fixture\r\n", "multipart/form-data; boundary=fixture", 415
            elif f.schedule == "charset":
                media, expected = media + "; charset=iso-8859-1", 415
            elif f.schedule == "unsupported-media":
                media, expected = "text/plain", 415
            elif f.schedule == "challenge-over":
                raw = urllib.parse.urlencode({"csrf_token": "A" * (CHALLENGE_LIMIT + 1),
                                            "content_text": STORY}).encode()
                expected = (400, 403)
            elif f.schedule == "malformed-escape":
                raw += b"%Q0"
                expected = 400
            elif f.schedule == "invalid-utf8":
                raw += b"%FF"
                expected = 400
            elif f.schedule == "nul":
                raw += b"%00"
                expected = 422
            else:
                cookie += "; " + COOKIE_NAME + "=" + b64(b"\0" * 32)
                expected = 403
            r = self.http(f, "POST", a["action"], raw=raw, cookie=cookie, media=media)
            self.need(r.status in expected if isinstance(expected, tuple) else r.status == expected,
                      "fixed transport refusal differs")
            if f.schedule == "nul":
                self.need("\0" not in r.text and STORY not in r.document().controls.get("content_text", ""),
                          "unrepresentable field was echoed or silently altered")
                self.need(r.document().messages and all(
                    message == f.expected_field_messages[field] for field, message in r.document().messages),
                    "unrepresentable field diagnostics are not fixed")
            else:
                self.need(STORY not in r.text and a["token"] not in r.text
                          and not r.document().forms, "malformed request was echoed/refilled")
            self.need(self.facts(f) == before, "transport refusal changed durable facts")

    def test_issuance_policy_pause_and_quiet_cleanup(self):
        names = ("issue-bound", "missing-policy", "closed-policy", "pause-resume", "quiet-cleanup")
        for f in self.schedules("future", names):
            if f.schedule == "issue-bound":
                count = f.expected_profile["live_issued_limit"]
                work = [self.worker(lambda: self.http(f, "GET", "/report"))
                        for _ in range(count + 2)]
                results = [self.finish(*x) for x in work]
                self.need(sum(r.status == 303 for r in results) == count,
                          "concurrent issuance exceeded or undershot live bound")
                self.need(all(r.status in (303, 503) for r in results),
                          "issuance full response was not honest unavailable")
                for r in results:
                    if r.status == 503:
                        self.need(all(p in " ".join(r.document().text) for p in f.expected_help),
                                  "full issuance removed substantive help")
                facts = self.facts(f)
                self.need(len(facts["spine.member_web_attempts"]) == count
                          and not facts["spine.reports"], "issuance allocation was not atomic")
            else:
                a = self.issue(f)
                if f.schedule == "quiet-cleanup":
                    self.act(f, "expire_unswept", a["id"])
                    self.act(f, "protected_lane_and_quiet_cleanup")
                    self.need(not self.facts(f)["spine.member_web_attempts"],
                              "actual quiet/protected cleanup left expired authority")
                    self.unavailable(f, a, self.submit(f, a))
                else:
                    operation = {"missing-policy": "unset_policy", "closed-policy": "close_policy",
                                 "pause-resume": "pause"}[f.schedule]
                    self.act(f, operation)
                    before = self.facts(f)
                    self.unavailable(f, a, self.submit(f, a))
                    self.need(self.facts(f) == before, "closed policy admitted producer")
                    if f.schedule == "pause-resume":
                        self.act(f, "resume")
                        self.committed(f, a, self.submit(f, a))
        # This witness exercises proposed T2 policy only; real source clocks,
        # protected cleanup and restore custody remain separately qualified.

    def test_actual_keyboard_at_and_recovery(self):
        names = ("keyboard-only", "screen-reader-errors", "back-copy-limit",
                 "response-loss-recovery", "conservative-receipt")
        for f in self.schedules("future", names):
            a = self.issue(f)
            r = self.browser_record(f, f.schedule, values={
                "story": ADVERSE, "contact": CONTACT, "invalid_date": "not-a-date"}, attempts=(a,))
            self.need(r.after["focus_order"] and not r.after["focus_trap"],
                      "actual keyboard flow is incomplete or traps focus")
            if f.schedule == "screen-reader-errors":
                self.need(r.after["error_summary_focused"]
                          and r.after["field_error_association"]
                          and r.after["label_association"] and r.after["announced_errors"],
                          "actual AT/error associations incomplete")
                self.need(r.after["refilled_story"] == ADVERSE
                          and r.after["attempt_id"] == a["id"], "AT correction lost story or identity")
            elif f.schedule == "back-copy-limit":
                self.need(r.after["unconfirmed"] and r.after["honest_local_copy_limit"]
                          and r.after["new_submissions"] == 0,
                          "lost capability promised draft recovery or replayed")
            else:
                self.need(r.after["receipt_path"] == a["receipt"]
                          and r.after["admissions"] == 1, "keyboard/recovery did not earn one receipt")
                self.outcome(f, a)
            if f.schedule == "conservative-receipt":
                self.need(r.after["conservative_guidance"]
                          and not r.after["claims_processing_or_delivery"],
                          "posture failure removed or overstated earned receipt")
            self.need(not r.after["claims_human_response"], "browser receipt claimed human response")

    def test_privacy_current_projection_and_legacy_compatibility(self):
        names = ("shield", "queued-projection", "legacy-json", "protected-logs")
        for f in self.schedules("future", names):
            if f.schedule == "legacy-json":
                before = self.facts(f)
                r = self.http(f, "POST", "/api/reports",
                              {"content_text": STORY, "reporter_ref": CONTACT}, media="application/json", extra=f.legacy_headers)
                self.need(r.status in (200, 201), "legacy valid ReportIn failed")
                self.need(set(r.json()) == {"disposition", "card_id", "report_id", "emergency_redirect", "safety_line_elevated"}, "legacy ReportOut shape changed")
                facts = self.facts(f)
                self.need(not facts["spine.member_web_attempts"] and len(facts["spine.reports"]) == 1,
                          "legacy acquired new attempt semantics")
                bad = self.http(f, "POST", "/api/reports", {"content_text": ADVERSE,
                              "occurred_at": "not-a-date"}, media="application/json",
                              extra=f.legacy_headers)
                self.need(bad.status == 422 and ADVERSE not in bad.text,
                          "legacy fixed validation response changed")
                self.need(len(before["spine.reports"]) == 0, "legacy fixture was not fresh")
                continue
            if f.schedule == "protected-logs":
                with f.logs.capture() as capture:
                    a = self.issue(f)
                    correction = self.submit(f, a, story=ADVERSE, occurred="not-a-date")
                    self.need(correction.status == 422, "captured known correction was not rendered")
                    self.committed(f, a, self.submit(f, a))
                    forged = {**a, "token": "forged-fixture-token"}
                    self.need(self.submit(f, forged, story=ADVERSE, occurred="not-a-date").status == 403,
                              "captured forged correction was not refused")
                    self.outcome(f, a)
                records = capture.records()
                if not records:
                    raise ApparatusFailure("actual owned log capture absent")
                receipt = self.control_receipt(capture.receipt(), "log-capture")
                if not any(step.get("records_sha256") == hashlib.sha256(E(records)).hexdigest()
                           for step in receipt.native_steps):
                    raise ApparatusFailure("asserted owned log records lack native capture join")
                wire = E(records).decode("utf-8")
                for private in (STORY, CONTACT, ADVERSE, a["token"], a["cookie"]):
                    self.need(private not in wire, "owned application/access logs contain private input")
                self.observed("owned-log-custody", records=records, receipt=receipt)
                self.privacy_headers(self.http(f, "GET", a["receipt"], cookie=a["cookie"]))
                continue
            a = self.queued(f) if f.schedule == "queued-projection" else self.issue(f)
            if f.schedule != "queued-projection":
                self.committed(f, a, self.submit(f, a))
            original = self.outcome(f, a)["initial_outcome"]
            if f.schedule == "shield":
                self.act(f, "shield_current_report", original["initial_report_id"])
                v = self.outcome(f, a, initial="admitted", current="unconfirmed")
                self.need(v["initial_outcome"] == original and v["report_id"] is None
                          and v.get("card_id") is None, "shield leaked stale current projection")
                path, headers = f.projection_probe
                probe = self.http(f, "GET", path, extra=headers)
                self.need(probe.status in (403, 404) and STORY not in probe.text,
                          "independent narrow source projection bypassed shielding")
            elif f.schedule == "queued-projection":
                self.need(self.outcome(f, a)["report_id"] is None, "queue pointer falsely earned report")
                self.drain(f)
                v = self.outcome(f, a, current="admitted")
                self.need(v["initial_outcome"] == original and v["report_id"] is not None,
                          "current projection changed initial queue history")
            read = self.http(f, "GET", a["receipt"], cookie=a["cookie"])
            self.privacy_headers(read)
            self.need(all(not asset.startswith(("http:", "https:", "//"))
                          for asset in read.document().assets), "receipt loads third-party asset")
            before = self.facts(f)
            forged = self.http(f, "GET", a["receipt"], cookie=COOKIE_NAME + "=" + b64(b"\0" * 32))
            self.unavailable(f, a, forged)
            self.need(self.facts(f) == before, "protected read invoked producer")

    def variant(self, f, receipt, control, *, restoring=False):
        from .contracts import VariantReceipt
        if not isinstance(receipt, VariantReceipt) or receipt.control != control:
            raise ApparatusFailure("finite source variant identity differs")
        before = self.pin_bytes(receipt.source_before)
        after = self.pin_bytes(receipt.source_after)
        patch = self.pin_bytes(receipt.patch_pin)
        expected = f.control_hunks.get(control)
        if expected is None:
            raise ApparatusFailure("independently approved exact control hunk absent")
        planned = self.pin_bytes(expected)
        actual = "".join(difflib.unified_diff(
            before.decode("utf-8").splitlines(keepends=True),
            after.decode("utf-8").splitlines(keepends=True),
            fromfile="base", tofile="variant")).encode("utf-8")
        if restoring:
            actual = "".join(difflib.unified_diff(
                after.decode("utf-8").splitlines(keepends=True),
                before.decode("utf-8").splitlines(keepends=True),
                fromfile="base", tofile="variant")).encode("utf-8")
        if patch != actual or planned != actual or before == after:
            raise ApparatusFailure("actual source delta differs from approved finite hunk")
        base_pin = receipt.source_after if restoring else receipt.source_before
        if not any((p.size, p.digest) == (base_pin.size, base_pin.digest)
                   for p in f.qualification.source_pins):
            raise ApparatusFailure("control base/restored bytes differ from qualified product")
        serving = json.loads(self.pin_bytes(receipt.serving_manifest_pin))
        if serving.get("source_sha256") != receipt.source_after.digest or (
                serving.get("source_size") != receipt.source_after.size):
            raise ApparatusFailure("actual serving artifact is not bound to the source variant")
        self.control_receipt(receipt.act, ("restore-" if restoring else "remove-") + control)
        if receipt.act.original_errors:
            raise ApparatusFailure("finite source/build operation failed")
        self.observed("exact-source-variant", receipt=receipt, restoring=restoring)
        return receipt

    def control_oracle(self, f, control):
        # Returns only after actual product observations; no implementation text
        # equality or error-as-pass substitutes for a discriminating result.
        if control in ("eligibility-check", "absent-row-fallback"):
            a = self.issue(f)
            if control == "eligibility-check":
                self.act(f, "expire_unswept", a["id"])
            else:
                self.act(f, "erase", a["id"], source=False)
            before = self.facts(f)
            self.unavailable(f, a, self.submit(f, a))
            self.need(self.facts(f) == before, "control defeated eligibility/no-recreation")
        elif control == "lineage-phase":
            self.lineage(f, "transaction-exit")
        elif control == "transaction":
            self.same_attempt(f)
        elif control in ("unsafe-refill", "csp"):
            self.correction(f)
        elif control == "csrf":
            a = self.issue(f)
            a = {**a, "token": "forged-fixture-token"}
            before = self.facts(f)
            r = self.submit(f, a, story=ADVERSE, occurred="not-a-date")
            self.need(r.status == 403 and "&lt;script&gt;" not in r.text,
                      "control defeated CSRF/refill protection")
            self.need(self.facts(f) == before, "forged CSRF admitted")
        elif control == "verifier-domain":
            with f.faults.issuer_entropy(secret=VECTOR_SECRET):
                a, b = self.issue(f), self.issue(f)
            self.need(self.row(f, a)["credential_verifier"] != self.row(f, b)["credential_verifier"],
                      "control collapsed same-secret context")
        elif control == "shared-cookie":
            r = self.browser_record(f, "two-first-tabs-reversed-cookie-arrival",
                                    values={"story": STORY})
            self.need(len(set(r.after["attempts"])) == 2 and r.after["protected_receipts"] == 2,
                      "control broke tab capability continuity")
        elif control == "receipt":
            a = self.issue(f)
            self.committed(f, a, self.submit(f, a))
            original = self.outcome(f, a)
            self.act(f, "activate_conservative_posture")
            self.need(self.outcome(f, a)["initial_outcome"] == original["initial_outcome"],
                      "control erased earned receipt under posture failure")
        else:
            raise ApparatusFailure("unknown finite control")

    def test_finite_removal_controls_and_restored_positives(self):
        controls = ("eligibility-check", "absent-row-fallback", "shared-cookie",
                    "verifier-domain", "lineage-phase", "unsafe-refill", "csrf",
                    "csp", "transaction", "receipt")
        names = tuple(x + "-" + phase for x in controls for phase in ("removed", "restored"))
        fixtures = self.schedules("future", names)
        for control, removed, restored in zip(controls, fixtures[::2], fixtures[1::2]):
            with removed.controls.safeguard(control) as mutation:
                receipt = self.variant(removed, mutation.receipt(), control)
                # A setup, native error, timeout or adapter failure is not an
                # intended red. Only the named product assertion qualifies.
                try:
                    self.control_oracle(removed, control)
                except AssertionError as exc:
                    allowed = {
                        "eligibility-check": ("lost authority was not refused", "control defeated eligibility/no-recreation"),
                        "absent-row-fallback": ("lost authority was not refused", "control defeated eligibility/no-recreation"),
                        "shared-cookie": ("control broke tab capability continuity",),
                        "verifier-domain": ("control collapsed same-secret context",),
                        "lineage-phase": ("matched lineage fault was swallowed or quarantined",
                                          "lineage fault altered full queue/report/event/ledger/quarantine"),
                        "unsafe-refill": ("native refill was not escaped",
                                          "authorized form controls were not losslessly refilled"),
                        "csrf": ("control defeated CSRF/refill protection", "forged CSRF admitted"),
                        "csp": ("native CSP contract differs",),
                        "transaction": ("same-attempt contender did not get common outcome",
                                        "admitted producer effects differ"),
                        "receipt": ("control erased earned receipt under posture failure",
                                    "protected committed receipt missing"),
                    }
                    if str(exc) not in allowed[control]:
                        raise
                    self.observed("control-red", control=control, original_assertion=exc,
                                  receipt=receipt)
                else:
                    self.fail("finite removal did not discriminate the named safeguard")
            restored_receipt = self.variant(restored, mutation.restoration_receipt(), control, restoring=True)
            self.control_oracle(restored, control)
            self.observed("restored-positive", control=control, receipt=restored_receipt)

    def test_new_json_representation_and_exact_challenge_denials(self):
        names = ("json-empty-optionals", "json-naive-time", "wrong-attempt",
                 "noncanonical-token", "signed-wrong-generation", "signed-wrong-domain",
                 "foreign-origin", "attacker-tenant-field")
        for f in self.schedules("future", names):
            a = self.issue(f)
            before = self.facts(f)
            if f.schedule.startswith("json"):
                occurred = "" if f.schedule == "json-empty-optionals" else "2026-10-04T00:00:00"
                r = self.submit(f, a, contact="", occurred=occurred, media="application/json",
                                extra={"Accept": "application/json"})
                self.need(r.status == 201, "new JSON representation did not admit")
                self.need(set(r.json()) == {"attempt_id", "initial_disposition", "committed_at",
                                           "initial_report_id", "receipt_path"},
                          "new JSON initial outcome shape differs")
                self.need(r.json()["attempt_id"] == a["id"]
                          and r.json()["receipt_path"] == a["receipt"],
                          "new JSON outcome locator differs")
                row = self.row(f, a)
                issued = datetime.fromisoformat(row["issued_at_canonical"].replace("Z", "+00:00")).astimezone(
                    timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")
                cc = C(f.tenant_id, a["id"], row["key_id"], row["generation_id"],
                       row["issuance_nonce"], issued, STORY, None,
                       "naive" if occurred else None,
                       "2026-10-04T00:00:00.000000" if occurred else None)
                self.need(bytes.fromhex(row["request_commitment"].removeprefix("\\x"))
                          == secret_digest(a["secret"], cc), "new JSON normalization differs")
                self.outcome(f, a, initial="admitted")
                self.need(len(self.facts(f)["spine.reports"]) == 1,
                          "new JSON representation did not have one producer")
            else:
                extra = {}
                if f.schedule == "wrong-attempt":
                    b = self.issue(f)
                    a = {**a, "action": b["action"]}
                    before = self.facts(f)
                elif f.schedule == "noncanonical-token":
                    a = {**a, "token": a["token"] + "="}
                elif f.schedule.startswith("signed-wrong"):
                    payload = json.loads(unb64(a["token"].split(".")[0]))
                    if f.schedule == "signed-wrong-generation":
                        payload[6] = "00000000-0000-4000-8000-000000000099"
                    else:
                        payload[0] = "fd1c-request-v2"
                    signed = b64(E(payload)) + "." + b64(secret_digest(f.signing_keys[payload[5]], payload))
                    a = {**a, "token": signed}
                elif f.schedule == "foreign-origin":
                    extra = {"Origin": "https://other.example.edu"}
                else:
                    extra = {"X-Tenant-ID": "00000000-0000-4000-8000-000000000099",
                             "X-Forwarded-Host": "other.example.edu"}
                r = self.submit(f, a, extra=extra)
                if f.schedule == "attacker-tenant-field":
                    # Untrusted mount headers may be ignored or refused, but
                    # they cannot move the admission into another tenant.
                    self.need(r.status in (303, 403), "mount header disposition differs")
                    rows = f.observer.execute(
                        "SELECT tenant_id FROM spine.member_web_attempts WHERE attempt_id=%s",
                        (a["id"],)).fetchall()
                    self.need(len(rows) == 1 and str(rows[0][0]) == f.tenant_id,
                              "untrusted headers changed campus context")
                    if r.status == 303:
                        self.committed(f, a, r)
                else:
                    self.need(r.status == 403 and self.facts(f) == before,
                              "challenge scope/encoding/origin guard did not refuse atomically")
