"""Small concrete incumbent native-form fixture; source only until dispatched.

Uses prequalified retained bytes. No build, browser, backend, proxy, fallback,
acquisition, old destination adoption or runtime command is provided.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import stat
import threading
import unittest
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from .contracts import ApparatusFailure, CaseFixture, FilePin, Qualification
from .test_fd1c_native import Incumbent

SOCKET_SECONDS = 10
JOIN_SECONDS = 15
LIFETIME_SECONDS = 30
SELECTOR = "Incumbent.test_incumbent_native_form"

# Exact ordinary source and retained buffer pins from the qualified existing
# packet. Runtime physical locations are supplied privately by the operator.
CANDIDATE_INPUTS = {"web/index.html":{"bytes":866,"sha256":"6c87f476222bfc365af4ff32d886e12705241675b12af3e924c0935572780a05"},"web/package-lock.json":{"bytes":97995,"sha256":"b30a76703eeea7bfed2cfbe86d07b469f69c5982fbf2c4df32f0d558372310ad"},"web/package.json":{"bytes":699,"sha256":"76a5b902b93edc8d79981a0d63c3bdd1825615fcf81a8c99b9605206dc5394ca"},"web/src/EmergencyHelp.tsx":{"bytes":765,"sha256":"c24a35f61ae209271f8553e662746f3056b00526a89e5d3161613a82b3d6cdc1"},"web/src/ReportPage.tsx":{"bytes":11110,"sha256":"423ef09ac8d99e0d42172aee2fce7ffd38ccd58a80d74ff37ece641ee8b6cf13"},"web/src/SafetyLine.tsx":{"bytes":5697,"sha256":"fa4a06348e36c03268b0faa41f9b407727ab2b137ab953c43afeff6b43ce8318"},"web/src/console/CaseRoom.tsx":{"bytes":46591,"sha256":"7697c8ae21ca4ea624b26bd5fef21c84942e71b4ee37ac7e3fc72aa4eb57c1d0"},"web/src/console/ConsoleShell.tsx":{"bytes":47919,"sha256":"b75f2ca3972c514a9265f082011d8e38c6b19571526fc44b3c008df2484aa03a"},"web/src/console/Dispatch.tsx":{"bytes":33197,"sha256":"52d40f242383fcd645a706d27f5eed5bb0c2b3f42e0d0f78310962143b3089b9"},"web/src/console/Entry.tsx":{"bytes":2729,"sha256":"3d6124969caea2ed951ce966df71323f2bae71cb124163083219afbf1ce1f8a9"},"web/src/console/Escalations.tsx":{"bytes":24739,"sha256":"46c55d85ae9fb0428b7ec4046a4357631ecede1b0cc1d0df2606cd39980548b8"},"web/src/console/Holds.tsx":{"bytes":33547,"sha256":"1c45f2b2aef2801f6ed9104fcdcfd9751e7ca179f0517888a31f56d6680edc69"},"web/src/console/LateDisposition.tsx":{"bytes":9775,"sha256":"affd9e9ef66d5f48ab3fe6eb91855cecb69f0fc53fc5d1fcedc4b55b08d954c2"},"web/src/console/Ledger.tsx":{"bytes":22907,"sha256":"271e5e27d8ad3fccc97d8d6c9923e7a76994d3e3d6de9435f2016710b3f7cb58"},"web/src/console/Quarantine.tsx":{"bytes":24625,"sha256":"25f0d355fc31cd47f57f92ced385439c24c3e3a399e22f61aeb97faa0ae50df8"},"web/src/console/Storm.tsx":{"bytes":11280,"sha256":"9725f333c8b0accff71accbcaeae3675a446cd80a34ce3554f8cecdc641b0cf9"},"web/src/console/console-shell.css":{"bytes":35787,"sha256":"d3c2ea606d940f111cf94563edaaddb404ea9da97a0303f82a32ea3bfdef5a45"},"web/src/console/console-tokens.css":{"bytes":23350,"sha256":"5f4b51b691b2f91d9e66bbf70ac6df95b8b38d5ee1de0235de13b54622234029"},"web/src/console/lexicon.ts":{"bytes":26277,"sha256":"40a3d53010587aea9e6fc719a028a49dae80726ceee55b36f59814964f112130"},"web/src/console/reason.ts":{"bytes":2526,"sha256":"80ecdabe6461e70fceef5e512f6f96db783285ca43cfa896545dbea83a3b76b9"},"web/src/main.tsx":{"bytes":647,"sha256":"8f20baeda094060fb4b62a0b1274cf4b8f2485f993f8066ccf659486ac314c14"},"web/src/router.tsx":{"bytes":2696,"sha256":"4cc86c86a575f34448858d6d321fbd34d7ae48e0516bae7f3a99641116a97441"},"web/src/tokens.css":{"bytes":2513,"sha256":"4237fd2d04079a9baa447e8efce5d5b346cbd3a00a63276470b9bc072044e0fe"},"web/tsconfig.json":{"bytes":331,"sha256":"71c9558571ac71abb8b6ca7152ad5b5962e39560f53597c4b35d1e2f265e6c57"}}
BUILD_BUFFERS = {".vite/manifest.json":{"bytes":185,"sha256":"5200b87ff1a05abee8be461c6c7c9a387cdeed4d5ead417d75e8b4a3fb4f5f5f"},"assets/index-BdBSVMQ3.js":{"bytes":354308,"sha256":"ca09c0aaa82867610ec7ab945c493ea7b5335f01171b246b7f7ab7529d860545"},"assets/index-Ddrg0xJx.css":{"bytes":16466,"sha256":"d1f989959a2d231a2719509c8bff2a13c5a76201c4917e37405fad48d4d5d7bd"},"index.html":{"bytes":964,"sha256":"ac8a8a3641506cd7e89bcc4227dea2bfc0cd8169039ac770443d510d30245230"}}

@dataclass(frozen=True)
class BaselineConfig:
    candidate_files: dict[str, Path]
    build_files: dict[str, Path]
    attempt_parent: Path
    attempt_name: str
    port: int
    qualification: Qualification

def actual(path, expected):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode):
        raise ApparatusFailure("declared baseline input is not regular")
    raw = path.read_bytes()
    if len(raw) != expected["bytes"] or hashlib.sha256(raw).hexdigest() != expected["sha256"]:
        raise ApparatusFailure("retained baseline input differs")
    return raw

def private_json(path, value):
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")

def run_baseline(config):
    """Return the one selector's truthful disposition and private capture root.

    The operator must first qualify this source, literal configuration, fresh
    destination/listener, exact import closure and execution/capture authority.
    Missing source, setup, bind, readiness and retirement are apparatus errors.
    """
    if set(config.candidate_files) != set(CANDIDATE_INPUTS) or set(config.build_files) != set(BUILD_BUFFERS):
        raise ApparatusFailure("exact baseline input inventory differs")
    for name, pin in CANDIDATE_INPUTS.items():
        actual(config.candidate_files[name], pin)
    buffers = {name: actual(config.build_files[name], pin) for name, pin in BUILD_BUFFERS.items()}
    index = buffers["index.html"]
    if not isinstance(config.port, int) or not 1024 <= config.port <= 65535:
        raise ApparatusFailure("literal qualified baseline port absent")
    if not config.attempt_name or not config.attempt_name.isascii() or (
            not all(c.isalnum() or c in "-_" for c in config.attempt_name)):
        raise ApparatusFailure("exclusive baseline destination name malformed")
    parent = config.attempt_parent.lstat()
    if not stat.S_ISDIR(parent.st_mode) or stat.S_ISLNK(parent.st_mode) or (
            parent.st_uid != os.getuid() or stat.S_IMODE(parent.st_mode) != 0o700):
        raise ApparatusFailure("qualified owned private parent differs")
    q = config.qualification
    if q.mode != "incumbent" or not q.source_pins or not q.admission_pins:
        raise ApparatusFailure("baseline source/once-only authority evidence absent")
    for pin in (*q.source_pins, *q.admission_pins):
        actual(pin.path, {"bytes": pin.size, "sha256": pin.digest})
    attempt = config.attempt_parent / config.attempt_name
    attempt.mkdir(mode=0o700)  # Exclusive creation, never adopt or overwrite.
    records = []
    log_lock = threading.Lock()
    origin = "http://127.0.0.1:" + str(config.port)
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.0"
        def setup(self):
            self.request.settimeout(SOCKET_SECONDS)
            super().setup()
        def log_message(self, *_):
            pass
        def do_GET(self):
            p = urlsplit(self.path)
            good = not p.query and self.headers.get("Host") == "127.0.0.1:" + str(config.port)
            status, body, media = 503, b"Fixture refuses undeclared request\n", "text/plain"
            if good and p.path in ("/", "/emergency-help"):
                status, body, media = 200, index, "text/html; charset=utf-8"
            elif good and p.path[1:] in buffers and p.path.startswith("/assets/"):
                status, body = 200, buffers[p.path[1:]]
                media = "text/javascript" if p.path.endswith(".js") else "text/css"
            with log_lock:
                # No credentials, body or arbitrary query/URL echo.
                records.append({"method": "GET", "declared_path": p.path if good else None,
                                "status": status, "bytes": len(body),
                                "sha256": hashlib.sha256(body).hexdigest()})
            self.send_response(status)
            self.send_header("Content-Type", media)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        def do_POST(self):
            self.send_error(405)
        do_PUT = do_DELETE = do_PATCH = do_POST
    class ExclusiveServer(ThreadingHTTPServer):
        allow_reuse_address = False
        daemon_threads = False
    server, thread, timer = None, None, None
    original, result, cleanup = None, None, None
    try:
        server = ExclusiveServer(("127.0.0.1", config.port), Handler)
        thread = threading.Thread(target=lambda: server.serve_forever(poll_interval=0.05), daemon=True)
        thread.start()
        timer = threading.Timer(LIFETIME_SECONDS, server.shutdown)
        timer.start()
        construction = {"schema": "fd1c-incumbent-construction-v1", "selector": SELECTOR,
                        "source_basis": q.source_basis, "candidate_inputs": CANDIDATE_INPUTS,
                        "build_buffers": BUILD_BUFFERS, "served_index": BUILD_BUFFERS["index.html"],
                        "constructor_completed_utc": datetime.now(timezone.utc).isoformat(),
                        "get_only": True, "backend": False, "proxy": False, "observer": False}
        private_json(attempt / "CONSTRUCTION.json", construction)
        raw = (attempt / "CONSTRUCTION.json").read_bytes()
        pin = FilePin(attempt / "CONSTRUCTION.json", len(raw), hashlib.sha256(raw).hexdigest())
        q = replace(q, construction_pin=pin, completed_utc=datetime.now(timezone.utc),
                    public_origin=origin, server_instance="owned-incumbent-baseline")
        # Incumbent form needs no future API, DB, policy, words or AT apparatus.
        fixture = CaseFixture(
            qualification=q, mode="incumbent", tenant_id="00000000-0000-4000-8000-000000000001",
            origin=origin, ssl_context=None, driver=None, owner=None, observer=None, drainer=None,
            damper=None, creator="fictional-baseline-owner", runtime_role="none", lifecycle=None,
            browser=None, faults=None, controls=None, peer=None, expected_help=(),
            expected_field_messages={}, expected_words_pin=None, expected_profile={},
            signing_keys={}, request_pid=None, legacy_headers={}, mounted_entry="/", schedule="main",
            logs=None, clock_query="", generation_file=Path(), control_hunks={},
            expected_browser_backend="", projection_probe=("", {}),
            incumbent_document_pin=FilePin(config.build_files["index.html"],
                BUILD_BUFFERS["index.html"]["bytes"], BUILD_BUFFERS["index.html"]["sha256"]))
        case = Incumbent("test_incumbent_native_form")
        case.fixtures = {"test_incumbent_native_form": fixture}
        case.evidence = {}
        stream = io.StringIO()
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.TestSuite([case]))
        responses = [phase.values for phase in case.evidence.get(case.id(), []) if phase.phase == "http"]
        private_json(attempt / "HTTP-RESPONSE.json", [{**v, "headers": list(v["headers"]),
                    "body_hex": v["body"].hex(), "body": None} for v in responses])
        private_json(attempt / "TEST.json", {
            "selector": SELECTOR, "testsRun": result.testsRun,
            "failures": [text for _, text in result.failures],
            "errors": [text for _, text in result.errors],
            "stream": stream.getvalue(), "skipped": result.skipped})
        # Any error is apparatus; the one explicit form predicate is the only
        # intended red. A source/custody/readiness failure can never qualify it.
        failure = result.failures[0][1] if len(result.failures) == 1 else ""
        expected_red = "mounted document has no script-independent reporting form"
        disposition = ("apparatus_error" if result.errors or result.testsRun != 1
                       else "behavioral_red" if len(result.failures) == 1 and expected_red in failure
                       else "pass" if result.wasSuccessful() else "failed_unqualified")
    except BaseException as exc:
        original = exc
        disposition = "apparatus_error"
        private_json(attempt / "ORIGINAL-ERROR.json", {
            "type": type(exc).__name__, "message": str(exc)})
    finally:
        if timer is not None:
            timer.cancel()
            if timer.is_alive():
                timer.join(JOIN_SECONDS)
                if timer.is_alive():
                    cleanup = "owned lifetime timer did not terminate"
        if server is not None:
            if thread is not None and thread.is_alive():
                server.shutdown()
            if thread is not None:
                thread.join(JOIN_SECONDS)
                if thread.is_alive():
                    cleanup = "owned server thread did not terminate"
            server.server_close()
        private_json(attempt / "REQUESTS.json", records)
        private_json(attempt / "RESULT.json", {
            "selector": SELECTOR, "disposition": "apparatus_error" if cleanup else disposition,
            "original_error": None if original is None else type(original).__name__,
            "cleanup_error": cleanup, "owned_server_closed": server is not None and cleanup is None,
            "tests_run": 0 if result is None else result.testsRun,
            "original_failures_preserved": True})
    return {"disposition": "apparatus_error" if cleanup else disposition,
            "attempt": attempt, "cleanup_error": cleanup}
