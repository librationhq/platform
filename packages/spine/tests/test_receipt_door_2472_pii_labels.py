"""Issue #2472: public /r/{receipt} and ride-back labels must refuse contact shapes.

`receipt_door._role()` and `ride_back._place_of()` must check both
`pii.non_fictional_pii()` and `pii.addresses_a_person()` so dialling URIs
(`tel:`, `sms:`, `callto:`, `mailto:`), bare `@` handles, fictional-register
contacts (`@example.org`, `555-01xx`), and real non-fictional person-data are
all withheld from public `/r/{receipt}` HTML and ride-back pages/texts, while
ordinary institutional labels and every seeded `0032` campus graph label still
render cleanly.

Fictional data only. Non-dialable and non-fictional test shapes are assembled
at run time via `_asm()` so this module holds no raw phone or non-fictional
contact literal.
"""
from __future__ import annotations

from contextlib import nullcontext
import os
import pathlib
import re
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from packages.spine import pii, ride_back
from packages.spine.api import app as api
from packages.spine.api import receipt_door as door
from packages.spine.notify.templates import PersonDataInNotice
from packages.spine.understand.prompts import NAMEABLE


TENANT = "00000000-0000-4000-8000-000000000001"
CARD = "00000000-0000-4000-8000-000000000002"
REPORT = "00000000-0000-4000-8000-000000000003"
ASK = "00000000-0000-4000-8000-000000000004"
PAGE_TOKEN = "00000000-0000-4000-8000-000000000005"
RELEASE = "meridian-ridge-graph/v0"
PLACE_NODE = "bldg-aspen"
ROLE_NODE = "seat-doors-access"
CLEAN_PLACE = "Aspen Hall"
CLEAN_ROLE = "Doors and access duty desk"
MIGRATION_0032 = (
    pathlib.Path(__file__).resolve().parents[3]
    / "db" / "migrations" / "0032_the_synthetic_campus_graph.sql"
)


def _asm(*parts: str) -> str:
    """Assemble contact test inputs at run time so the source file carries no
    literal outside the dialable fictional register."""
    return "".join(parts)


