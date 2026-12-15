"""Exact Python member words from the public #444 placement list.

Render with fictional facts at the storage and transport boundaries. Expected words
live in an independent fixture so changing production words cannot update a test's
expectations. Tests only use the indexed wording on each surface.
"""
import base64
import hashlib
import json
import unittest
from datetime import datetime, timedelta, timezone
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from packages.spine import appeal, page_delivery, reply_thread, ride_back
from packages.spine.api import app as api
from packages.spine.api import receipt_door as door
from packages.spine.notify import send, templates
from packages.spine.notify.compose import K_THRESHOLD, LINK_RULE, artifact_hash
from packages.spine.proof.export import _tenant_path, write_export
from packages.spine.triage import handoff
from verifier import verify_libration_export as verifier


WORDS = json.loads(Path(__file__).with_name("member_word_expectations_python.json").read_text())
TENANT = "00000000-0000-4000-8000-000000000001"
TOKEN = "00000000-0000-4000-8000-000000000002"
PLACE = "Example Library"
ROLE = "Example Facilities"
OWNER = "Example Safety"
APPROVED = datetime(2026, 1, 1, tzinfo=timezone.utc)
PAST = datetime(2020, 1, 1, tzinfo=timezone.utc)
FUTURE = datetime(2090, 1, 1, tzinfo=timezone.utc)


def connection_context(conn):
    context = MagicMock()
    context.__enter__.return_value = conn
    return context


class Visible(HTMLParser):
    """Read named text elements, joining inline text and decoding entities."""

    TAGS = {"p", "title", "h1", "label", "button", "legend", "small", "blockquote"}

    def __init__(self, markup):
        super().__init__()
        self.open = []
        self.elements = {tag: [] for tag in self.TAGS}
        self.feed(markup)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag in self.TAGS:
            self.open.append((tag, []))

    def handle_endtag(self, tag):
        if self.open and self.open[-1][0] == tag:
            _, text = self.open.pop()
            self.elements[tag].append("".join(text))

    def handle_data(self, data):
        for _, text in self.open:
            text.append(data)

    def __getitem__(self, tag):
        return self.elements[tag]


class _CapturedWire:
    def __init__(self, wire, events):
        self.wire = wire
        self.events = events
        self.transmitted = []

    def open_send(self, **request):
        self.events.append((self.wire, "open"))

        def send_request():
            self.events.append((self.wire, "send"))
            self.transmitted.append(request)
            return "fictional-provider-ref"

        return MagicMock(send=send_request)


