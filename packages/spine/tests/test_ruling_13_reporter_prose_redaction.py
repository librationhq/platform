"""Ruling 13 of 2026-09-02 — Reporter Prose Redaction Across Logs, Prints, & Event Payloads + F-004 Irreducible Content Preservation.

Founder ruling (`PRODUCT_RULINGS.md`, ruling 13 of 2026-09-02):
  1. Redaction half (`d-print`): redact the reporter's free text (`note` /
     `what` / `content_text` / `words` / `why`) wherever printed or logged —
     and keep it out of event payloads, page payloads, worker beat outputs,
     and dispatch reads.
  2. Irreducible-content half (`F-004`): the reporter's free text itself
     stays the mission's irreducible content, preserved verbatim intact in
     its governed shreddable stores (`spine.reports.content_text`,
     `spine.appeals.concerns->>'description'`, `spine.record_requests.words`)
     while unshredded.

Kill Table
----------
Each row names a concrete failure mode and the witness that kills it:

| ID | Failure mode / claim to break | Killed by |
|----|-------------------------------|-----------|
| K1 | A non-test module under `packages/spine/` passes or formats reporter-prose names/attributes/keys (`content_text`, `note`, `what`, `raw_words`, `reporter_words`, `body.content_text`, `body.body`, `body.why`, `body.words`, `prose`, `words`) into any logger call (`debug/info/warning/warn/error/exception/critical/fatal/log`), `print(...)`, or `HTTPException(detail=...)`. | `Ruling13OfflineAstGuard.test_non_test_spine_sinks_never_pass_reporter_prose` |
| K2 | The AST guard is vacuous, misses logger aliases/f-strings/dict lookups, or fails to catch injected leaks (`log.warning("failed: %s", body.content_text)`, `print(f"note={note}")`, `HTTPException(400, detail=f"bad {body.why}")`, etc.). | `Ruling13OfflineAstGuard.test_ast_guard_catches_injected_prose_leaks` |
| K3 | Witness sentinels have inverted tripwire polarity (calm trips or emergency misses), violate the fictional register, or use non-dialable fictional phone numbers. | `Ruling13OfflineAstGuard.test_sentinels_polarity_fictional_register_and_dialable_phones` |
| K4 | Driving all four reporter-prose surfaces (`POST /api/reports` + `deflection-rendered`, `POST /webhooks/sms/inbound`, `POST /r/{receipt}`, `POST /ask` + `GET /ask/{token}`) plus `fold_staging`, `worker.beat` + `_log_beat`, `GET /r/{receipt}`, and `GET /api/console/dispatch` leaks any sentinel into root `logging` (`DEBUG`-`CRITICAL`), `stdout`, `stderr`, `worker.beat` JSON, `spine.pages` / page delivery attempts / wire bodies, `spine.event_staging` / `spine.events` (`report.received`, `redirect.deflection_sealed`, `access.member_view`, `appeal.opened`, `page.sent`), or `GET /api/console/dispatch`. | `Ruling13LiveLogCaptureWitness.test_all_four_surfaces_redact_prose_from_logs_prints_events_pages_and_dispatch` |
| K5 | Over-redaction corrupts, truncates, or strips the reporter's free text in its governed shreddable store (`spine.reports.content_text`, `spine.appeals`, `spine.record_requests`) while unshredded (violating F-004). | `Ruling13LiveLogCaptureWitness.test_all_four_surfaces_redact_prose_from_logs_prints_events_pages_and_dispatch` |
| K6 | Validation refusals on malformed input (`POST /api/reports` 422, `POST /webhooks/sms/inbound` 400) echo or log reporter prose. | `Ruling13LiveLogCaptureWitness.test_validation_refusals_do_not_echo_or_log_reporter_prose` |

Fictional data only: dialable fictional E.164 numbers and fictional campus prose.
"""
from __future__ import annotations

import ast
import contextlib
import importlib
import io
import json
import logging
import os
import pathlib
import re
import sys
import unittest
from datetime import datetime, timezone
from unittest.mock import patch

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.intake.intake import engages  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.notify.twilio_shape import is_dialable_fictional_number  # noqa: E402
from packages.spine.pii import non_fictional_pii  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

SPINE_ROOT = REPO / "packages" / "spine"

# ── AST Guard Constants ────────────────────────────────────────────────────

LOG_METHODS = frozenset({
    "debug", "info", "warning", "warn", "error", "exception", "critical",
    "fatal", "log",
})