#: Shapes that `non_fictional_pii()` ignores (`[]`) yet `addresses_a_person()`
#: catches (`True`), plus real non-fictional PII shapes caught by both.
FORBIDDEN_LABELS: tuple[tuple[str, str], ...] = (
    ("tel_fictional_local", _asm("tel:", "555", "-0199")),
    ("tel_dialable_fictional", "tel:+12015550199"),
    ("sms_short_uri", "sms:0101"),
    ("callto_uri", "callto:ops-desk"),
    ("mailto_fictional_uri", "mailto:desk@example.org"),
    ("tel_non_nanp_short", _asm("tel:", "+44", "2079")),
    ("tel_non_nanp_uk_trunk", _asm("tel:", "+44 (0) 20 ", "7946 0199")),
    ("tel_non_nanp_uk_grouped", _asm("tel:", "+44", "-20-7946-0199")),
    ("fictional_email", "ops@example.org"),
    ("fictional_local_phone", _asm("555", "-0142")),
    ("fictional_dialable_phone", "+12015550142"),
    ("bare_at_handle", "@ops_desk"),
    ("embedded_dialling_uri", "North Desk TEL:0101"),
    ("embedded_mailto_uri", "Annex (MailTo:desk@example.org)"),
    ("real_non_fictional_email", _asm("j.smith", "@", "realu", ".edu")),
    ("real_non_fictional_phone", _asm("415", "-", "867", "-", "5309")),
    ("real_non_fictional_e164", _asm("+1", "415", "867", "5309")),
    # F1: Unicode NFKC fullwidth, invisible Cf, and PDF typographic separators
    ("fw_at_real_email", _asm("j.smith", "\uff20", "realu", ".edu")),
    ("fw_at_fictional_email", "ops\uff20example.org"),
    ("fw_digits_real_phone", _asm("\uff14\uff11\uff15", "-", "\uff18\uff16\uff17", "-", "\uff15\uff13\uff10\uff19")),
    ("fw_digits_fictional_phone", _asm("\uff15\uff15\uff15", "-", "\uff10\uff11\uff19\uff19")),
    ("fw_tel_scheme", "\uff54\uff45\uff4c:0101"),
    ("fw_colon_tel", "tel\uff1a0101"),
    ("zwsp_inside_tel", "t\u200bel:0101"),
    ("zwsp_before_colon", "tel\u200b:0101"),
    ("shy_inside_tel", "t\u00adel:0101"),
    ("space_before_colon", "tel :0101"),
    ("zwsp_real_phone", _asm("415", "\u200b-", "867", "-", "5309")),
    ("zwsp_fictional_phone", _asm("555", "\u200b-", "0199")),
    ("endash_real_phone", _asm("415", "\u2013", "867", "\u2013", "5309")),
    ("emdash_real_phone", _asm("415", "\u2014", "867", "\u2014", "5309")),
    ("nbsp_real_phone", _asm("415", "\u00a0", "867", "\u00a0", "5309")),
    # F2: facetime/facetime-audio and word-boundary-evading scheme prefixes
    ("facetime_uri", "facetime:ops-desk"),
    ("facetime_audio_uri", "facetime-audio:0101"),
    ("underscore_prefixed_tel", "desk_tel:0101"),
    ("underscore_prefixed_sms", "ops_sms:0101"),
    ("digit_prefixed_tel", "1tel:0101"),
    # Side-Kick R1 [P1]: non-Cf Default_Ignorable_Code_Point invisibles & Zl/Zp
    ("cgj_in_tel", "t\u034fel:0101"),
    ("vs15_in_mailto", "m\ufe0eailto:ops-desk"),
    ("vs16_in_sms", "s\ufe0fms:0101"),
    ("mongolian_fvs1_in_tel", "t\u180bel:0101"),
    ("mongolian_fvs4_in_facetime", "f\u180facetime:ops-desk"),
    ("hangul_filler_in_facetime", "f\u3164acetime:ops-desk"),
    ("halfwidth_hangul_filler_in_sms", "s\uffa0ms:0101"),
    ("hangul_choseong_filler_in_tel", "t\u115fel:0101"),
    ("hangul_jungseong_filler_in_mailto", "m\u1160ailto:ops-desk"),
    ("khmer_inherent_in_tel", "t\u17b4el:0101"),
    ("vs17_supplement_in_tel", "t\U000E0100el:0101"),
    ("default_ignorable_in_dialable_phone", _asm("+1\u180b201\u034f", "555\ufe0e0199")),
    ("cgj_vs15_in_real_phone", _asm("415\u034f", "-", "867\ufe0e", "-", "5309")),
    ("hangul_filler_in_fictional_phone", _asm("555\u3164", "-", "0199")),
    ("line_sep_real_phone", _asm("415", "\u2028", "867", "\u2028", "5309")),
    ("para_sep_real_phone", _asm("415", "\u2029", "867", "\u2029", "5309")),
    ("line_sep_fictional_phone", _asm("555", "\u2028", "0199")),
    ("para_sep_fictional_phone", _asm("555", "\u2029", "0199")),
    ("line_sep_before_tel_colon", "tel\u2028:0101"),
    ("para_sep_before_sms_colon", "sms\u2029:0101"),
    ("line_sep_after_tel_colon", _asm("tel:\u2028+1201", "555", "0199")),
)

#: Ordinary institutional labels that must never be false-positive suppressed.
CLEAN_INSTITUTIONAL_LABELS: tuple[str, ...] = (
    "Hall 101",
    "Room 204B",
    "Building 555",
    "Weekdays 08:00-17:00",
    "Hotel: North Wing",
    "Motel: East Wing",
    "Hostel: South Annex",
    "Access — critical path",
    "Loop <Wing> & Annex",
    "José",
    "Jose\u0301",
    "Café Nord",
    "München Hall",
    "François Annex",
)


