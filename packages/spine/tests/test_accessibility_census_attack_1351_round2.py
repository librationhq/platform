"""Attack on #1351 at fe5b5428 (round 2): one BLOCKING finding on Python 3.12, one OPEN finding on both.

1. BLOCKING (Python 3.12). A query parameter with a length or number limit (`Query("ok", max_length=30)`,
   `Query(1, gt=0)`) makes FastAPI attach an `annotated_types` constraint: a frozen dataclass built with
   `slots=True`. On 3.12 the `__setattr__` that `dataclasses` writes for it keeps, in its `cls` cell, the class as it
   was BEFORE `slots=True` rebuilt it. The census accepts a synthesized dataclass method only when that cell holds the
   owner class itself (`_is_genuine_dataclass_synth`), so on 3.12 it reads the method as uninspectable, fails closed,
   and reports a plain JSON route as an unlisted HTML route. On 3.14 the cell is `__class__` and holds the rebuilt
   class. Round 17 cured this family for `__repr__` only; the change's own
   `test_round15_noncallable_annotated_metadata_and_typeddict_namedtuple_fields` fails on 3.12 for this reason.
   `OrdinaryJsonRoutesOnEveryInterpreter` passes on 3.14 and fails on 3.12.

2. OPEN (both interpreters). The census tells a page from data by media type: `text/html`,
   `application/xhtml+xml`, and any `text/*` or `*/*`. A browser renders an XML document whose root is in the XHTML
   namespace as a page, forms and all, whether it is sent as `application/xml` or inside an `image/svg+xml`
   document's `foreignObject`. Both pass the census unseen. It does not block: no route sends XML or SVG today. The
   two census tests are marked; the ordinary test beside them proves each page is served, so the marks cover the
   census and nothing else.

Fictional data only.
"""
import unittest
from unittest.mock import patch

from fastapi import FastAPI, Query
from fastapi.responses import Response
from fastapi.testclient import TestClient

from packages.spine.tests import test_accessibility_route_census as census

CENSUS = "test_live_app_route_census_passes_in_current_checkout_state"

WORDS_PATH = "/api/fictional-words"


def campus_app(register=None):
    app = FastAPI(openapi_url=None)
    app.router.routes.extend(census.campus_routes())
    if register is not None:
        register(app)
    return app


def with_a_length_limit(app):
    @app.post(WORDS_PATH)
    def words(q: str = Query("ok", max_length=30)):
        return {"q": q}


def with_a_positive_number(app):
    @app.post(WORDS_PATH)
    def words(n: int = Query(1, gt=0)):
        return {"n": n}


class OrdinaryJsonRoutesOnEveryInterpreter(unittest.TestCase):
    def assert_the_census_passes(self, register):
        app = campus_app(register)
        with TestClient(app, base_url="http://example.edu") as client:
            reply = client.post(WORDS_PATH)
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(reply.headers["content-type"], "application/json")
        with patch.object(census.api, "app", app):
            result = census.LiveCheckoutRouteCensus(CENSUS).run()
        self.assertEqual(result.errors, [])
        self.assertEqual(result.failures, [], f"The census refused a JSON route at POST {WORDS_PATH}")

    def test_a_json_route_with_a_length_limit_passes_the_census(self):
        """BLOCKING on 3.12: `Query(max_length=...)` is read as HTML."""
        self.assert_the_census_passes(with_a_length_limit)

    def test_a_json_route_with_a_positive_number_passes_the_census(self):
        """BLOCKING on 3.12: `Query(gt=...)` is read as HTML."""
        self.assert_the_census_passes(with_a_positive_number)


PATH = "/api/fictional-directions"
UNLABELLED = "<textarea name=details></textarea>"
FORM = f"<h1>North ramp</h1><form>{UNLABELLED}<button>Request directions</button></form>"
XHTML = ('<?xml version="1.0"?><html xmlns="http://www.w3.org/1999/xhtml" lang="en"><head>'
         f"<title>Fictional directions</title></head><body><main>{FORM}</main></body></html>")
SVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="400" height="200"><foreignObject width="400" height="200">'
       f'<div xmlns="http://www.w3.org/1999/xhtml">{FORM}</div></foreignObject></svg>')


def as_xml(app):
    @app.post(PATH)
    def directions():
        return Response(XHTML, media_type="application/xml")


def as_svg(app):
    @app.post(PATH)
    def directions():
        return Response(SVG, media_type="image/svg+xml")


class XmlTypedMemberPages(unittest.TestCase):
    def census_of(self, app):
        with patch.object(census.api, "app", app):
            return census.LiveCheckoutRouteCensus(CENSUS).run()

    def assert_the_census_reports(self, register):
        control = self.census_of(campus_app())
        self.assertEqual(control.errors + control.failures, [], "the campus's own routes no longer pass the census")
        result = self.census_of(campus_app(register))
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), 1, f"The census passed without reviewing POST {PATH}")
        self.assertIn(PATH, result.failures[0][1])

    def test_each_page_is_served(self):
        for register, media_type, root in ((as_xml, "application/xml", '<html xmlns="http://www.w3.org/1999/xhtml"'),
                                           (as_svg, "image/svg+xml", "<svg ")):
            with self.subTest(media_type=media_type), \
                    TestClient(campus_app(register), base_url="http://example.edu") as client:
                reply = client.post(PATH)
                self.assertEqual(reply.status_code, 200)
                self.assertEqual(reply.headers["content-type"], media_type)
                self.assertIn(root, reply.text)
                self.assertIn('xmlns="http://www.w3.org/1999/xhtml"', reply.text)
                self.assertIn(UNLABELLED, reply.text)

    @unittest.expectedFailure
    def test_an_xhtml_page_sent_as_xml_needs_review(self):
        """EXPECTED_FAILURE: #454, the route census reads an XHTML document sent as application/xml as a page that needs enrolment
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_accessibility_route_census.py
        """
        self.assert_the_census_reports(as_xml)

    @unittest.expectedFailure
    def test_an_xhtml_form_inside_svg_needs_review(self):
        """EXPECTED_FAILURE: #454, the route census reads XHTML inside an image/svg+xml document as a page that needs enrolment
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_accessibility_route_census.py
        """
        self.assert_the_census_reports(as_svg)


if __name__ == "__main__":
    unittest.main()