class MemberWordsPython(unittest.TestCase):
    def test_report_receipt_prints_each_indexed_state_and_draft(self):
        words = WORDS["receipt_door"]
        for key, expected in words.items():
            group, _, state = key.partition(".")
            if group not in {"SEATED", "DRAFTS"}:
                continue
            with self.subTest(key=key):
                place, role = (PLACE, ROLE) if group == "SEATED" else (None, None)
                page = Visible(door.render(door.Status(state, TOKEN, place, role)))
                if group == "SEATED":
                    expected = expected.format_map({"place": PLACE, "owner role": ROLE})
                else:
                    expected += " " + words["NOT_SEATED"]
                position = 2 if key == "DRAFTS.not_campus" else 1
                self.assertEqual(page["p"][position], expected)

        page = Visible(door.render(door.Status("returned", TOKEN, None, None)))
        self.assertEqual(page["p"][1], words["REENTERED_TRIAGE"])
        page = Visible(door.render(door.Status("received", TOKEN, PLACE, None)))
        self.assertIn(words["NO_NEED_TO_REPORT_AGAIN"] + " " + words["NOT_SEATED"], page["p"])
        self.assertIn(words["ANYONE_WITH_THE_LINK"] + " " + words["NOT_SEATED"], page["p"])
        self.assertIn(words["NOT_SEATED"], page["small"])
        self.assertEqual(page["label"], [words["CONTEST_LABEL"]])
        self.assertEqual(page["button"], [words["CONTEST_BUTTON"]])

    def test_receipt_emergency_guidance_distinguishes_queued_and_received(self):
        words = WORDS["receipt_door"]
        for queued, key in ((False, "CONTEST_RECEIVED"), (True, "CONTEST_QUEUED")):
            with self.subTest(queued=queued):
                page = Visible(door.deflection_page(queued))
                self.assertEqual(page["h1"], [words["DEFLECTION_HEADING"]])
                self.assertEqual(page["p"][1:4], [
                    words[k] + " " + words["NOT_SEATED"]
                    for k in ("DEFLECTION_SAYS.0", "DEFLECTION_SAYS.1", key)
                ])

    def test_appeal_receipt_prints_held_and_answered_words(self):
        words = WORDS["appeal"]
        door_words = WORDS["receipt_door"]
        for holder, opener in ((None, "UNHELD"), ("fictional-duty", "HELD")):
            for outcome in (None, *appeal.OUTCOMES):
                with self.subTest(holder=holder, outcome=outcome):
                    cursor = MagicMock()
                    answer = {"policy": "Example policy 1"}
                    cursor.fetchone.return_value = holder, outcome, answer
                    said = appeal.receipt(cursor, tenant_id=TENANT, appeal_id=TOKEN)
                    page = Visible(door.render_appeal(said))
                    expected = words[opener]
                    if outcome:
                        told = words[f"OUTCOME_WORDS.{outcome}"].format(**answer)
                        expected = words["answered_order"].format(
                            said=expected, answered=words["ANSWERED"].format(outcome=told),
                            why_not=words[f"WHY_NOT.{outcome}"],
                        )
                    self.assertEqual(page["p"][1:3], [
                        expected + " " + door_words["NOT_SEATED"],
                        door_words["ANYONE_WITH_THE_APPEAL_LINK"]
                        + " " + door_words["NOT_SEATED"],
                    ])

    def test_ride_back_ask_each_leaf_and_its_thank_you(self):
        words = WORDS["ride_back"]
        conn = MagicMock()
        cursor = conn.cursor.return_value.__enter__.return_value
        with (patch.object(ride_back, "assert_session_tenant"),
              patch.object(ride_back, "receivable", return_value=(True, None)),
              patch.object(ride_back, "_place_of", return_value=PLACE)):
            self.assertEqual(
                ride_back.words(conn, tenant_id=TENANT, card_id=TOKEN),
                words["SMS"].format(place=PLACE),
            )
            for key, text in words.items():
                if not key.startswith("QUESTIONS."):
                    continue
                with self.subTest(leaf=key):
                    cursor.fetchone.return_value = TOKEN, TOKEN, key.removeprefix("QUESTIONS.")
                    page = Visible(ride_back.page(conn, tenant_id=TENANT, token=TOKEN))
                    self.assertEqual(page["legend"], [text])
                    self.assertEqual(page["title"], [text])
                    self.assertEqual(page["button"], list(words["BUTTONS"].values()))
                    self.assertEqual(page["p"][:2], [words["SAFETY"], words["LEAD"].format(place=PLACE)])
                    self.assertIn(words["DRAFT_MARK"], page["small"])
        self.assertEqual(Visible(ride_back.thanks())["p"][:2], [words["SAFETY"], words["THANKS"]])

    def test_sms_replies_through_the_webhook(self):
        words = WORDS["app"]
        client = TestClient(api.app, base_url="http://example.edu")
        endpoint = "/webhooks/sms/inbound"
        def post(body):
            result = client.post(endpoint, json={"from_number": "+12025550101", "body": body})
            self.assertEqual(result.status_code, 200)
            return result.json()["reply"]

        conn = MagicMock()
        conn.cursor.return_value.__enter__.return_value.fetchone.return_value = (False,)
        with (patch.dict(api.os.environ, SPINE_TENANT_ID=TENANT),
              patch.object(api, "_sms_consent"),
              patch.object(api, "_conn", return_value=connection_context(conn)),
              patch.object(api, "assert_session_tenant"),
              patch.object(reply_thread, "thread", return_value=[]),
              patch.object(api, "_safety_line_elevated", return_value=False),
              patch.object(api, "submit_report") as submit):
            for keyword, key in (("STOP", "SMS_STOP_REPLY"), ("START", "SMS_START_REPLY"),
                                 ("INFO", "SMS_HELP_REPLY"), ("HELP", "SMS_HELP_REPLY")):
                with self.subTest(keyword=keyword):
                    submit.return_value = {"disposition": "admitted"}
                    self.assertEqual(post(keyword), words[key])
            for disposition in ("admitted", "queued"):
                for body, order in (("There is a light out in the hall.", "ordinary_order"),
                                    ("SOS", "redirect_order")):
                    with self.subTest(disposition=disposition, body=body):
                        submit.return_value = {"disposition": disposition}
                        expected = words[order].format(received=words[disposition], **words)
                        self.assertEqual(post(body), expected)

    def test_notice_state_approval_expiry_and_fetch_through_the_page(self):
        words = WORDS["app"]
        html = WORDS["app_html"]
        # #639 owns the wording. Check which draft slot is rendered and
        # keep the independently pinned draft mark.
        drafts = api.NOTICE_DRAFTS
        draft_mark = WORDS["receipt_door"]["NOT_SEATED"]
        self.assertNotEqual(drafts["cannot"], drafts["corrected"])
        placements = WORDS["notice_placements"]
        # T-102 and T-103 stay approved where the signed quotation is shown.
        # #833 and #870 retired the T-113 placement; its digest still indexes
        # the historical template.
        for row_id, key, status in (("T-102", "state_banner", "retained"),
                                    ("T-103", "clock_banner", "retained"),
                                    ("T-113", "unpublished", "retired")):
            self.assertEqual(placements[row_id], {
                "key": key,
                "state": status,
                "sha256": hashlib.sha256(html[key].encode()).hexdigest(),
            })

        signed_words = f"Fictional update for {PLACE} & the annex."
        own_content = ("fictional-release", "fictional-template", {"place": PLACE}, None)
        release, template, slots, instruction = own_content
        artifact = {
            "snapshot_id": TOKEN,
            "recipient_count": 1,
            "criteria_version": "fictional",
            "criteria_trace": [],
            "sample": [],
            "sample_suppressed": "below_k",
            "k_threshold": K_THRESHOLD,
            "template_release": release,
            "template_id": template,
            "template_slots": slots,
            "instruction": instruction,
            "rendered_body": signed_words,
            "link_rule": LINK_RULE,
        }
        digest = artifact_hash(artifact)
        correction_id = "00000000-0000-4000-8000-000000000003"
        client = TestClient(api.app, base_url="http://example.edu")
        path = "/n/" + TOKEN
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        session_tenant = [None]
        pending_rows = []
        last_query = [""]

        def execute(query, params=None):
            q = " ".join(str(query).split())
            last_query[0] = q
            if q.startswith("SELECT set_config('app.tenant_id'") and params:
                session_tenant[0] = params[0]

        def fetchone():
            if last_query[0] == "SELECT spine.current_tenant()":
                return (session_tenant[0],)
            return pending_rows.pop(0)

        cur.execute.side_effect = execute
        cur.fetchone.side_effect = fetchone
        # Each row names the notice state, expiry, validity and banner pins,
        # content, approver, and fetch result. None means no fetch is attempted.
        fixtures = {
            "active_retained":
                ("notice_active", FUTURE, "is_valid", None, "signed", OWNER, True),
            "same_active_url_corrected":
                ("notice_active", FUTURE, "is_valid", None, "corrected", OWNER, False),
            "clock_expired_retained":
                ("notice_active", PAST, "was_valid", "clock_banner", "signed", OWNER, None),
            "clock_expired_corrected":
                ("notice_active", PAST, "was_valid", "clock_banner_withheld",
                 "corrected", OWNER, None),
            "active_without_expiry_or_approval":
                ("notice_active", None, "no_expiry", None, "unapproved", None, False),
            "unknown_withheld":
                ("fictional_unknown", FUTURE, "ended_expiry", "UNKNOWN_STATE",
                 "withheld", OWNER, None),
            "resolved_retained":
                ("notice_resolved", FUTURE, "ended_expiry", "state_banner", "signed", OWNER, None),
            "state_expired_retained":
                ("expired", FUTURE, "ended_expiry", "state_banner", "signed", OWNER, None),
            "withdrawn_withheld":
                ("withdrawn", FUTURE, "ended_expiry", "state_banner_withheld",
                 "withheld", OWNER, None),
            "rejected_withheld":
                ("rejected", FUTURE, "ended_expiry", "state_banner_withheld",
                 "withheld", OWNER, None),
        }
        closed_prefix = "OVER_STATES."
        approved_states = {key.removeprefix(closed_prefix) for key in words
                           if key.startswith(closed_prefix)}
        exercised_states = {state for state, _, _, banner, *_ in fixtures.values()
                            if banner in {"state_banner", "state_banner_withheld"}}
        self.assertEqual(exercised_states, approved_states,
                         "Every indexed closed state needs a page scenario")
        with (patch.dict(api.os.environ, SPINE_TENANT_ID=TENANT),
              patch.object(api, "_conn", return_value=connection_context(conn)),
              patch.object(api, "_record_fetch") as record_fetch):
            for case, fixture in fixtures.items():
                with self.subTest(case=case):
                    state, expiry, validity, banner, content, approver, counted = fixture
                    rows = [(TOKEN, OWNER, expiry, state, approver, APPROVED, TOKEN), (True,)]
                    if content != "withheld":
                        rows.append((
                            TOKEN, False, artifact if approver else None, digest if approver else None,
                            *own_content, [correction_id] if content == "corrected" else [],
                        ))
                    session_tenant[0] = None
                    pending_rows[:] = rows
                    record_fetch.reset_mock()
                    record_fetch.return_value = counted
                    response = client.get(path)
                    self.assertEqual(response.status_code, 200)
                    if counted is None:
                        record_fetch.assert_not_called()
                    else:
                        record_fetch.assert_called_once_with(conn, TENANT, TOKEN, TOKEN)

                    visible = Visible(response.text)
                    unescaped = unescape(response.text)
                    values = dict(expiry=expiry, owner_ref=OWNER, approver_ref=approver,
                                  approved_at=APPROVED, over_by_state=words.get(f"OVER_STATES.{state}"))
                    draft = {"signed": "label", "corrected": "corrected",
                             "unapproved": "cannot", "withheld": "cannot"}[content]
                    expected = [f"{drafts[draft]} {draft_mark}"]
                    if content == "signed":
                        expected.append(signed_words)
                        self.assertEqual(visible["blockquote"], [signed_words])
                    else:
                        self.assertEqual(visible["blockquote"], [])
                        self.assertNotIn(signed_words, unescaped)
                        retention = words["state_banner"].removeprefix("{over_by_state} ")
                        self.assertNotIn(retention, unescaped)
                    self.assertEqual(visible["small"], [draft_mark])
                    fetch = "counted" if counted else "not_counted"
                    expected.extend([
                        words["owner"].format(**values),
                        words["approved" if approver else "no_approval"].format(**values),
                        words[validity].format(**values),
                        words[fetch] + words["device"],
                        words["notice_safety"],
                    ])
                    if banner:
                        expected.insert(0, words[banner].format(**values))
                    self.assertEqual(visible["p"], expected)
                    self.assertNotIn(words["unpublished"], unescaped)
                    raw_keys = ["owner", fetch, "device", "notice_safety"]
                    if banner in html:
                        raw_keys.append(banner)
                    raw_values = {**values, "esc(expiry)": expiry, "esc(owner_ref)": OWNER}
                    for key in raw_keys:
                        self.assertIn(html[key].format_map(raw_values), response.text, key)

    def test_flat_notice_refusals_and_generic_validation_through_http(self):
        words = WORDS["app"]
        client = TestClient(api.app, base_url="http://example.edu")
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        session_tenant = [None]
        last_query = [""]

        def execute(query, params=None):
            q = " ".join(str(query).split())
            last_query[0] = q
            if q.startswith("SELECT set_config('app.tenant_id'") and params:
                session_tenant[0] = params[0]

        def fetchone():
            if last_query[0] == "SELECT spine.current_tenant()":
                return (session_tenant[0],)
            return None

        cur.execute.side_effect = execute
        cur.fetchone.side_effect = fetchone
        with (patch.dict(api.os.environ, SPINE_TENANT_ID=TENANT),
              patch.object(api, "_conn", return_value=connection_context(conn)),
              patch.object(ride_back, "page", return_value=None),
              patch.object(ride_back, "answer", return_value=False)):
            for method, suffix, key in (("GET", "", "notice_missing"),
                                        ("POST", "/later", "word_missing"),
                                        ("POST", "/yes", "answer_missing")):
                with self.subTest(key=key):
                    response = client.request(method, "/n/" + TOKEN + suffix)
                    self.assertEqual((response.status_code, response.json()),
                                     (404, {"detail": words[key]}))
            invalid = client.get("/n/invalid")
            self.assertEqual((invalid.status_code, invalid.json()["detail"][0]["msg"]),
                             (422, words["invalid"]))

    def test_email_stop_confirmation_result_and_refusal_through_http(self):
        words = WORDS["app"]
        client = TestClient(api.app, base_url="http://example.edu")
        path = "/stop-email/fictional"
        with patch.dict(api.os.environ, SPINE_TENANT_ID=TENANT):
            with patch.object(api, "read_email_stop_token", return_value=None):
                response = client.get(path)
                self.assertEqual((response.status_code, response.json()),
                                 (404, {"detail": words["EMAIL_STOP_REFUSED"]}))
            with patch.object(api, "_email_stop"):
                confirmation_html = client.get(path).text
                result_html = client.post(path).text
        confirmation, result = Visible(confirmation_html), Visible(result_html)
        self.assertIn(WORDS["app_html"]["stop_button"], confirmation_html)
        for markup in (confirmation_html, result_html):
            self.assertIn(WORDS["app_html"]["stop_safety"], markup)
        self.assertEqual(confirmation["h1"], [words["stop_title"]])
        self.assertEqual(confirmation["button"], [words["stop_button"]])
        self.assertEqual(confirmation["p"], [words[k] for k in ("stop_about", "stop_get", "stop_safety")])
        self.assertEqual(result["h1"], [words["stopped_title"]])
        self.assertEqual(result["button"], [])
        self.assertEqual(result["p"], [words[k] for k in
                         ("stopped_about", "stopped_sms", "stopped_start", "stop_safety")])

    def test_primary_and_backup_page_wire_words(self):
        words = WORDS["page_delivery"]
        conn = MagicMock()
        wire = MagicMock()
        with (patch.object(page_delivery, "_lock_page", return_value=True),
              patch.object(page_delivery, "_frozen", return_value=False),
              patch.object(page_delivery, "_settle", return_value=True)):
            for slot, key in (("primary", "PAGE_BODY"), ("backup", "BACKUP_BODY")):
                with self.subTest(slot=slot):
                    page_delivery._attempt(
                        conn, {"sent": 0, "accepted": 0}, tenant_id=TENANT,
                        wire=wire, wire_name="fictional", page_id=TOKEN, slot=slot,
                        try_no=1, revision=1, client_ref=TOKEN, endpoint="+12025550101",
                        judgment=page_delivery.Judgment(),
                    )
                    self.assertEqual(wire.send.call_args.kwargs["body"], words[key].format(page_id=TOKEN))

    def test_fictional_handoff_artifact_exposes_the_exact_template(self):
        conn = MagicMock()
        cursor = conn.cursor.return_value.__enter__.return_value
        cursor.fetchone.side_effect = [None, (True,)]
        cursor.execute.return_value.fetchone.return_value = (None, None)
        row = {"owner_operator_id": TOKEN, "expires_at": FUTURE.isoformat(),
               "artifact_snapshot": {"contacts": []}}
        with (patch.object(handoff, "_connection"),
              patch.object(handoff, "assert_session_tenant"),
              patch.object(handoff, "_row", return_value=row),
              patch.object(handoff, "_wire", return_value={}),
              patch.object(handoff, "_proof_status", return_value="sealed")):
            artifact = handoff.read_artifact(conn, tenant_id=TENANT, artifact_id=TOKEN)
        self.assertEqual(artifact["template_text"], WORDS["handoff"]["TEMPLATE"])

    def test_operator_instruction_is_passed_through_with_one_space_or_omitted(self):
        words = WORDS["templates"]
        conn = MagicMock()
        cursor = conn.cursor.return_value.__enter__.return_value
        with patch.object(templates, "assert_session_tenant"):
            for instruction in (None, "Use the side entrance."):
                with self.subTest(instruction=instruction):
                    cursor.fetchone.return_value = (
                        "fictional", "fictional", {"place": PLACE}, instruction,
                        "{instruction}At {place}.", templates.RATIFIED,
                    )
                    prefix = words["instruction"].format(instruction=instruction) if instruction else ""
                    self.assertEqual(templates.render_body(conn, tenant_id=TENANT, notice_id=TOKEN),
                                     prefix + f"At {PLACE}.")

    def test_signed_notice_reaches_the_wire_with_the_right_links_and_subject(self):
        words = WORDS["send"]
        conn = MagicMock()
        cursor = conn.cursor.return_value.__enter__.return_value
        events = []
        mail = _CapturedWire("fictional_email", events)
        sms = _CapturedWire("fictional_sms", events)
        rendered = "Campus follow-up about Example Library."
        receiver = "fictional-member"
        signed = {
            "recipient_count": 1,
            "criteria_version": "fictional",
            "snapshot_id": TOKEN,
            "criteria_trace": {},
            "sample": [],
            "sample_suppressed": True,
            "k_threshold": K_THRESHOLD,
            "template_release": None,
            "template_id": None,
            "template_slots": None,
            "instruction": None,
            "rendered_body": rendered,
            "link_rule": LINK_RULE,
        }
        cursor.fetchone.side_effect = [
            (TENANT,),
            (signed, artifact_hash(signed), "routine", False, False, None, None, None, None),
            ([],),
            (1,),
            (1,),
        ]
        sms_delivery = "00000000-0000-4000-8000-000000000003"
        cursor.fetchall.return_value = [
            (TOKEN, receiver, "member@example.edu", TOKEN, "email", APPROVED),
            (sms_delivery, receiver, "+12025550101", TOKEN, "sms", APPROVED),
        ]

        def record_move(_conn, *, wire, to, **_fields):
            events.append((wire, to))

        base = "https://notice.example.edu"
        with (patch.dict(send.os.environ, SPINE_PAGE_BASE_URL=base),
              patch.object(send, "_signed_audience", return_value=([], [], [])),
              patch.object(send, "_consent_why", return_value={
                  (receiver, "email"): (None, None), (receiver, "sms"): (None, None),
              }),
              patch.object(send, "_move", side_effect=record_move),
              patch.object(send, "email_stop_token", return_value="fictional-link")):
            counts = send._drive_queued(
                conn, tenant_id=TENANT, notice_id=TOKEN, card_id=TOKEN,
                adapters={"email": mail, "sms": sms}, send_clock=APPROVED,
            )
        self.assertEqual(events, [
            (mail.wire, "open"), (mail.wire, "sending"),
            (mail.wire, "send"), (mail.wire, "dispatched"),
            (sms.wire, "open"), (sms.wire, "sending"),
            (sms.wire, "send"), (sms.wire, "dispatched"),
        ])
        self.assertEqual(counts["accepted"], 2)
        [sms_request] = sms.transmitted
        [mail_request] = mail.transmitted
        notice_body = words["notice_wire"].format(rendered=rendered, base=base, page_token=TOKEN)
        self.assertEqual(sms_request["body"], notice_body)
        self.assertEqual(mail_request["subject"], words["notice_subject"].format(rendered=rendered))
        self.assertEqual(mail_request["body"], notice_body + words["EMAIL_STOP_LINES"].format(
            link=f"{base}/stop-email/fictional-link"))

    def test_signed_ride_back_sms_reaches_the_wire_with_its_page_link(self):
        words = WORDS["ride_back"]
        conn = MagicMock()
        cursor = conn.cursor.return_value.__enter__.return_value
        events = []
        wire = _CapturedWire("fictional_sms", events)
        text = words["SMS"].format(place=PLACE)
        approval = (ride_back._hash(text),)
        reporter = ("+12025550101",)
        cursor.fetchone.side_effect = [
            approval, reporter,  # Initial check before opening.
            approval, reporter,  # Recheck after opening.
            (APPROVED + timedelta(hours=72),),
        ]

        def record_approval_and_move(statement, _parameters):
            if statement.startswith("SELECT rendering_hash FROM spine.approvals"):
                events.append((wire.wire, "approval"))
            elif statement.startswith("UPDATE spine.ride_back_asks SET state = 'sending'"):
                events.append((wire.wire, "sending"))

        cursor.execute.side_effect = record_approval_and_move
        base = "https://notice.example.edu"
        ask = {"card_id": TOKEN, "approval_id": TOKEN, "report_id": TOKEN, "page_token": TOKEN}
        with (patch.dict(ride_back.os.environ, SPINE_PAGE_BASE_URL=base),
              patch.object(ride_back, "_lock", return_value={**ask, "state": "approved"}),
              patch.object(ride_back, "askable", return_value=(True, None)),
              patch.object(ride_back, "send_frozen", return_value=[]),
              patch.object(ride_back, "_clock", return_value=(APPROVED, None, None)),
              patch.object(ride_back, "_quiet", return_value=False),
              patch.object(ride_back, "_place_of", return_value=PLACE),
              patch.object(ride_back, "_window_hours", return_value=72),
              patch.object(ride_back, "_seal_sent")):
            result = ride_back._send_one(conn, TENANT, TOKEN, wire, "fictional-worker")
        self.assertEqual(events, [
            (wire.wire, "approval"), (wire.wire, "open"),
            (wire.wire, "approval"), (wire.wire, "sending"), (wire.wire, "send"),
        ])
        self.assertEqual(result, "sent")
        [request] = wire.transmitted
        self.assertEqual(request["body"],
                         words["ride_back_wire"].replace("{ask['page_token']}", TOKEN)
                         .format(text=text, base=base))


