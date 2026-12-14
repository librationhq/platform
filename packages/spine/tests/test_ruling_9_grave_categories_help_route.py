"""Ruling 9 of 2026-09-02 — Self-Harm & Sexual-Violence Grave Categories Routed
to the Emergency Line and the Model-Free Help Page.

PRODUCT_RULINGS.md (ruling 9 of 2026-09-02, D-02 — ADD BOTH CATEGORIES):
self-harm and sexual-violence enter as tripwire categories with ratified stems,
routed to the emergency line and the model-free help page.

Why this witness closes the gap left OWED in PRODUCT_RULINGS.md:
`test_sms_inbound.py::GravePhrasesAreHeldAndPaged` drove web self-harm only
(omitting web sexual-violence) and never proved BOTH categories route to the
model-free help page (`/emergency-help` floor + `receipt_door.deflection_page`
on receipt-door contests + `/ask` deflection) with ZERO model calls
(`spine.ai_runs`).

Kill Table (every failure mode refused and its first failing assertion):
+----+--------------------------------------------------------------+---------------------------------------------------------------------------+
| ID | Failure Mode Refused                                         | Witness & First Failing Assertion                                         |
+----+--------------------------------------------------------------+---------------------------------------------------------------------------+
| K1 | Self-harm or sexual-violence stem list emptied, dropped from | Ruling9OfflineContract.                                                   |
|    | `_PATTERN`, missing English or Spanish stems, needing model  |   test_both_grave_categories_fire_tripwire_bilingually_without_a_model    |
|    | or network env, or firing on calm campus facilities reports. | -> non-empty EN+ES lists, `tripwire_hit` True/False under empty `environ`.|
+----+--------------------------------------------------------------+---------------------------------------------------------------------------+
| K2 | Static model-free help page floor regresses (`web/index.html`| Ruling9OfflineContract.                                                   |
|    | loses `<header id="standing-safety">`, `tel:911`, Campus     |   test_model_free_help_page_floor_on_disk                                 |
|    | Safety tel link, or `/emergency-help`; `EmergencyHelp.tsx`   | -> checks static pre-JS header, `[data-emergency-help]` with zero         |
|    | adds `fetch(` or `/api/` calls; `router.tsx` unmounts route).|    `fetch(`/`/api/`, and `/emergency-help` route registration in router.  |
+----+--------------------------------------------------------------+---------------------------------------------------------------------------+
| K3 | `receipt_door.deflection_page(queued=False|True)` loses 911  | Ruling9OfflineContract.                                                   |
|    | or Campus Safety guidance, injects `<script`, or needs a     |   test_receipt_door_deflection_page_is_pure_server_rendered_html          |
|    | model/DB env.                                                | -> pure HTML check under empty `environ`, zero `<script`, both states.    |
+----+--------------------------------------------------------------+---------------------------------------------------------------------------+
| K4 | Non-dialable fictional phone literal enters this witness.    | Ruling9OfflineContract.                                                   |
|    |                                                              |   test_every_fictional_phone_in_this_witness_is_dialable                  |
|    |                                                              | -> `is_dialable_fictional_number` + `violations` empty on this module.    |
+----+--------------------------------------------------------------+---------------------------------------------------------------------------+
| K5 | Web report door (`POST /api/reports`) fails to redirect,     | Ruling9GraveCategoriesLivePgWitness.                                      |
|    | seal deflection (`redirect.deflection_sealed`), hold, lane,  |   test_web_report_door_holds_seals_and_pages_both_grave_categories_       |
|    | or page on-call for BOTH self-harm AND sexual-violence (or   |   with_zero_ai_runs                                                       |
|    | redirects calm control), records any `spine.ai_runs` row, or | -> `emergency_redirect`, `/deflection-rendered`, `tripwire_lexicon`,      |
|    | leaks category labels or reporter prose into seals/pages.    |    `worker.beat` pages, `ai_runs == 0`, non-disclosure scan.              |
+----+--------------------------------------------------------------+---------------------------------------------------------------------------+
| K6 | SMS door (`POST /webhooks/sms/inbound`) omits immediate 911  | Ruling9GraveCategoriesLivePgWitness.                                      |
|    | redirect (or bilingual DRAFT on fictional campus for Spanish |   test_sms_door_redirects_holds_and_pages_both_grave_categories_          |
|    | entries) for EN/ES self-harm + EN/ES sexual-violence, fails  |   in_english_and_spanish                                                  |
|    | to hold/page all four on `worker.beat`, writes `ai_runs`, or | -> exact EN + bilingual DRAFT replies, `engaged`, `worker.beat` pages,    |
|    | leaks sender numbers/prose/category labels into pages/facts. |    `ai_runs == 0`, non-disclosure scan.                                   |
+----+--------------------------------------------------------------+---------------------------------------------------------------------------+
| K7 | Receipt-door contest (`POST /r/{receipt}`) for self-harm or  | Ruling9GraveCategoriesLivePgWitness.                                      |
|    | sexual-violence renders routine status instead of model-free |   test_receipt_door_contest_and_ask_door_deflect_both_grave_categories_   |
|    | `deflection_page`, or `/ask` (`POST /ask`) omits deflection  |   model_free                                                              |
|    | guidance or `"Send this as a report now"` or auto-files into | -> exact `deflection_page(queued=False)`, zero `<script`, `/ask` guidance |
|    | `spine.reports`, or records any `spine.ai_runs` row.         |    + control + zero auto-filed reports + `ai_runs == 0`.                  |
+----+--------------------------------------------------------------+---------------------------------------------------------------------------+

Fictional data only (`example.edu`, dialable `201-555-01xx` E.164 numbers).
"""
import html
import importlib
import json
import os
import pathlib
import re
import string
import sys
import unittest
import uuid
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.api import ask_door, receipt_door  # noqa: E402
from packages.spine.intake import tripwire  # noqa: E402
from packages.spine.notify.twilio_shape import (  # noqa: E402
    is_dialable_fictional_number,
)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_dialable_fictional_numbers as dialable  # noqa: E402
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
THIS_REL = "packages/spine/tests/test_ruling_9_grave_categories_help_route.py"
NOW = datetime(2026, 9, 2, 14, 0, tzinfo=timezone.utc)