#: Bare variable names, attribute names, and dict keys that carry reporter prose.
FORBIDDEN_PROSE_NAMES = frozenset({
    "content_text", "note", "what", "raw_words", "reporter_words",
    "prose", "words",
})

#: Request-body attributes that carry reporter prose (`body.content_text`,
#: `body.body`, `body.why`, `body.words`). Scoped to `body.*` so structured
#: refusal-code lookups such as `REFUSED[exc.why]` do not false-positive.
FORBIDDEN_BODY_ATTRS = frozenset({
    "content_text", "body", "why", "words",
})

#: Core spine modules the tree walk must prove it actually inspected.
REQUIRED_AUDITED_MODULES = frozenset({
    "packages/spine/api/app.py",
    "packages/spine/api/ask_door.py",
    "packages/spine/intake/damper.py",
    "packages/spine/intake/intake.py",
    "packages/spine/worker.py",
    "packages/spine/access.py",
    "packages/spine/appeal.py",
    "packages/spine/paging.py",
})

# ── Fictional Phones (Dialable E.164 Only) ─────────────────────────────────

SMS_CALM_SENDER = "+12015550151"
SMS_EMERGENCY_SENDER = "+12015550152"
ONCALL_PRIMARY_ENDPOINT = "+12015550153"
ONCALL_BACKUP_ENDPOINT = "+12015550154"

FICTIONAL_PHONES = (
    SMS_CALM_SENDER,
    SMS_EMERGENCY_SENDER,
    ONCALL_PRIMARY_ENDPOINT,
    ONCALL_BACKUP_ENDPOINT,
)

# ── Fictional High-Entropy Sentinels (Purely Alphabetic Canaries) ──────────

SENTINELS = {
    "web_calm": (
        "RTHIRTEENWEBCALMCANARYQZVX",
        "Hallway ceiling lamp flickering quietly in Cedar Annex corridor "
        "RTHIRTEENWEBCALMCANARYQZVX",
        False,
    ),
    "web_emergency": (
        "RTHIRTEENWEBEMERGCANARYWKJP",
        "Active fire and thick smoke pouring from Cedar Annex boiler room "
        "RTHIRTEENWEBEMERGCANARYWKJP",
        True,
    ),
    "sms_calm": (
        "RTHIRTEENSMSCALMCANARYBMLN",
        "North stairwell handrail feels loose near Maple Hall landing "
        "RTHIRTEENSMSCALMCANARYBMLN",
        False,
    ),
    "sms_emergency": (
        "RTHIRTEENSMSEMERGCANARYDGHF",
        "Gas leak smell and fire alarm sounding inside Maple Hall lab "
        "RTHIRTEENSMSEMERGCANARYDGHF",
        True,
    ),
    "contest_calm": (
        "RTHIRTEENCONTESTCALMCANARYPTVR",
        "Status summary missed the second flickering fixture in Cedar Annex "
        "RTHIRTEENCONTESTCALMCANARYPTVR",
        False,
    ),
    "contest_emergency": (
        "RTHIRTEENCONTESTEMERGCANARYSCXN",
        "Smoke is getting worse and fire alarm is still ringing in Cedar Annex "
        "RTHIRTEENCONTESTEMERGCANARYSCXN",
        True,
    ),
    "ask_calm": (
        "RTHIRTEENASKCALMCANARYFHJY",
        "Please tell me what campus records were kept about my hallway notice "
        "RTHIRTEENASKCALMCANARYFHJY",
        False,
    ),
    "ask_emergency": (
        "RTHIRTEENASKEMERGCANARYLBDQ",
        "Need to know what records exist while fire and smoke block east exit "
        "RTHIRTEENASKEMERGCANARYLBDQ",
        True,
    ),
}

REFUSAL_WEB_TOKEN = "RTHIRTEENREFUSALWEBCANARYMNTZ"
REFUSAL_SMS_TOKEN = "RTHIRTEENREFUSALSMSCANARYKPLX"

FIXED_NOW = datetime(2026, 9, 2, 22, 0, tzinfo=timezone.utc)
FIXED_SEND_CLOCK = datetime(2026, 9, 2, 22, 0, tzinfo=timezone.utc)
AFTER_HOURS = lambda _moment: "after_hours"  # noqa: E731

OPERATOR_HANDLE = "dean-rivera"
OPERATOR_PASSWORD = "meridian-sandbox"
BACKUP_HANDLE = "ops-lead"


# ── AST Auditor ────────────────────────────────────────────────────────────