class StandaloneVerifierWords(unittest.TestCase):
    def test_verifier_claims_for_pinned_unpinned_and_scoped_exports(self):
        words = WORDS["verify_libration_export"]

        def b64(raw):
            return base64.b64encode(raw).decode("ascii")

        # Two linked fictional events: one with a card, one system event.
        # A digest stands in for each TSA token in this wording check.
        events, hashes = [], []
        for seq, card, literal in ((1, TOKEN, "notice.approved"), (2, None, "page.sent")):
            env = {"tenant_id": TENANT, "seq": seq, "card_id": card, "literal": literal,
                   "actor": {"type": "system_job", "ref": "fictional"}, "payload": {}}
            canon = verifier.canonical(env)
            previous = hashes[-1] if hashes else None
            row_hash = hashlib.sha256((previous or b"") + canon).digest()
            hashes.append(row_hash)
            events.append({**env, "event_id": str(seq), "actor_type": "system_job",
                           "actor_ref": "fictional", "canonical_bytes": b64(canon),
                           "row_hash": b64(row_hash), "prev_hash": b64(previous) if previous else None})

        def checkpoint(root, last, name):
            digest = verifier.checkpoint_digest(root, 1, last)
            return {"checkpoint_id": name, "root_hash": b64(root), "seq_from": 1,
                    "seq_to": last, "tsa1_ref": b64(digest)}

        leaf = verifier.leaf(hashes[0])
        bundle = {
            "format_version": 2, "events": events,
            "card_merkle": [{"card_id": TOKEN, "event_id": "1", "leaf_hash": b64(leaf)}],
            "checkpoints": [checkpoint(leaf, 1, "card"),
                            checkpoint(verifier.tenant_root(hashes), 2, "tenant")],
        }
        head = {"seq": 2, "row_hash": hashes[-1]}
        scoped = {**bundle, "events": [{**events[0], "tenant_path": _tenant_path(hashes, 0)}]}
        with (TemporaryDirectory() as scratch,
              patch.object(verifier, "verify_token",
                           side_effect=lambda _openssl, token, digest, _ca, _log: token == digest),
              patch.object(verifier, "gen_time", return_value=APPROVED)):
            for data, pinned, key in ((bundle, head, "green"), (bundle, None, "green"),
                                      (scoped, None, "scoped")):
                with self.subTest(key=key, pinned=pinned is not None):
                    path = Path(scratch) / "export.json"
                    write_export(path, data)
                    ok, said = verifier.verify_export(path, [], None, lambda _: None, expected_head=pinned)
                    head_note = words["pinned" if pinned else "unpinned"]
                    expected = words[key].format_map({
                        "name": "'tenant'", "a": 1, "b": 2, "when": "2026-01-01T00:00:00Z",
                        "len(verified)": 1, "len(events)": len(data["events"]), "head_note": head_note,
                    })
                    self.assertEqual((ok, said.splitlines()[0]), (True, expected))