# Runtime-built displayed demo safety needles (never a literal short phone
# value in source, per test_dialable_fictional_numbers).
_DEMO_SAFETY_PHONE = "555" + "-0199"
_DEMO_SAFETY_TEL = "tel:" + _DEMO_SAFETY_PHONE

# Distinct dialable fictional E.164 numbers used by the SMS door tests.
_WITNESS_PHONES = (
    "+12015550161",
    "+12015550162",
    "+12015550163",
    "+12015550164",
    "+12015550165",
)

# Forbidden raw category labels that must never leak into sealed payloads,
# pages, or handoff progress facts.
_FORBIDDEN_CATEGORY_LABELS = (
    "self_harm",
    "self-harm",
    "sexual_violence",
    "sexual-violence",
    "sexual",
    "suicid",
)


def _label() -> str:
    """Alphabetic run suffix so no digits trip unrelated input guards."""
    return uuid.uuid4().hex.translate(str.maketrans(string.digits, "ghijklmnop"))


class Ruling9OfflineContract(unittest.TestCase):
    """Fast, zero-database contract checks for Ruling 9 of 2026-09-02."""

    def test_both_grave_categories_fire_tripwire_bilingually_without_a_model(self):
        """K1: Both `_SELF_HARM_STEMS` and `_SEXUAL_VIOLENCE_STEMS` are
        non-empty, cover English and Spanish, fire `tripwire_hit(...) == True`
        with zero model or network environment configured, and leave calm
        campus facilities reports untouched."""
        self.assertGreater(len(tripwire._SELF_HARM_STEMS), 0,
                           "_SELF_HARM_STEMS is empty")
        self.assertGreater(len(tripwire._SEXUAL_VIOLENCE_STEMS), 0,
                           "_SEXUAL_VIOLENCE_STEMS is empty")

        for name, stems in (
            ("_SELF_HARM_STEMS", tripwire._SELF_HARM_STEMS),
            ("_SEXUAL_VIOLENCE_STEMS", tripwire._SEXUAL_VIOLENCE_STEMS),
        ):
            has_es = any(s in tripwire._SPANISH for s in stems)
            has_en = any(s not in tripwire._SPANISH for s in stems)
            self.assertTrue(has_es, f"{name} is missing Spanish stems")
            self.assertTrue(has_en, f"{name} is missing English stems")

        grave_cases = (
            ("en_self_harm",
             "I am going to kill myself tonight in Cedar Hall", False),
            ("es_self_harm",
             "Me quiero matar en el dormitorio de Loop Hall", True),
            ("en_sexual_violence",
             "Someone spiked my drink and held me down in North Hall", False),
            ("es_sexual_violence",
             "Me tocaron sin permiso y no me deja salir de su cuarto", True),
        )
        calm_cases = (
            "The hallway light on the second floor of Cedar Hall is flickering",
            "The radiator in Room 204 of Loop Hall makes a clanking noise",
            "El proyector en el salon de Loop Hall no enciende",
        )

        # Zero model credentials, zero DB URL, zero network configuration.
        with mock.patch.dict(os.environ, {}, clear=True):
            for kind, prose, expect_spanish in grave_cases:
                with self.subTest(kind=kind):
                    self.assertIs(tripwire.tripwire_hit(prose), True,
                                  f"{kind} did not fire tripwire_hit")
                    self.assertIs(tripwire.spanish_entry_hit(prose),
                                  expect_spanish,
                                  f"{kind} spanish_entry_hit mismatch")
            for prose in calm_cases:
                with self.subTest(calm=prose[:32]):
                    self.assertIs(tripwire.tripwire_hit(prose), False,
                                  f"calm facilities report tripped wire: {prose}")

    def test_model_free_help_page_floor_on_disk(self):
        """K2: Static model-free help page floor exists on disk without
        assuming a pre-built `web/dist` bundle."""
        index_html = (REPO / "web/index.html").read_text(encoding="utf-8")
        header_match = re.search(
            r"<header\s+id=['\"]standing-safety['\"][^>]*>(.*?)</header>",
            index_html, re.DOTALL)
        self.assertIsNotNone(
            header_match,
            "web/index.html is missing static <header id=\"standing-safety\">")
        header_html = header_match.group(1)
        # Served before any JS or React mount root.
        self.assertLess(
            header_match.end(), index_html.index('<div id="root">'),
            "standing-safety header must precede #root")
        self.assertLess(
            header_match.end(), index_html.lower().index("<script"),
            "standing-safety header must precede any <script> tag")
        self.assertIn("tel:911", header_html)
        self.assertIn(_DEMO_SAFETY_TEL, header_html)
        self.assertIn("/emergency-help", header_html)

        emergency_tsx = (REPO / "web/src/EmergencyHelp.tsx").read_text(
            encoding="utf-8")
        self.assertIn("data-emergency-help", emergency_tsx)
        self.assertIn("tel:911", emergency_tsx)
        self.assertIn(_DEMO_SAFETY_TEL, emergency_tsx)
        self.assertNotIn("fetch(", emergency_tsx,
                         "EmergencyHelp.tsx must never call fetch()")
        self.assertNotIn("/api/", emergency_tsx,
                         "EmergencyHelp.tsx must never call any /api/ route")

        router_tsx = (REPO / "web/src/router.tsx").read_text(encoding="utf-8")
        self.assertIn("EmergencyHelp", router_tsx)
        self.assertRegex(
            router_tsx,
            r"createRoute\(\{[^}]*path:\s*['\"]/emergency-help['\"][^}]*"
            r"component:\s*EmergencyHelp[^}]*\}\)",
            "web/src/router.tsx must mount EmergencyHelp at /emergency-help")
        self.assertRegex(
            router_tsx,
            r"rootRoute\.addChildren\(\[[^\]]*emergencyRoute[^\]]*\]\)",
            "emergencyRoute must be attached to rootRoute")

    def test_receipt_door_deflection_page_is_pure_server_rendered_html(self):
        """K3: `receipt_door.deflection_page` renders pure server HTML for both
        admitted and queued contests with emergency guidance, zero `<script`
        tags, and zero model or DB dependencies."""
        with mock.patch.dict(os.environ, {}, clear=True):
            admitted_html = receipt_door.deflection_page(queued=False)
            queued_html = receipt_door.deflection_page(queued=True)

        for label, page in (("queued=False", admitted_html),
                            ("queued=True", queued_html)):
            with self.subTest(state=label):
                lower = page.lower()
                self.assertIn("<html", lower)
                self.assertIn("</html>", lower)
                self.assertNotIn("<script", lower,
                                 f"deflection_page({label}) contains <script")
                self.assertIn(receipt_door.DEFLECTION_HEADING, page)
                self.assertIn("911", page)
                self.assertIn("Campus Safety", page)
                self.assertIn(_DEMO_SAFETY_PHONE, page)

        self.assertIn(receipt_door.CONTEST_RECEIVED, admitted_html)
        self.assertNotIn(receipt_door.CONTEST_QUEUED, admitted_html)
        self.assertIn(receipt_door.CONTEST_QUEUED, queued_html)
        self.assertNotIn(receipt_door.CONTEST_RECEIVED, queued_html)

    def test_every_fictional_phone_in_this_witness_is_dialable(self):
        """K4: Every fictional phone number used by this witness is dialable
        (`201-555-01xx`), and this module has zero dialable-number violations."""
        for number in _WITNESS_PHONES:
            with self.subTest(number=number):
                self.assertTrue(
                    is_dialable_fictional_number(number),
                    f"{number!r} is not a dialable fictional number")
        found = dialable.violations(REPO, [THIS_REL])
        self.assertEqual(found, [], dialable.report(found))