def _parse_0032_nodes() -> list[tuple[str, str, str]]:
    """Read `(node_id, node_type, label)` rows from the seeded 0032 campus graph."""
    sql = MIGRATION_0032.read_text(encoding="utf-8")
    match = re.search(
        r"INSERT INTO spine\.graph_nodes.*?CROSS JOIN \(VALUES(.*?)\) AS n\(",
        sql, re.S,
    )
    if match is None:
        raise AssertionError("could not locate graph_nodes VALUES block in 0032")
    return re.findall(
        r"\('([^']+)'\s*,\s*'([^']+)'\s*,\s*'([^']+)'",
        match.group(1),
    )


class _GraphStore:
    """Minimal zero-DB cursor/connection double for receipt_door and ride_back."""

    def __init__(
        self,
        *,
        nodes: dict[str, tuple[str, str]],
        base: str = "active",
        resolve: str = "owner_assigned",
        place_node: str = PLACE_NODE,
        owner_ref: str = ROLE_NODE,
        ask_leaf: str = "access.entrance",
    ):
        self.nodes = nodes
        self.base = base
        self.resolve = resolve
        self.place_node = place_node
        self.owner_ref = owner_ref
        self.ask_leaf = ask_leaf
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def cursor(self):
        return nullcontext(self)

    def execute(self, sql: str, args=()):
        self._rows = []
        if sql.startswith("SELECT set_config('app.tenant_id'"):
            self._rows = [(args[0],)]
        elif sql == "SELECT spine.current_tenant()":
            self._rows = [(TENANT,)]
        elif sql.startswith("SELECT release_id FROM graph.releases"):
            self._rows = [(RELEASE,)]
        elif sql.startswith("SELECT label FROM graph.nodes"):
            release_id, node_id, allowed_types = args
            node = self.nodes.get(node_id)
            if release_id == RELEASE and node is not None and node[0] in allowed_types:
                self._rows = [(node[1],)]
        elif sql.startswith("SELECT payload->'reached'"):
            self._rows = [([self.place_node], [], RELEASE)]
        elif sql.startswith("SELECT r.card_id, c.base, c.resolve"):
            self._rows = [(CARD, self.base, self.resolve, False, self.owner_ref)]
        elif "FROM spine.appeals a" in sql:
            self._rows = []
        elif sql.startswith("SELECT a.ask_id, a.card_id, a.leaf FROM spine.ride_back_asks"):
            self._rows = [(ASK, CARD, self.ask_leaf)]
        elif sql.startswith("SELECT t.synthetic, a.state IN ('sent', 'outcome_ambiguous')"):
            self._rows = [(True, True, True, False)]
        else:
            raise AssertionError(f"unexpected SQL in test double: {sql!r}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class ReceiptDoorPiiLabelsTest(unittest.TestCase):
    """Issue #2472: contact shapes and dialling URIs never reach public HTML."""

    def _get_receipt_html(self, store: _GraphStore) -> tuple[int, str]:
        env = {
            "SPINE_TENANT_ID": TENANT,
            "SPINE_RECEIPT_KEY": "test-receipt-key-2472",
            "SPINE_SESSION_SECRET": "test-session-secret-2472",
        }
        with (
            patch.dict(os.environ, env, clear=False),
            patch.object(api, "_conn", return_value=store),
            patch.object(api.access, "seal_page"),
            TestClient(api.app) as client,
        ):
            receipt = door.token(TENANT, REPORT)
            resp = client.get(f"/r/{receipt}")
            return resp.status_code, resp.text

    def test_role_rejects_every_dialling_uri_contact_and_pii_shape(self):
        for name, label in FORBIDDEN_LABELS:
            with self.subTest(shape=name):
                self.assertTrue(
                    pii.public_label_contact_kinds(label),
                    f"public_label_contact_kinds() must flag ({name})",
                )
                self.assertIsNone(
                    door._filled(door.SEATED["routed"], CLEAN_PLACE, label),
                    f"_filled() must withhold contact/URI role ({name})",
                )
                self.assertIsNone(
                    door._filled(door.SEATED["routed"], label, CLEAN_ROLE),
                    f"_filled() must withhold contact/URI place ({name})",
                )
                store = _GraphStore(nodes={ROLE_NODE: ("duty_seat", label)})
                self.assertIsNone(
                    door._role(store, ROLE_NODE),
                    f"_role() must withhold contact/URI shape ({name})",
                )

    def test_place_of_rejects_every_dialling_uri_contact_and_pii_shape(self):
        for name, label in FORBIDDEN_LABELS:
            with self.subTest(shape=name):
                store = _GraphStore(nodes={PLACE_NODE: ("building", label)})
                with self.assertRaises(PersonDataInNotice) as caught:
                    ride_back._place_of(store, TENANT, CARD)
                self.assertTrue(caught.exception.kinds)
                self.assertNotIn(
                    label, str(caught.exception),
                    "PersonDataInNotice must never echo the offending label",
                )

    def test_ride_back_page_and_words_refuse_contact_place_labels(self):
        for name, label in FORBIDDEN_LABELS:
            with self.subTest(shape=name):
                store = _GraphStore(
                    nodes={PLACE_NODE: ("entrance", label)},
                    base="active",
                    resolve="work_done",
                )
                self.assertIsNone(
                    ride_back.page(store, tenant_id=TENANT, token=PAGE_TOKEN),
                    f"ride_back.page() must refuse contact/URI place ({name})",
                )
                with self.assertRaises(PersonDataInNotice):
                    ride_back.words(store, tenant_id=TENANT, card_id=CARD)

    def test_public_receipt_html_never_leaks_contact_or_uri_role_labels(self):
        for name, label in FORBIDDEN_LABELS:
            with self.subTest(shape=name):
                store = _GraphStore(
                    nodes={
                        PLACE_NODE: ("building", CLEAN_PLACE),
                        ROLE_NODE: ("duty_seat", label),
                    },
                    base="active",
                    resolve="owner_assigned",
                )
                code, body = self._get_receipt_html(store)
                self.assertEqual(code, 200)
                self.assertIn(door.DRAFTS["routed"], body)
                self.assertNotIn(label, body)
                self.assertNotIn("Your report about", body)

    def test_public_receipt_html_never_leaks_contact_or_uri_place_labels(self):
        for name, label in FORBIDDEN_LABELS:
            with self.subTest(shape=name):
                store = _GraphStore(
                    nodes={
                        PLACE_NODE: ("building", label),
                        ROLE_NODE: ("duty_seat", CLEAN_ROLE),
                    },
                    base="active",
                    resolve="owner_assigned",
                )
                code, body = self._get_receipt_html(store)
                self.assertEqual(code, 200)
                self.assertIn(door.DRAFTS["routed"], body)
                self.assertNotIn(label, body)
                self.assertNotIn("Your report about", body)

    def test_public_receipt_html_withholds_contact_place_across_other_seated_states(self):
        contact_place = _asm("tel:", "555", "-0199")
        for key, base, resolve in (
            ("received", "received", "none"),
            ("done", "active", "work_done"),
            ("closed_verified", "resolved", "verified_resolved"),
        ):
            with self.subTest(state=key):
                store = _GraphStore(
                    nodes={PLACE_NODE: ("building", contact_place)},
                    base=base,
                    resolve=resolve,
                )
                code, body = self._get_receipt_html(store)
                self.assertEqual(code, 200)
                self.assertIn(door.DRAFTS[key], body)
                self.assertNotIn(contact_place, body)

    def test_clean_institutional_labels_render_seated_sentence_on_receipt_html(self):
        store = _GraphStore(
            nodes={
                PLACE_NODE: ("building", CLEAN_PLACE),
                ROLE_NODE: ("duty_seat", CLEAN_ROLE),
            },
            base="active",
            resolve="owner_assigned",
        )
        code, body = self._get_receipt_html(store)
        self.assertEqual(code, 200)
        expected = (
            f"<p>Your report about {CLEAN_PLACE} has been given to "
            f"{CLEAN_ROLE}.</p>"
        )
        self.assertIn(expected, body)

    def test_clean_institutional_positive_controls_never_false_positive(self):
        for label in CLEAN_INSTITUTIONAL_LABELS:
            with self.subTest(label=label):
                store = _GraphStore(
                    nodes={
                        PLACE_NODE: ("building", label),
                        ROLE_NODE: ("duty_seat", label),
                    },
                    base="active",
                    resolve="owner_assigned",
                )
                self.assertEqual(door._role(store, ROLE_NODE), label)
                self.assertEqual(ride_back._place_of(store, TENANT, CARD), label)
                code, body = self._get_receipt_html(store)
                self.assertEqual(code, 200)
                self.assertNotIn(door.DRAFTS["routed"], body)

    def test_filled_refuses_two_pass_slot_substitution_synthesis(self):
        cases = (
            (
                "phone_synthesis",
                _asm("Annex ", "415", "-", "867", "-{owner role}"),
                "5309",
                _asm("415", "-", "867", "-", "5309"),
            ),
            (
                "tel_uri_synthesis",
                "Annex tel{owner role}",
                ":0101",
                "tel:0101",
            ),
            (
                "reverse_role_brace_injection",
                "Aspen Hall",
                "Desk {place}",
                "{place}",
            ),
        )
        for name, place, role, synthesized in cases:
            with self.subTest(case=name):
                self.assertIsNone(
                    door._filled(door.SEATED["routed"], place, role),
                    f"_filled() must refuse brace/synthesis payload ({name})",
                )
                store = _GraphStore(
                    nodes={
                        PLACE_NODE: ("building", place),
                        ROLE_NODE: ("duty_seat", role),
                    },
                    base="active",
                    resolve="owner_assigned",
                )
                code, body = self._get_receipt_html(store)
                self.assertEqual(code, 200)
                self.assertIn(door.DRAFTS["routed"], body)
                self.assertNotIn(synthesized, body)
                self.assertNotIn("Your report about", body)

    def test_all_0032_seeded_campus_graph_labels_pass_without_false_positives(self):
        nodes = _parse_0032_nodes()
        self.assertEqual(len(nodes), 22)
        node_map = {nid: (ntype, label) for nid, ntype, label in nodes}

        for nid, ntype, label in nodes:
            with self.subTest(node_id=nid, node_type=ntype):
                self.assertEqual(pii.non_fictional_pii(label), [])
                self.assertFalse(pii.addresses_a_person(label))

                if ntype in door.ROLE_TYPES:
                    store = _GraphStore(nodes=node_map, owner_ref=nid)
                    self.assertEqual(door._role(store, nid), label)
                if ntype in NAMEABLE:
                    store = _GraphStore(nodes=node_map, place_node=nid)
                    self.assertEqual(ride_back._place_of(store, TENANT, CARD), label)

        # End-to-end check on a seeded (place, duty_seat) pair from 0032
        store = _GraphStore(
            nodes=node_map,
            place_node="entr-aspen-west",
            owner_ref="seat-doors-access",
            base="active",
            resolve="owner_assigned",
        )
        code, body = self._get_receipt_html(store)
        self.assertEqual(code, 200)
        self.assertIn(
            "<p>Your report about Aspen west entrance has been given to "
            "Doors and access duty desk.</p>",
            body,
        )


if __name__ == "__main__":
    unittest.main()
