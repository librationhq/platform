"""The Ask field names the question and describes the existing privacy caution."""
import html
import os
import unittest
from contextlib import nullcontext
from html.parser import HTMLParser
from unittest.mock import patch

from fastapi.testclient import TestClient

from packages.spine import record_requests
from packages.spine.api import app, ask_door, receipt_door


class _Form(HTMLParser):
    def __init__(self):
        super().__init__()
        self.fields = []
        self.ids = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "textarea":
            self.fields.append(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])


class AskCaution(unittest.TestCase):
    def setUp(self):
        tenant = "00000000-0000-4000-8000-000000003671"
        self.enterContext(patch.dict(os.environ, {"SPINE_TENANT_ID": tenant}))
        self.enterContext(patch.object(ask_door, "_conn", return_value=nullcontext()))
        self.enterContext(patch.object(record_requests, "fictional", return_value=True))
        self.client = TestClient(app.app)
        self.addCleanup(self.client.close)

    def assertCaution(self, response):
        for header, value in ask_door.HEADERS.items():
            self.assertEqual(response.headers[header], value)
        page = response.text
        form = _Form()
        form.feed(page)
        form.close()
        self.assertEqual(len(form.fields), 1)
        field = form.fields[0]
        self.assertEqual(field["id"], "words")
        self.assertIn(f'<label for=words>{html.escape(ask_door.ASK_DRAFTS["N-7"])}</label>', page)
        self.assertNotIn("aria-label", field)
        self.assertNotIn("aria-labelledby", field)
        self.assertEqual(field.get("aria-describedby"), "ask-caution")
        self.assertEqual(form.ids.count("ask-caution"), 1)
        caution = "Do not include passwords or ID numbers."
        self.assertEqual(page.count(caution), 1)
        intro = html.escape(ask_door.ASK_DRAFTS["N-6"].removesuffix(caution))
        self.assertIn(f"<p>{intro}<span id=ask-caution>{caution}</span> "
                      f"<small>{receipt_door.NOT_SEATED}</small></p>", page)

    def test_first_visit(self):
        response = self.client.get("/ask")
        self.assertEqual(response.status_code, 200)
        self.assertCaution(response)

    def test_correction_with_and_without_guidance(self):
        question = "Why was the gas leak in Hall C </textarea> & <b> ignored?"
        for words, kept, heading in (
                ("   ", "   ", ask_door.ASK_DRAFTS["N-5"]),
                (question + "\x00", question, receipt_door.DEFLECTION_HEADING)):
            with self.subTest(heading=heading):
                response = self.client.post("/ask", data={"words": words})
                self.assertEqual(response.status_code, 422)
                self.assertIn(f"<h1>{html.escape(heading)}</h1>", response.text)
                self.assertIn(f">{html.escape(kept)}</textarea>", response.text)
                self.assertCaution(response)