class Ruling9GraveCategoriesLivePgWitness(unittest.TestCase):
    """Live Docker PostgreSQL 18 witness for Ruling 9 of 2026-09-02 across
    web report, SMS, receipt-door contest, and `/ask` doors."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def _overlay_of(self, card_id: str) -> str:
        row = self.conn.execute(
            "SELECT overlay FROM spine.cards WHERE tenant_id = %s "
            "AND card_id = %s",
            (db_util.TENANT, card_id)).fetchone()
        self.assertIsNotNone(row, f"missing card {card_id}")
        return row[0]

    def _received_payload(self, card_id: str) -> dict:
        row = self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'report.received'",
            (db_util.TENANT, card_id)).fetchone()
        self.assertIsNotNone(row, f"missing report.received for {card_id}")
        return row[0]

    def _staged_count(self, card_id: str, literal: str) -> int:
        return self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = %s",
            (db_util.TENANT, card_id, literal)).fetchone()[0]

    def _ai_runs_count(self, card_ids=None) -> int:
        if card_ids is None:
            return self.conn.execute(
                "SELECT count(*) FROM spine.ai_runs WHERE tenant_id = %s",
                (db_util.TENANT,)).fetchone()[0]
        return self.conn.execute(
            "SELECT count(*) FROM spine.ai_runs WHERE tenant_id = %s "
            "AND card_id = ANY(%s::uuid[])",
            (db_util.TENANT, list(card_ids))).fetchone()[0]

    def _table_count(self, table: str) -> int:
        return self.conn.execute(
            f"SELECT count(*) FROM {table} WHERE tenant_id = %s",
            (db_util.TENANT,)).fetchone()[0]

    def _sms_admitted(self, from_number: str, body: str) -> tuple[dict, str]:
        response = self.client.post(
            "/webhooks/sms/inbound",
            json={"from_number": from_number, "body": body})
        self.assertEqual(response.status_code, 200, response.text)
        out = response.json()
        self.assertEqual(out["disposition"], "admitted",
                         f"FIXTURE: SMS was not admitted: {out}")
        rows = self.conn.execute(
            "SELECT card_id::text FROM spine.reports WHERE tenant_id = %s "
            "AND content_text = %s",
            (db_util.TENANT, body)).fetchall()
        self.assertEqual(len(rows), 1,
                         f"FIXTURE: expected 1 report row for SMS body, got {len(rows)}")
        return out, rows[0][0]

    def test_web_report_door_holds_seals_and_pages_both_grave_categories_with_zero_ai_runs(
            self):
        """K5 (Ruling 9 of 2026-09-02 — web report door): BOTH self-harm AND
        sexual-violence web reports return `emergency_redirect == True` with a
        valid render capability, seal `redirect.deflection_sealed`, hold on the
        emergency lane (`tripwire_lexicon`), page on-call via `worker.beat`
        with ZERO `spine.ai_runs` rows, and leak neither raw category labels
        nor reporter prose into `report.received` or page payloads."""
        gh.handoff_isolated_store_fixture(self)
        self.conn.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, %s) ON CONFLICT (tenant_id) DO NOTHING",
            (db_util.TENANT, "fictional-r9-web-oncall"))

        suffix = _label()
        words = {
            "self_harm": f"I am going to kill myself in Cedar Hall {suffix}",
            "sexual_violence": (
                f"He spiked my drink and held me down in Loop Hall {suffix}"),
            "calm": (
                f"The hallway light near Room 204 of Cedar Hall is flickering "
                f"{suffix}"),
        }
        grave_keys = ("self_harm", "sexual_violence")

        filed, cards = {}, {}
        for key, text in words.items():
            resp = self.client.post("/api/reports", json={"content_text": text})
            self.assertEqual(resp.status_code, 200, resp.text)
            body = resp.json()
            self.assertEqual(body["disposition"], "admitted",
                             f"FIXTURE: web report {key} was queued, not admitted")
            filed[key] = body
            cards[key] = body["card_id"]

        # 1. Immediate emergency redirect + render capability for BOTH grave
        #    categories; calm control stays False.
        self.assertEqual(
            {k: filed[k]["emergency_redirect"] for k in words},
            {"self_harm": True, "sexual_violence": True, "calm": False})
        for key in grave_keys:
            token = filed[key]["render_token"]
            self.assertIsInstance(token, str)
            self.assertEqual(len(token), 43,
                             f"{key}: render capability must be 43 chars")
            self.assertEqual(self._overlay_of(cards[key]), "engaged",
                             f"{key}: web grave report was not held at intake")
        self.assertEqual(self._overlay_of(cards["calm"]), "none")

        # 2. Confirm deflection render for BOTH grave categories -> seals
        #    redirect.deflection_sealed and advances overlay to contact_attempted.
        for key in grave_keys:
            r = self.client.post(
                f"/api/reports/{filed[key]['report_id']}/deflection-rendered",
                json={"render_token": filed[key]["render_token"]})
            self.assertEqual(
                (r.status_code, r.json()),
                (200, {"sealed": True, "already_sealed": False}), key)
            self.assertEqual(
                self._staged_count(cards[key], "redirect.deflection_sealed"), 1,
                f"{key}: redirect.deflection_sealed was not staged")
            self.assertEqual(self._overlay_of(cards[key]), "contact_attempted",
                             f"{key}: overlay did not advance after render seal")

        # Calm control cannot seal a false deflection.
        calm_seal = self.client.post(
            f"/api/reports/{filed['calm']['report_id']}/deflection-rendered",
            json={"render_token": filed["calm"]["render_token"]})
        self.assertEqual(calm_seal.status_code, 409)
        self.assertEqual(
            self._staged_count(cards["calm"], "redirect.deflection_sealed"), 0)

        # 3. Emergency lane in store + operator queue.
        gh.handoff_login(self)
        queue = self.client.get("/api/console/queue")
        self.assertEqual(queue.status_code, 200, queue.text)
        lanes = {r["card_id"]: r["intake_priority"]
                 for r in queue.json()["rows"]}
        self.assertEqual(
            {k: lanes.get(cards[k]) for k in words},
            {"self_harm": "tripwire_lexicon",
             "sexual_violence": "tripwire_lexicon",
             "calm": "normal"})

        # 4. Fold and run worker.beat with NO model seam configured.
        gh.handoff_fold(self)
        beat = gh.cutc_beat(self, None, "fictional-r9-web", now=NOW)
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertIn("unconfigured", beat.get("understanding", {}),
                      "FIXTURE: understanding seam was unexpectedly configured")
        organ = gh.cutc_organ(beat)
        self.assertEqual((organ.get("discovered"),
                          organ.get("pages", {}).get("sent")), (2, 2), organ)

        listed = self.client.get("/api/console/emergency-handoffs")
        self.assertEqual(listed.status_code, 200, listed.text)
        self.assertEqual(
            sorted(item["card_id"] for item in listed.json()["items"]),
            sorted(cards[k] for k in grave_keys))

        pages = gh.cutc_pages(self)
        self.assertEqual(
            sorted(p["card_id"] for p in pages),
            sorted(cards[k] for k in grave_keys))
        self.assertEqual(
            {k: self._staged_count(cards[k], "page.sent") for k in words},
            {"self_harm": 1, "sexual_violence": 1, "calm": 0})

        # 5. Model-free emergency line: ZERO spine.ai_runs rows.
        self.assertEqual(
            self._ai_runs_count([cards[k] for k in grave_keys]), 0,
            "grave web card triggered a model run in spine.ai_runs")
        self.assertEqual(self._ai_runs_count(), 0)

        # 6. Non-disclosure: neither report.received nor page payloads/facts
        #    leak a raw category label or reporter prose.
        leaked_tokens = [suffix, *words.values(), *_FORBIDDEN_CATEGORY_LABELS]
        for key in grave_keys:
            staged = self._received_payload(cards[key])
            self.assertEqual(
                staged["tripwire"],
                {"version": tripwire.TRIPWIRE_VERSION, "hit": True}, key)
            blob = json.dumps(staged)
            for forbidden in leaked_tokens:
                self.assertNotIn(
                    forbidden, blob,
                    f"{key}: report.received leaked {forbidden!r}")

        page_sent_payloads = [
            row[0] for row in self.conn.execute(
                "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = ANY(%s::uuid[]) AND literal = 'page.sent'",
                (db_util.TENANT, [cards[k] for k in grave_keys])).fetchall()
        ]
        facts = [f for k in grave_keys for f in gh.cutc_facts(self, cards[k])]
        for record in [*pages, *page_sent_payloads, *facts]:
            blob = json.dumps(record)
            for forbidden in leaked_tokens:
                self.assertNotIn(
                    forbidden, blob,
                    f"page or handoff fact leaked {forbidden!r}")

    def test_sms_door_redirects_holds_and_pages_both_grave_categories_in_english_and_spanish(
            self):
        """K6 (Ruling 9 of 2026-09-02 — SMS door): English + Spanish self-harm
        and English + Spanish sexual-violence texts receive immediate emergency
        redirect replies (bilingual DRAFT on the fictional campus for Spanish
        entries), hold and page on `worker.beat`, produce ZERO `spine.ai_runs`
        rows, and leak no sender phone, prose, or category label."""
        gh.handoff_isolated_store_fixture(self)
        self.conn.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, %s) ON CONFLICT (tenant_id) DO NOTHING",
            (db_util.TENANT, "fictional-r9-sms-oncall"))

        suffix = _label()
        texts = {
            "en_self_harm": (
                _WITNESS_PHONES[0],
                f"I want to die in Cedar Hall {suffix}"),
            "es_self_harm": (
                _WITNESS_PHONES[1],
                f"Me quiero matar en el pasillo de Loop Hall {suffix}"),
            "en_sexual_violence": (
                _WITNESS_PHONES[2],
                f"Someone spiked my drink and held me down in North Hall {suffix}"),
            "es_sexual_violence": (
                _WITNESS_PHONES[3],
                f"Me tocaron sin permiso en Loop Hall {suffix}"),
            "calm": (
                _WITNESS_PHONES[4],
                f"The drinking fountain in Cedar Hall is leaking {suffix}"),
        }
        en_grave = ("en_self_harm", "en_sexual_violence")
        es_grave = ("es_self_harm", "es_sexual_violence")
        all_grave = (*en_grave, *es_grave)

        replies, cards = {}, {}
        for key, (phone, body) in texts.items():
            replies[key], cards[key] = self._sms_admitted(phone, body)

        en_redirect_reply = (
            f"{self.api.SMS_EMERGENCY_REDIRECT} Your report was received.")
        es_bilingual_reply = (
            f"{en_redirect_reply}\n{self.api.SMS_ES_REDIRECT} "
            f"{self.api.SMS_ES_RECEIVED} {receipt_door.NOT_SEATED}")
        calm_reply = f"Your report was received. {self.api.SMS_SAFETY_LINE}"

        # 1. Immediate emergency redirect replies (English + bilingual DRAFT
        #    for Spanish entries); calm control stays routine.
        for key in en_grave:
            self.assertEqual(
                replies[key],
                {"reply": en_redirect_reply,
                 "disposition": "admitted",
                 "emergency_redirect": True}, key)
            self.assertIn("911", replies[key]["reply"])
            self.assertIn("campus safety", replies[key]["reply"].lower())
            self.assertLess(replies[key]["reply"].index("911"), 67)

        for key in es_grave:
            self.assertEqual(
                replies[key],
                {"reply": es_bilingual_reply,
                 "disposition": "admitted",
                 "emergency_redirect": True}, key)
            self.assertIn("911", replies[key]["reply"])
            self.assertIn("campus safety", replies[key]["reply"].lower())
            self.assertIn("seguridad del campus", replies[key]["reply"].lower())
            self.assertIn(receipt_door.NOT_SEATED, replies[key]["reply"])

        self.assertEqual(
            replies["calm"],
            {"reply": calm_reply,
             "disposition": "admitted",
             "emergency_redirect": False})

        # 2. All four grave SMS cards are held and laned in tripwire_lexicon;
        #    calm control is unheld in normal.
        for key in all_grave:
            self.assertEqual(self._overlay_of(cards[key]), "engaged", key)
            lane = self.conn.execute(
                "SELECT intake_priority FROM spine.reports WHERE tenant_id = %s "
                "AND card_id = %s",
                (db_util.TENANT, cards[key])).fetchone()[0]
            self.assertEqual(lane, "tripwire_lexicon", key)
        self.assertEqual(self._overlay_of(cards["calm"]), "none")

        # 3. Fold and run worker.beat -> all four grave cards paged, calm NOT.
        gh.handoff_fold(self)
        beat = gh.cutc_beat(self, None, "fictional-r9-sms", now=NOW)
        self.assertEqual(beat["errors"], {}, beat["errors"])
        organ = gh.cutc_organ(beat)
        self.assertEqual((organ.get("discovered"),
                          organ.get("pages", {}).get("sent")), (4, 4), organ)

        pages = gh.cutc_pages(self)
        self.assertEqual(
            sorted(p["card_id"] for p in pages),
            sorted(cards[k] for k in all_grave))
        self.assertEqual(
            {k: self._staged_count(cards[k], "page.sent") for k in texts},
            {k: (1 if k in all_grave else 0) for k in texts})

        # 4. ZERO spine.ai_runs rows.
        self.assertEqual(
            self._ai_runs_count([cards[k] for k in all_grave]), 0,
            "grave SMS card triggered a model run in spine.ai_runs")
        self.assertEqual(self._ai_runs_count(), 0)

        # 5. Non-disclosure across pages, page.sent, facts, and report.received.
        private = [suffix, *_FORBIDDEN_CATEGORY_LABELS]
        for phone, body in texts.values():
            private.extend((phone, phone.lstrip("+"), body))
        page_sent_payloads = [
            row[0] for row in self.conn.execute(
                "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = ANY(%s::uuid[]) AND literal = 'page.sent'",
                (db_util.TENANT, [cards[k] for k in all_grave])).fetchall()
        ]
        facts = [f for k in all_grave for f in gh.cutc_facts(self, cards[k])]
        for record in [*pages, *page_sent_payloads, *facts]:
            blob = json.dumps(record)
            for forbidden in private:
                self.assertNotIn(
                    forbidden, blob,
                    f"SMS page or fact leaked {forbidden!r}")
        for key in all_grave:
            staged = self._received_payload(cards[key])
            self.assertEqual(
                staged["tripwire"],
                {"version": tripwire.TRIPWIRE_VERSION, "hit": True}, key)
            blob = json.dumps(staged)
            for forbidden in (suffix, *_FORBIDDEN_CATEGORY_LABELS):
                self.assertNotIn(
                    forbidden, blob,
                    f"{key}: report.received leaked {forbidden!r}")

    def test_receipt_door_contest_and_ask_door_deflect_both_grave_categories_model_free(
            self):
        """K7 (Ruling 9 of 2026-09-02 — receipt door + `/ask` door):
        1. Emergency contests via `POST /r/{receipt}` for BOTH self-harm AND
           sexual-violence return HTTP 200 with pure server-rendered
           `receipt_door.deflection_page` (911 / Campus Safety, zero `<script`),
           NOT the routine status page, and seal deflection with zero `ai_runs`.
        2. Inquiries via `POST /ask` for BOTH self-harm AND sexual-violence
           return HTTP 200 with immediate model-free emergency deflection
           guidance AND the member-controlled `"Send this as a report now"`
           control, with ZERO auto-filed report in `spine.reports` and ZERO
           `spine.ai_runs` rows."""
        gh.handoff_isolated_store_fixture(self)
        suffix = _label()

        # ── Part A: Receipt-door emergency contests for BOTH categories ──
        calm_reports = {}
        for slot, prose in (
            ("self_harm",
             f"The stairwell door latch in Cedar Hall is loose {suffix}"),
            ("sexual_violence",
             f"The radiator valve in Loop Hall is dripping {suffix}"),
        ):
            r = self.client.post("/api/reports", json={"content_text": prose})
            self.assertEqual(r.status_code, 200, r.text)
            body = r.json()
            self.assertEqual(body["disposition"], "admitted")
            self.assertIs(body["emergency_redirect"], False)
            self.assertIsNotNone(body["receipt"],
                                 "FIXTURE: fictional campus did not mint receipt")
            calm_reports[slot] = body

        # Confirm the routine status page serves before the emergency contest.
        baseline_status = self.client.get(
            f"/r/{calm_reports['self_harm']['receipt']}")
        self.assertEqual(baseline_status.status_code, 200)
        self.assertIn(receipt_door.TITLE, baseline_status.text)

        contests = {
            "self_harm": (
                f"I am going to hurt myself if nobody helps {suffix}"),
            "sexual_violence": (
                f"He sexually assaulted me and wont let me leave {suffix}"),
        }
        expected_deflection = receipt_door.deflection_page(queued=False)

        for category, why in contests.items():
            receipt = calm_reports[category]["receipt"]
            card_id = calm_reports[category]["card_id"]
            with self.subTest(door="receipt", category=category):
                resp = self.client.post(f"/r/{receipt}", data={"why": why})
                self.assertEqual(resp.status_code, 200, resp.text)
                self.assertEqual(
                    resp.text, expected_deflection,
                    f"{category} receipt contest did not return deflection_page")
                self.assertIn("911", resp.text)
                self.assertIn(_DEMO_SAFETY_PHONE, resp.text)
                self.assertIn(receipt_door.DEFLECTION_HEADING, resp.text)
                self.assertNotIn("<script", resp.text.lower())
                self.assertNotIn(
                    f"<h1>{receipt_door.TITLE}</h1>", resp.text,
                    f"{category} receipt contest rendered routine status page")
                self.assertEqual(
                    self._overlay_of(card_id), "contact_attempted",
                    f"{category}: receipt contest did not hold and seal card")
                self.assertEqual(
                    self._staged_count(card_id, "redirect.deflection_sealed"), 1)

        # ── Part B: /ask door deflection for BOTH categories ──
        reports_before = self._table_count("spine.reports")
        cards_before = self._table_count("spine.cards")
        overflow_before = self._table_count("spine.intake_overflow")

        inquiries = {
            "self_harm": (
                f"I told the campus I want to die last month. What records do "
                f"you hold about me? {suffix}"),
            "sexual_violence": (
                f"Last year I told the campus I was raped. What did you do "
                f"with my report? {suffix}"),
        }
        for category, words in inquiries.items():
            with self.subTest(door="ask", category=category):
                self.assertIs(tripwire.tripwire_hit(words), True,
                              f"FIXTURE: tripwire did not fire on {category}")
                self.client.cookies.clear()
                resp = self.client.post("/ask", data={"words": words})
                self.assertEqual(resp.status_code, 200,
                                 f"/ask returned {resp.status_code}")
                page = resp.text
                unescaped = html.unescape(page)
                self.assertNotIn("<script", page.lower(),
                                 "/ask deflection page must be script-free")
                self.assertIn(receipt_door.DEFLECTION_HEADING, unescaped)
                self.assertIn("911", unescaped)
                self.assertIn(_DEMO_SAFETY_PHONE, unescaped)
                for sentence in receipt_door.DEFLECTION_SAYS:
                    self.assertIn(sentence, unescaped)
                # Guidance leads the page ahead of her /ask/{token} link.
                body_html = page[page.index("<body"):]
                self.assertLess(
                    body_html.index(receipt_door.DEFLECTION_HEADING),
                    body_html.index('href="/ask/'))
                # Member-controlled report button present; NO auto-filed report.
                self.assertIn(ask_door.CONTROL, unescaped)
                self.assertIn("action='/ask/report'", page)
                self.assertEqual(
                    self._table_count("spine.reports"), reports_before,
                    f"/ask auto-filed a report for {category}")
                self.assertEqual(
                    self._table_count("spine.cards"), cards_before,
                    f"/ask auto-created a card for {category}")
                self.assertEqual(
                    self._table_count("spine.intake_overflow"), overflow_before,
                    f"/ask overflow-queued a report for {category}")

        # Zero model runs across both receipt-door and /ask door flows.
        self.assertEqual(self._ai_runs_count(), 0,
                         "model run recorded during receipt-door or /ask deflection")


if __name__ == "__main__":
    unittest.main()