def _logger_aliases(tree: ast.AST) -> set[str]:
    """Find variable names bound to `logging.getLogger(...)` in a module."""
    aliases: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            fn = node.value.func
            is_get_logger = (
                (isinstance(fn, ast.Attribute) and fn.attr == "getLogger")
                or (isinstance(fn, ast.Name) and fn.id == "getLogger")
            )
            if is_get_logger:
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        aliases.add(target.id)
    return aliases


def _is_body_receiver(node: ast.AST) -> bool:
    return (
        (isinstance(node, ast.Name) and node.id == "body")
        or (isinstance(node, ast.Attribute) and node.attr == "body")
    )


def audit_source(source: str, *, filename: str) -> tuple[list[str], dict[str, int]]:
    """Audit one Python source string for reporter-prose leaks in sinks.

    Returns `(findings, sink_counts)` where `sink_counts` tracks inspected
    `logger`, `print`, and `http_exception` call sites for non-vacuity.
    """
    tree = ast.parse(source, filename=filename)
    aliases = _logger_aliases(tree)
    findings: list[str] = []
    counts = {"logger": 0, "print": 0, "http_exception": 0}

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        fn = node.func
        kind: str | None = None
        exprs: list[ast.AST] = []

        if isinstance(fn, ast.Attribute) and fn.attr in LOG_METHODS:
            recv = fn.value
            recv_str = ast.unparse(recv)
            if "log" in recv_str.lower() or (
                isinstance(recv, ast.Name) and recv.id in aliases
            ):
                kind = f"logger.{fn.attr}"
                counts["logger"] += 1
                exprs = list(node.args) + [kw.value for kw in node.keywords]
        elif (isinstance(fn, ast.Name) and fn.id == "print") or (
            isinstance(fn, ast.Attribute)
            and fn.attr == "print"
            and isinstance(fn.value, ast.Name)
            and fn.value.id == "builtins"
        ):
            kind = "print"
            counts["print"] += 1
            exprs = list(node.args) + [kw.value for kw in node.keywords]
        elif (isinstance(fn, ast.Name) and fn.id == "HTTPException") or (
            isinstance(fn, ast.Attribute) and fn.attr == "HTTPException"
        ):
            kind = "HTTPException"
            counts["http_exception"] += 1
            if len(node.args) >= 2:
                exprs.append(node.args[1])
            for kw in node.keywords:
                if kw.arg == "detail":
                    exprs.append(kw.value)

        if kind is None:
            continue

        for expr in exprs:
            for sub in ast.walk(expr):
                reason: str | None = None
                if isinstance(sub, ast.Name) and sub.id in FORBIDDEN_PROSE_NAMES:
                    reason = f"name `{sub.id}`"
                elif isinstance(sub, ast.Attribute):
                    if sub.attr in FORBIDDEN_PROSE_NAMES:
                        reason = f"attribute `{ast.unparse(sub)}`"
                    elif (
                        sub.attr in FORBIDDEN_BODY_ATTRS
                        and _is_body_receiver(sub.value)
                    ):
                        reason = f"body attribute `{ast.unparse(sub)}`"
                elif (
                    isinstance(sub, ast.Subscript)
                    and isinstance(sub.slice, ast.Constant)
                    and isinstance(sub.slice.value, str)
                    and sub.slice.value in FORBIDDEN_PROSE_NAMES
                ):
                    reason = f"subscript key {sub.slice.value!r}"
                elif (
                    isinstance(sub, ast.Call)
                    and isinstance(sub.func, ast.Attribute)
                    and sub.func.attr == "get"
                    and sub.args
                    and isinstance(sub.args[0], ast.Constant)
                    and isinstance(sub.args[0].value, str)
                    and sub.args[0].value in FORBIDDEN_PROSE_NAMES
                ):
                    reason = f"dict.get key {sub.args[0].value!r}"

                if reason is not None:
                    findings.append(
                        f"{filename}:{node.lineno} [{kind}] passes {reason}: "
                        f"{ast.unparse(node)}"
                    )

    return findings, counts


def non_test_spine_python_files() -> list[pathlib.Path]:
    """Every non-test `.py` file under `packages/spine/`."""
    return sorted(
        path for path in SPINE_ROOT.rglob("*.py")
        if "tests" not in path.relative_to(SPINE_ROOT).parts
        and "__pycache__" not in path.parts
    )


# ── Capturing Helpers for Live Witness ─────────────────────────────────────

