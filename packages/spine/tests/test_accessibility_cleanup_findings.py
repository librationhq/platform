"""The member audit reports completed WCAG findings even when cleanup also fails."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient

from packages.spine.tests import test_accessibility_pages as audit


class CleanupFindings(unittest.TestCase):
    def test_narrow_opt_out_finding_reaches_the_public_member_audit(self):
        # Three common pages share an unnamed button. A separate narrow-only
        # field on the final opt-out page needs its own accessible label.
        forms = dict.fromkeys(
            ("receipt status", "receipt contest accepted", "notice reply form"),
            '<button id="reply" type="button"></button>',
        )
        forms["email opt-out confirmation"] = (
            '<textarea id="reason"></textarea><button>Confirm email opt-out</button>'
        )
        routes = FastAPI()

        @routes.get("/fictional/{state}", response_class=HTMLResponse)
        def fictional_page(state: str):
            return (
                '<!doctype html><html lang="en"><meta charset="utf-8">'
                '<title>Fictional campus</title>'
                '<style>@media(min-width:600px){#reason{display:none}}</style>'
                f'<main><h1>{state}</h1><p>Fictional east ramp</p>'
                f'<form>{forms[state]}</form></main></html>'
            )

        class MemberAudit(audit.ServerAccessibilityPages):
            def collect(self):
                with TestClient(routes) as client:
                    for name in forms:
                        self.capture(name, client.get("/fictional/" + name), 200, "<form>")

        def findings():
            case = MemberAudit("test_member_route_accessibility_in_chromium")
            result = case.run()
            if result.skipped:
                self.skipTest(result.skipped[0][1])
            return "\n".join(f"{test}\n{message}" for test, message in result.failures + result.errors)

        expected = "email opt-out confirmation at 320 violation: label"
        with tempfile.TemporaryDirectory(prefix="member-audit-") as directory:
            with patch.dict(os.environ, {"TMPDIR": directory}):
                control = findings()
                self.assertIn(expected, control)
                self.assertNotIn("at 1280 violation: label", control)
                self.assertFalse(list(Path(directory).glob("libration-wcag-*")))

            # Use the real OS error only on this test's nonempty Chromium
            # directory. The temporary-directory owner removes it afterwards.
            preload = Path(directory) / "busy.mjs"
            preload.write_text(
                "import fs from 'node:fs/promises'\n"
                "import { syncBuiltinESMExports } from 'node:module'\n"
                "import { dirname, basename, resolve } from 'node:path'\n"
                "const remove = fs.rm\n"
                "fs.rm = (path, options) => dirname(resolve(path)) === process.env.TMPDIR\n"
                "  && basename(path).startsWith('libration-wcag-')\n"
                "  ? fs.rmdir(path) : remove(path, options)\n"
                "syncBuiltinESMExports()\n",
                encoding="utf-8",
            )
            with patch.dict(os.environ, {"TMPDIR": directory, "NODE_OPTIONS": f"--import={preload.as_uri()}"}):
                combined = findings()
            self.assertIn("ENOTEMPTY", combined)
            self.assertIn("receipt status at 1280 violation: button-name", combined)
            self.assertIn(expected, combined)
