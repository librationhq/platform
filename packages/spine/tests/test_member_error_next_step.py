"""Follow the member error page's report-form link in the supported API-only run."""
import unittest
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from packages.spine.api.app import CONSOLE_DIST, app


class ReportFormLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.href = None
        self.destinations = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href")

    def handle_data(self, data):
        if self.href and data.strip() == "Go to the report form":
            self.destinations.append(self.href)

    def handle_endtag(self, tag):
        if tag == "a":
            self.href = None


class MemberErrorNextStep(unittest.TestCase):
    def test_a_door_without_a_web_build_only_offers_reachable_report_forms(self):
        is_file = Path.is_file

        def without_frontend(path):
            return path != CONSOLE_DIST / "index.html" and is_file(path)

        with patch.object(Path, "is_file", without_frontend), TestClient(app) as client:
            browser = {"Accept": "text/html"}
            missing = client.get("/fictional-missing-page", headers=browser)
            self.assertEqual(missing.status_code, 404)
            self.assertIn('<a href="tel:911">911</a>', missing.text)
            links = ReportFormLinks()
            links.feed(missing.text)
            for target in links.destinations:
                with self.subTest(target=target):
                    form = client.get(target, headers=browser)
                    self.assertEqual(form.status_code, 200,
                                     "The advertised report form leads to another error")