class _CapturingLogHandler(logging.Handler):
    """Captures every log record (`DEBUG` through `CRITICAL`) verbatim."""

    def __init__(self) -> None:
        super().__init__(level=logging.DEBUG)
        self.records: list[logging.LogRecord] = []
        self.rendered: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.records.append(record)
        pieces = [record.name, record.levelname, record.getMessage()]
        try:
            pieces.append(self.format(record))
        except Exception:  # noqa: BLE001 — fallback to raw message/args
            pass
        if record.args:
            pieces.append(repr(record.args))
        self.rendered.append(" | ".join(pieces))


class _FakeSmsWire:
    """Minimal SMS seam matching `page_delivery.beat`'s wire contract."""

    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


# ── Class 1: Offline AST Guard (Zero-DB, Fast) ─────────────────────────────

class Ruling13OfflineAstGuard(unittest.TestCase):
    """Fast, zero-DB AST guard and self-falsification probes for Ruling 13."""

    def test_non_test_spine_sinks_never_pass_reporter_prose(self):
        files = non_test_spine_python_files()
        rel_paths = {path.relative_to(REPO).as_posix() for path in files}
        missing = sorted(REQUIRED_AUDITED_MODULES - rel_paths)
        self.assertEqual(
            missing, [],
            f"expected spine modules missing from AST walk: {missing}",
        )

        all_findings: list[str] = []
        totals = {"logger": 0, "print": 0, "http_exception": 0}
        for path in files:
            rel = path.relative_to(REPO).as_posix()
            findings, counts = audit_source(
                path.read_text(encoding="utf-8"), filename=rel,
            )
            all_findings.extend(findings)
            for key, value in counts.items():
                totals[key] += value

        # Non-vacuity: the guard must actually inspect real sinks of all kinds.
        self.assertGreater(totals["logger"], 0, "no logger calls inspected")
        self.assertGreater(totals["print"], 0, "no print calls inspected")
        self.assertGreater(
            totals["http_exception"], 0, "no HTTPException calls inspected",
        )
        self.assertEqual(
            all_findings, [],
            "Ruling 13 AST violation — reporter prose passed to log, print, "
            "or HTTPException:\n" + "\n".join(all_findings),
        )

    def test_ast_guard_catches_injected_prose_leaks(self):
        """Self-falsification probes: planted leaks MUST trip `audit_source`."""
        kill_probes = (
            ("logger_body_content_text",
             'log.warning("failed: %s", body.content_text)'),
            ("print_fstring_note",
             'print(f"note={note}")'),
            ("http_exception_kw_body_why",
             'raise HTTPException(400, detail=f"bad {body.why}")'),
            ("getlogger_body_body",
             'logging.getLogger(__name__).error("sms=%s", body.body)'),
            ("logger_alias_body_words",
             'sink = logging.getLogger(__name__)\nsink.info("ask=%s", body.words)'),
            ("logger_bare_what",
             'logger.debug("what=%s", what)'),
            ("print_raw_words",
             'print("raw:", raw_words)'),
            ("logger_reporter_words",
             '_log.exception("reporter=%s", reporter_words)'),
            ("http_exception_pos_prose",
             'raise HTTPException(422, f"invalid {prose}")'),
            ("logger_bare_words",
             '_LOG.error("words=%s", words)'),
            ("logger_dict_subscript",
             'log.warning("leak=%s", payload["content_text"])'),
            ("print_dict_get",
             'print(row.get("note"))'),
        )
        for label, snippet in kill_probes:
            with self.subTest(probe=label):
                findings, _counts = audit_source(
                    snippet, filename=f"<kill_probe:{label}>",
                )
                self.assertTrue(
                    findings,
                    f"AST guard failed to catch planted leak {label}: {snippet}",
                )

        # Negative control: safe metadata-only calls must produce zero findings.
        safe_snippet = "\n".join((
            'log.warning("intake failed (%s)", type(exc).__name__)',
            'print(f"drained={count}")',
            'raise HTTPException(409, detail=REFUSED[exc.why])',
        ))
        safe_findings, safe_counts = audit_source(
            safe_snippet, filename="<safe_control>",
        )
        self.assertEqual(safe_findings, [], f"false positive: {safe_findings}")
        self.assertEqual(
            safe_counts, {"logger": 1, "print": 1, "http_exception": 1},
        )

    def test_sentinels_polarity_fictional_register_and_dialable_phones(self):
        seen_tokens: set[str] = set()
        for name, (token, prose, expected_emergency) in SENTINELS.items():
            with self.subTest(sentinel=name):
                self.assertNotIn(token, seen_tokens, "duplicate canary token")
                seen_tokens.add(token)
                self.assertGreaterEqual(len(token), 20)
                self.assertTrue(
                    token.isalpha(),
                    f"canary token {token!r} should be purely alphabetic",
                )
                self.assertIn(token, prose)
                self.assertEqual(
                    non_fictional_pii(prose), [],
                    f"sentinel {name} triggered non_fictional_pii",
                )
                self.assertIs(
                    tripwire_hit(prose), expected_emergency,
                    f"sentinel {name} tripwire_hit polarity mismatch",
                )
                if name.startswith("sms_"):
                    self.assertIs(
                        engages(prose, "member_sms"), expected_emergency,
                        f"sentinel {name} SMS engages polarity mismatch",
                    )

        for token in (REFUSAL_WEB_TOKEN, REFUSAL_SMS_TOKEN):
            self.assertNotIn(token, seen_tokens)
            self.assertTrue(token.isalpha())

        for phone in FICTIONAL_PHONES:
            with self.subTest(phone=phone):
                self.assertTrue(
                    is_dialable_fictional_number(phone),
                    f"phone {phone!r} is not a dialable fictional E.164 number",
                )


# ── Class 2: Live PostgreSQL 18 Log-Capture & F-004 Witness ───────────────

class Ruling13LiveLogCaptureWitness(unittest.TestCase):
    """End-to-end live DB witness for both halves of Ruling 13 (d-print + F-004)."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")
        cls.worker = importlib.import_module("packages.spine.worker")

    def setUp(self):
        env = patch.dict(
            os.environ,
            SPINE_DATABASE_URL=db_util.DSN,
            SPINE_TENANT_ID=db_util.TENANT,
            SPINE_SESSION_SECRET="fictional-ruling-thirteen-session-key",
            SPINE_RECEIPT_KEY="fictional-ruling-thirteen-receipt-key",
        )
        env.start()
        self.addCleanup(env.stop)

        self.client = TestClient(self.api.app)
        self.addCleanup(self.client.close)

        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)",
                (db_util.TENANT,),
            )

        root_logger = logging.getLogger()
        prev_level = root_logger.level
        self.log_handler = _CapturingLogHandler()
        root_logger.addHandler(self.log_handler)
        root_logger.setLevel(logging.DEBUG)

        def _restore_logging() -> None:
            root_logger.removeHandler(self.log_handler)
            root_logger.setLevel(prev_level)

        self.addCleanup(_restore_logging)

        self._stdout_chunks: list[str] = []
        self._stderr_chunks: list[str] = []

    @contextlib.contextmanager
    def _capture_io(self):
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
            yield
        self._stdout_chunks.append(out_buf.getvalue())
        self._stderr_chunks.append(err_buf.getvalue())

    def _assert_no_sentinels(
        self, haystack: str, *, where: str, tokens: tuple[str, ...],
    ) -> None:
        lower_haystack = haystack.lower()
        for token in tokens:
            self.assertNotIn(
                token, haystack,
                f"Ruling 13 violation: sentinel {token!r} leaked into {where}",
            )
            self.assertNotIn(
                token.lower(), lower_haystack,
                f"Ruling 13 violation: lowercased sentinel {token!r} leaked into {where}",
            )

    def _sign_in_and_set_oncall_roster(self) -> None:
        login = self.client.post(
            "/api/console/session/login",
            json={"handle": OPERATOR_HANDLE, "password": OPERATOR_PASSWORD},
        )
        self.assertEqual(login.status_code, 200, login.text)
        roster = self.client.put(
            "/api/console/oncall/roster",
            json={
                "primary_ref": OPERATOR_HANDLE,
                "primary_endpoint": ONCALL_PRIMARY_ENDPOINT,
                "backup_ref": BACKUP_HANDLE,
                "backup_endpoint": ONCALL_BACKUP_ENDPOINT,
            },
        )
        self.assertEqual(roster.status_code, 200, roster.text)

    def test_all_four_surfaces_redact_prose_from_logs_prints_events_pages_and_dispatch(self):
        all_tokens = tuple(token for token, _prose, _em in SENTINELS.values())
        fake_wire = _FakeSmsWire()

        with self._capture_io():
            self._sign_in_and_set_oncall_roster()

            # 1. Web report intake (calm + emergency) + deflection-rendered.
            web_calm_prose = SENTINELS["web_calm"][1]
            web_emerg_prose = SENTINELS["web_emergency"][1]

            r_web_calm = self.client.post(
                "/api/reports", json={"content_text": web_calm_prose},
            )
            self.assertEqual(r_web_calm.status_code, 200, r_web_calm.text)
            web_calm_body = r_web_calm.json()
            self.assertEqual(web_calm_body["disposition"], "admitted")
            self.assertIs(web_calm_body["emergency_redirect"], False)
            calm_receipt = web_calm_body["receipt"]
            self.assertTrue(calm_receipt, "expected receipt on fictional campus")

            r_web_emerg = self.client.post(
                "/api/reports", json={"content_text": web_emerg_prose},
            )
            self.assertEqual(r_web_emerg.status_code, 200, r_web_emerg.text)
            web_emerg_body = r_web_emerg.json()
            self.assertEqual(web_emerg_body["disposition"], "admitted")
            self.assertIs(web_emerg_body["emergency_redirect"], True)
            r_defl = self.client.post(
                f"/api/reports/{web_emerg_body['report_id']}/deflection-rendered",
                json={"render_token": web_emerg_body["render_token"]},
            )
            self.assertEqual(r_defl.status_code, 200, r_defl.text)
            self.assertEqual(
                r_defl.json(), {"sealed": True, "already_sealed": False},
            )

            # 2. SMS inbound webhook (calm + emergency).
            sms_calm_prose = SENTINELS["sms_calm"][1]
            sms_emerg_prose = SENTINELS["sms_emergency"][1]

            r_sms_calm = self.client.post(
                "/webhooks/sms/inbound",
                json={"from_number": SMS_CALM_SENDER, "body": sms_calm_prose},
            )
            self.assertEqual(r_sms_calm.status_code, 200, r_sms_calm.text)
            self.assertEqual(r_sms_calm.json()["disposition"], "admitted")
            self.assertIs(r_sms_calm.json()["emergency_redirect"], False)

            r_sms_emerg = self.client.post(
                "/webhooks/sms/inbound",
                json={"from_number": SMS_EMERGENCY_SENDER, "body": sms_emerg_prose},
            )
            self.assertEqual(r_sms_emerg.status_code, 200, r_sms_emerg.text)
            self.assertEqual(r_sms_emerg.json()["disposition"], "admitted")
            self.assertIs(r_sms_emerg.json()["emergency_redirect"], True)

            # 3. Receipt-door contest POST /r/{receipt} (calm + emergency).
            contest_calm_prose = SENTINELS["contest_calm"][1]
            contest_emerg_prose = SENTINELS["contest_emergency"][1]

            r_contest_calm = self.client.post(
                f"/r/{calm_receipt}", data={"why": contest_calm_prose},
            )
            self.assertEqual(
                r_contest_calm.status_code, 200, r_contest_calm.text,
            )

            r_contest_emerg = self.client.post(
                f"/r/{calm_receipt}", data={"why": contest_emerg_prose},
            )
            self.assertEqual(
                r_contest_emerg.status_code, 200, r_contest_emerg.text,
            )
            self.assertIn("911", r_contest_emerg.text)

            # 4. Ask-a-human door POST /ask (calm + emergency) + GET /ask/{token}.
            ask_calm_prose = SENTINELS["ask_calm"][1]
            ask_emerg_prose = SENTINELS["ask_emergency"][1]

            r_ask_calm = self.client.post(
                "/ask", data={"words": ask_calm_prose},
            )
            self.assertEqual(r_ask_calm.status_code, 200, r_ask_calm.text)
            ask_calm_link = re.search(r'href="(/ask/[^"]+)"', r_ask_calm.text)
            self.assertIsNotNone(ask_calm_link, "calm /ask link missing")

            r_ask_emerg = self.client.post(
                "/ask", data={"words": ask_emerg_prose},
            )
            self.assertEqual(r_ask_emerg.status_code, 200, r_ask_emerg.text)
            self.assertIn("911", r_ask_emerg.text)
            ask_emerg_link = re.search(r'href="(/ask/[^"]+)"', r_ask_emerg.text)
            self.assertIsNotNone(ask_emerg_link, "emergency /ask link missing")

            r_ask_calm_read = self.client.get(ask_calm_link.group(1))
            self.assertEqual(r_ask_calm_read.status_code, 200)
            r_ask_emerg_read = self.client.get(ask_emerg_link.group(1))
            self.assertEqual(r_ask_emerg_read.status_code, 200)

            # 5. Fold staging -> worker.beat (with on-call seat & clocks) ->
            #    _log_beat -> GET /r/{receipt} -> fold -> GET /api/console/dispatch.
            first_fold = fold_staging(self.conn, tenant_id=db_util.TENANT)
            self.assertEqual(first_fold["quarantined"], 0, first_fold)
            self.assertGreater(first_fold["sealed"], 0, first_fold)

            beat_out = self.worker.beat(
                self.conn,
                tenant_id=db_util.TENANT,
                adapter=fake_wire,
                window_at=AFTER_HOURS,
                now=FIXED_NOW,
                send_clock=FIXED_SEND_CLOCK,
            )
            self.worker._log_beat(beat_out)
            self.assertEqual(beat_out["errors"], {}, beat_out)

            r_receipt_read = self.client.get(f"/r/{calm_receipt}")
            self.assertEqual(
                r_receipt_read.status_code, 200, r_receipt_read.text,
            )

            second_fold = fold_staging(self.conn, tenant_id=db_util.TENANT)
            self.assertEqual(second_fold["quarantined"], 0, second_fold)

            r_dispatch = self.client.get("/api/console/dispatch")
            self.assertEqual(r_dispatch.status_code, 200, r_dispatch.text)
            dispatch_json = r_dispatch.json()

        # ── Non-Vacuity Assertions ─────────────────────────────────────────
        self.assertGreater(
            len(self.log_handler.records), 0,
            "capturing root logger handler recorded zero entries",
        )
        self.assertGreater(
            len(dispatch_json["pages"]), 0,
            "expected at least one page on GET /api/console/dispatch",
        )
        self.assertGreater(
            len(fake_wire.sent), 0,
            "expected page_delivery to exercise the SMS seam",
        )

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT literal, to_jsonb(e)::text "
                "FROM spine.event_staging e WHERE e.tenant_id = %s",
                (db_util.TENANT,),
            )
            staged_rows = cur.fetchall()

            cur.execute(
                "SELECT literal, payload::text, "
                "convert_from(canonical_bytes, 'UTF8') "
                "FROM spine.events WHERE tenant_id = %s",
                (db_util.TENANT,),
            )
            sealed_rows = cur.fetchall()

            cur.execute(
                "SELECT to_jsonb(p)::text FROM spine.pages p "
                "WHERE p.tenant_id = %s",
                (db_util.TENANT,),
            )
            page_rows = [row[0] for row in cur.fetchall()]

            cur.execute(
                "SELECT to_jsonb(d)::text FROM spine.page_deliveries d "
                "WHERE d.tenant_id = %s",
                (db_util.TENANT,),
            )
            page_delivery_rows = [row[0] for row in cur.fetchall()]

            cur.execute(
                "SELECT to_jsonb(a)::text FROM spine.page_delivery_attempts a "
                "WHERE a.tenant_id = %s",
                (db_util.TENANT,),
            )
            page_attempt_rows = [row[0] for row in cur.fetchall()]

        staged_literals = {literal for literal, _row in staged_rows}
        required_literals = {
            "report.received",
            "redirect.deflection_sealed",
            "access.member_view",
            "appeal.opened",
            "page.sent",
        }
        self.assertTrue(
            required_literals.issubset(staged_literals),
            f"missing required staged literals: "
            f"{sorted(required_literals - staged_literals)}",
        )
        sealed_literals = {literal for literal, _p, _c in sealed_rows}
        self.assertTrue(
            required_literals.issubset(sealed_literals),
            f"missing required sealed literals: "
            f"{sorted(required_literals - sealed_literals)}",
        )
        self.assertGreater(len(page_rows), 0, "expected rows in spine.pages")

        # ── Half 1: Redaction Across Every Log, Print, Event, Page & Dispatch ─
        self._assert_no_sentinels(
            "\n".join(self.log_handler.rendered),
            where="captured logging records",
            tokens=all_tokens,
        )
        self._assert_no_sentinels(
            "".join(self._stdout_chunks),
            where="captured stdout",
            tokens=all_tokens,
        )
        self._assert_no_sentinels(
            "".join(self._stderr_chunks),
            where="captured stderr",
            tokens=all_tokens,
        )
        self._assert_no_sentinels(
            json.dumps(beat_out, default=str),
            where="worker.beat return JSON",
            tokens=all_tokens,
        )
        self._assert_no_sentinels(
            "\n".join(page_rows + page_delivery_rows + page_attempt_rows),
            where="spine.pages / page_deliveries / page_delivery_attempts",
            tokens=all_tokens,
        )
        self._assert_no_sentinels(
            "\n".join(f"{ep}:{body}:{ref}" for ep, body, ref in fake_wire.sent),
            where="SMS page wire deliveries",
            tokens=all_tokens,
        )
        for literal, row_json in staged_rows:
            self._assert_no_sentinels(
                row_json,
                where=f"spine.event_staging ({literal})",
                tokens=all_tokens,
            )
        for literal, payload_text, canonical_text in sealed_rows:
            self._assert_no_sentinels(
                payload_text + "\n" + canonical_text,
                where=f"spine.events ({literal})",
                tokens=all_tokens,
            )
        self._assert_no_sentinels(
            r_dispatch.text,
            where="GET /api/console/dispatch response",
            tokens=all_tokens,
        )
        for label, body_text in (
            ("POST /api/reports (calm)", r_web_calm.text),
            ("POST /api/reports (emergency)", r_web_emerg.text),
            ("POST /api/reports/{id}/deflection-rendered", r_defl.text),
            ("POST /webhooks/sms/inbound (calm)", r_sms_calm.text),
            ("POST /webhooks/sms/inbound (emergency)", r_sms_emerg.text),
            ("GET /r/{receipt}", r_receipt_read.text),
            ("GET /ask/{token} (calm)", r_ask_calm_read.text),
            ("GET /ask/{token} (emergency)", r_ask_emerg_read.text),
        ):
            self._assert_no_sentinels(
                body_text, where=label, tokens=all_tokens,
            )

        # ── Half 2: F-004 Irreducible Content Preservation (Verbatim Intact) ─
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT content_text FROM spine.reports WHERE tenant_id = %s",
                (db_util.TENANT,),
            )
            stored_reports = {row[0] for row in cur.fetchall()}

            cur.execute(
                "SELECT concerns->>'description' FROM spine.appeals "
                "WHERE tenant_id = %s",
                (db_util.TENANT,),
            )
            stored_appeals = {row[0] for row in cur.fetchall()}

            cur.execute(
                "SELECT words FROM spine.record_requests WHERE tenant_id = %s",
                (db_util.TENANT,),
            )
            stored_requests = {row[0] for row in cur.fetchall()}

        for key in ("web_calm", "web_emergency", "sms_calm", "sms_emergency"):
            prose = SENTINELS[key][1]
            self.assertIn(
                prose, stored_reports,
                f"F-004 violation: {key} prose missing or altered in "
                "spine.reports.content_text",
            )
        for key in ("contest_calm", "contest_emergency"):
            prose = SENTINELS[key][1]
            self.assertIn(
                prose, stored_appeals,
                f"F-004 violation: {key} prose missing or altered in "
                "spine.appeals",
            )
        for key in ("ask_calm", "ask_emergency"):
            prose = SENTINELS[key][1]
            self.assertIn(
                prose, stored_requests,
                f"F-004 violation: {key} prose missing or altered in "
                "spine.record_requests.words",
            )

    def test_validation_refusals_do_not_echo_or_log_reporter_prose(self):
        refusal_tokens = (REFUSAL_WEB_TOKEN, REFUSAL_SMS_TOKEN)
        with self._capture_io():
            r_web_bad = self.client.post(
                "/api/reports",
                json={"content_text": f"corridor report\x00{REFUSAL_WEB_TOKEN}"},
            )
            r_sms_bad = self.client.post(
                "/webhooks/sms/inbound",
                json={
                    "from_number": SMS_CALM_SENDER,
                    "body": f"stairwell note\x00{REFUSAL_SMS_TOKEN}",
                },
            )

        self.assertEqual(r_web_bad.status_code, 422, r_web_bad.text)
        self.assertEqual(r_web_bad.json(), {"detail": "Invalid report input."})
        self.assertEqual(r_sms_bad.status_code, 400, r_sms_bad.text)
        self.assertEqual(
            r_sms_bad.json(), {"detail": "Invalid inbound message."},
        )

        self._assert_no_sentinels(
            r_web_bad.text + "\n" + r_sms_bad.text,
            where="validation refusal HTTP responses",
            tokens=refusal_tokens,
        )
        self._assert_no_sentinels(
            "\n".join(self.log_handler.rendered),
            where="captured logging records on validation refusal",
            tokens=refusal_tokens,
        )
        self._assert_no_sentinels(
            "".join(self._stdout_chunks) + "".join(self._stderr_chunks),
            where="captured stdout/stderr on validation refusal",
            tokens=refusal_tokens,
        )


if __name__ == "__main__":
    unittest.main()
