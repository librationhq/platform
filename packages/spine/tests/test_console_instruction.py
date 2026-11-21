"""D-086 PIECE 3 — THE OPERATOR'S OWN SENTENCE, AND THE COLUMN THAT HAD NO
WRITER.

`spine.notices.instruction` landed with 0106: the column, its visible-line
CHECKs, the `ENABLE ALWAYS` trigger that seals it after approval, the ruled
`{instruction}` fill in `notify/templates.py::render_body`, and its place
inside `artifact_hash` before the signature. **Nothing had ever written to
it** — measured on this tree before this module existed: no `SET
instruction`, no route, no caller anywhere outside the tests. So the one
sentence in a member-facing notice that a MACHINE MAY NOT AUTHOR had no way
for a human to author it either.

`POST /api/console/notices/{id}/instruction` is that writer, and this file is
what holds it. The founder's ruling behind it is A45 Q1(a) (the sitting of
2026-08-20): *"an OPERATOR-TYPED instruction slot — a NAMED HUMAN types the
instruction into a declared slot, shown in the draft well, signed for at
approval"*, and `A45_NOTICE_TEMPLATES_v2.md`'s law 2, QUOTED WHOLE because
its middle is load-bearing — *"THE TYPIST IS A NAMED HUMAN. The console's
draft well gains the field; the operator's seat is the author; the text is
shown in the well exactly as it will render; the sign act signs it. The
machine never fills it."* **THE FIELD IS ORDERED; only its words are open.**

**WHAT THIS FILE HOLDS, and each is a different failure:**

  1. the line lands in the column and comes back through the console READ,
     inside the words the notice will actually send;
  2. **the typist is the SESSION's**, and a body that names one is refused
     rather than silently re-attributed;
  3. `null` CLEARS, and a cleared slot renders the founder's v1 bytes
     exactly — the ruled fill, driven;
  4. the guard chain, each leg RED-first: a blank line · person-data in the
     typed text · a brace the one-pass law will not substitute · a line
     longer than 0106's ceiling;
  5. **the write and the render are ONE TRANSACTION** — a refused render
     leaves the column exactly as it was, so no operator can strand a notice
     whose own words no longer render;
  6. **a signed notice's words do not move**, in 0106's own sentence, and
     the column is unchanged after the refusal.

No new container beyond the one `db_util` already stands up for this module;
it rides `evals/statespec_shards.py`'s auto-discovery like its siblings.
"""
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api.console_api import (  # noqa: E402
    InstructionIn, console_set_notice_instruction)
from packages.spine.api.session import require_operator  # noqa: E402
from packages.spine.console.notice_read import read_notices  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.templates import render_body  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "console-instruction-graph/v1"
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
#: The seeded sandbox password (migration 0092, documented there in the open).
PW = "meridian-sandbox"
SEAT = "dean-rivera"
#: A fictional line in the fictional register — what an operator would really
#: type, and short enough to clear AC-7's ≤ 20 words.
LINE = "Use the Hargrove Hall entrance until this is cleared."
#: A body nothing can ever agree with — what a re-rendering read returns
#: while the renderer is patched (the fold into the SIGNED witness below).
POISON = "☠ THE CONSOLE READ RE-RENDERED THIS NOTICE ☠"


def _asm(*parts: str) -> str:
    """Join fragments so this source file carries no literal person-data —
    `test_fictional_register.py` scans the whole tree, and a real-looking
    number typed here would be a violation of the very register these
    witnesses drive. `test_pii.py`'s own helper, one file over, for the same
    reason. The value is real-looking at RUN time; the source is clean."""
    return "".join(parts)


#: 555 but OUTSIDE 555-01xx, so `pii.non_fictional_pii` classes it `phone` —
#: the shape `test_pii.py` uses to prove the register refuses a lookalike.
_REAL_PHONE = _asm("212", "-", "555", "-", "4242")
#: The dirty line an operator could really type: the instruction slot is the
#: one field in a member-facing notice whose text a machine did not write, so
#: it is the one field where a human can put a real person's number.
DIRTY = f"Call the site lead on {_REAL_PHONE} first."


class InstructionRoute(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        from packages.spine.tests.app_role_fixture import install_app_login
        os.environ["SPINE_DATABASE_URL"] = install_app_login(cls)
        os.environ["SPINE_TENANT_ID"] = T1
        # A FIXED signing secret so sign-in is deterministic (the reason
        # `test_console_approve.py` records: unset, the module signs with an
        # ephemeral per-run key).
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (D-086 piece "
                "3)','2026-08-12','the instruction campus') "
                "ON CONFLICT DO NOTHING", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"instr"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,"
                "'space-instr-1','space','Cadwell Commons','asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.client.cookies.clear()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    # ── fixtures ────────────────────────────────────────────────────────────
    def _drafted(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-instr-1','residence',"
                    "%s,'sis.housing',%s,%s)",
                    (T1, f"in-{card[:8]}-{i}", NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=["space-instr-1"],
                                   owner_ref="ops-lead", now=NOW)
        return card, drafted["notice_id"]

    def _sign_in(self, handle=SEAT, password=PW):
        self.client.cookies.clear()
        return self.client.post("/api/console/session/login",
                                json={"handle": handle, "password": password})

    def _type(self, notice, **body):
        return self.client.post(
            f"/api/console/notices/{notice}/instruction", json=body)

    def _stored(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT instruction FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s", (T1, notice))
            return cur.fetchone()[0]

    # ── 1 · the line lands, and it is IN the words the notice sends ─────────
    def test_a_NAMED_HUMAN_types_the_line_and_the_READ_shows_it(self):
        card, notice = self._drafted()
        self._sign_in()
        r = self._type(notice, line=LINE)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["typed_by"], SEAT,
                         "the route did not name the SESSION's operator as "
                         "the author of the one human sentence in the notice")
        self.assertEqual(self._stored(notice), LINE)
        words = read_notices(self.conn, tenant_id=T1,
                             card_id=card).notices[0].words
        self.assertEqual(words.instruction, LINE)
        self.assertIn(LINE, words.body,
                      "the typed line is not in the words this notice sends "
                      "— the field would be writing to a column nobody reads")

    def test_the_TYPIST_CANNOT_BE_NAMED_BY_THE_BODY(self):
        """The covenant point, not a validation nicety. On the act whose
        whole meaning is WHO WROTE THIS SENTENCE, quietly discarding a
        client's stated author and attributing to whoever holds the cookie is
        the reinterpretation the covenant distrusts."""
        card, notice = self._drafted()
        self._sign_in()
        r = self._type(notice, line=LINE, typed_by="somebody-else")
        self.assertEqual(r.status_code, 422, r.text)
        self.assertIsNone(self._stored(notice),
                          "a refused body still wrote the line")
        # …and the dependency is asserted STRUCTURALLY, so a later hand
        # cannot make the author a parameter: there is no such parameter.
        import inspect
        sig = inspect.signature(console_set_notice_instruction)
        self.assertIs(sig.parameters["operator"].default.dependency,
                      require_operator,
                      "the author is no longer the session's witnessed seat")
        self.assertEqual(
            {"notice_id", "body", "operator"}, set(sig.parameters),
            "a parameter appeared that a client could bind an author to")

    def test_NO_SESSION_is_a_401_and_nothing_is_written(self):
        card, notice = self._drafted()
        r = self._type(notice, line=LINE)
        self.assertEqual(r.status_code, 401, r.text)
        self.assertIsNone(self._stored(notice))

    # ── 2 · `null` clears, and a cleared slot renders HIS v1 bytes ──────────
    def test_NULL_CLEARS_and_the_body_returns_to_the_RATIFIED_BYTES(self):
        """A45 v2 / council 5 ruling 4: *"an EMPTY slot renders NOTHING — the
        sentence is omitted entirely, never a blank, and the body reads
        exactly as ratified in v1."* Driven as a round trip, so the claim is
        about BYTES and not about a `None`."""
        card, notice = self._drafted()
        before = render_body(self.conn, tenant_id=T1, notice_id=notice)
        self._sign_in()
        self.assertEqual(self._type(notice, line=LINE).status_code, 200)
        with_line = render_body(self.conn, tenant_id=T1, notice_id=notice)
        self.assertNotEqual(before, with_line, "the typed line changed no "
                            "byte of the body — the slot is not being filled")
        r = self._type(notice, line=None)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIsNone(self._stored(notice), "null did not clear")
        self.assertEqual(
            before, render_body(self.conn, tenant_id=T1, notice_id=notice),
            "a cleared instruction did not return the body to the bytes the "
            "founder ratified — an empty slot must render NOTHING, not a "
            "blank")

    # ── 3 · the guard chain, each leg its own failure ──────────────────────
    def test_a_BLANK_line_is_REFUSED_and_null_is_the_way_to_clear(self):
        card, notice = self._drafted()
        self._sign_in()
        for blank in ("", "   ", "​"):
            with self.subTest(blank=blank):
                r = self._type(notice, line=blank)
                self.assertEqual(r.status_code, 422, r.text)
                self.assertIsNone(self._stored(notice))

    def test_PERSON_DATA_in_the_typed_line_is_REFUSED_VALUE_FREE(self):
        """The fictional-only register (`pii.py`), over the one field in the
        system whose text a machine did not write. The refusal names the KIND
        and never the value — a value echoed back into a response commits the
        leak the guard exists to prevent."""
        card, notice = self._drafted()
        self._sign_in()
        r = self._type(notice, line=DIRTY)
        self.assertEqual(r.status_code, 422, r.text)
        detail = r.json()["detail"]
        self.assertIn("phone", detail)
        self.assertNotIn(_REAL_PHONE, detail,
                         "the refusal echoed the value it refused")
        self.assertIsNone(self._stored(notice))

    def test_person_data_is_refused_WHERE_THE_BODY_NEVER_CARRIES_THE_LINE(self):
        """**WHY THE DRAFT-SIDE LINT IS NOT THE RENDER SCAN AGAIN, DRIVEN —
        and the witness above CANNOT tell the two apart, which is why this
        one exists.** Measured: with `notice-templates/v2` in force the
        finished body contains the typed line, so `render_body`'s own scan
        refuses a dirty line and the sibling witness passes even with the
        draft-side lint removed.

        A `notice-templates/v1` notice declares NO `{instruction}` slot: the
        typed line is never substituted, so no finished-body scan can ever
        see it — and it still enters `artifact_hash` at the signature
        (`compose.rendering_artifact` carries `instruction` into the sealed
        bytes). Without the draft-side lint, a real phone number is sealed
        into an append-only artifact having passed no scan at all.
        """
        card, notice = self._drafted()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET template_release = "
                        "'notice-templates/v1' WHERE tenant_id = %s AND "
                        "notice_id = %s", (T1, notice))
        self._sign_in()
        # THE CONTROL ON THE CONTROL: prove this notice's body really does
        # not carry the typed line, or the refusal below could be the render
        # scan again wearing this test's name.
        self.assertEqual(self._type(notice, line=LINE).status_code, 200)
        self.assertNotIn(
            LINE, render_body(self.conn, tenant_id=T1, notice_id=notice),
            "the v1 fixture DOES carry the typed line into its body, so this "
            "witness is the render scan again and proves nothing new")
        r = self._type(notice, line=DIRTY)
        self.assertEqual(r.status_code, 422, r.text)
        self.assertIn("phone", r.json()["detail"])
        self.assertEqual(LINE, self._stored(notice),
                         "person-data reached a column whose value is sealed "
                         "into an artifact and scanned by nothing")

    def test_a_BRACE_in_the_typed_line_ROLLS_THE_WRITE_BACK(self):
        """**THE ONE-PASS LAW REACHES THE TYPED TEXT** (`templates.render`: a
        slot VALUE can never BECOME a slot marker; a leftover brace refuses
        after the pass). The point held here is the TRANSACTION: the line is
        written, the render refuses, and the column comes back UNCHANGED — an
        operator cannot leave a notice whose own words no longer render."""
        card, notice = self._drafted()
        self._sign_in()
        self.assertEqual(self._type(notice, line=LINE).status_code, 200)
        r = self._type(notice, line="Meet at the {place} door.")
        self.assertEqual(r.status_code, 422, r.text)
        self.assertEqual(
            LINE, self._stored(notice),
            "the refused line was written anyway — the write and the render "
            "are not one transaction, so a notice can be left unwordable")
        # and the notice still renders, with the line that was lawful.
        self.assertIn(LINE, render_body(self.conn, tenant_id=T1,
                                        notice_id=notice))

    def test_a_line_PAST_0106s_CEILING_is_refused_at_the_edge(self):
        card, notice = self._drafted()
        self._sign_in()
        r = self._type(notice, line="a" * 513)
        self.assertEqual(r.status_code, 422, r.text)
        self.assertIsNone(self._stored(notice))
        # 512 exactly is lawful — the ceiling is a ceiling, not a fence one
        # character early. (`a`*512 renders as one long word; the READABILITY
        # floor over the typed line is A45 v2's law 4 and is NOT built here —
        # it is reported as owed, not silently assumed.)
        self.assertEqual(self._type(notice, line="a" * 512).status_code, 200)

    def test_a_CONTROL_CHARACTER_is_refused_at_the_MODEL(self):
        with self.assertRaises(ValueError):
            InstructionIn(line="two\nlines")

    # ── 4 · the refusals that are about WHICH notice ───────────────────────
    def test_an_UNSEEN_notice_is_the_same_FLAT_miss_as_a_fabricated_one(self):
        card, notice = self._drafted()
        self._sign_in()
        absent = "00000000-0000-4000-8000-00000000dead"
        r = self._type(absent, line=LINE)
        self.assertEqual(r.status_code, 404, r.text)
        self.assertNotIn(absent, r.json()["detail"],
                         "the refusal echoes the id back at the caller")

    # ── 5 · A SIGNED NOTICE'S WORDS DO NOT MOVE — 0106, in its own words ───
    def test_a_SIGNED_notices_words_CANNOT_BE_RETYPED(self):
        """**THE SEAL, FROM THE ROUTE'S SIDE.** D-086 (2): *"any change to
        CONTENT after approval invalidates it."* The route holds no state
        list of its own — 0106's `ENABLE ALWAYS` trigger is the one home of
        that law — so this drives the trigger through the route and checks
        that its sentence comes out and that the column did not move."""
        card, notice = self._drafted()
        self._sign_in()
        self.assertEqual(self._type(notice, line=LINE).status_code, 200)
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref=SEAT,
                        reason="the outage affects Cadwell Commons")
        r = self._type(notice, line="Something else entirely now.")
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("what a named human signed", r.json()["detail"],
                      "the refusal is not 0106's own sentence")
        self.assertEqual(LINE, self._stored(notice),
                         "the signed line moved under the signature")
        # AND THE WORDS THE READ SHOWS ARE STILL THE SIGNED ONES.
        # FOLDED (ruling 99's deletion batch) from
        # `test_console_notices.ConsoleNoticesTest.test_a_SIGNED_notice_reads_the_ARTIFACT_BYTES_not_a_rendering`
        # and
        # `test_console_notices.ConsoleNoticesTest.test_the_read_NEVER_RE_RENDERS_a_notice_that_was_SIGNED`:
        # the words are the signed artifact's own bytes, never a rendering.
        # The renderer is POISONED, so a read that re-renders comes back
        # poisoned; the control is an unsigned notice, which MUST come back
        # from the renderer, or the patch never reached the read.
        control_card, _ = self._drafted()
        with mock.patch("packages.spine.console.notice_read.render_body",
                        return_value=POISON) as renderer:
            words = read_notices(self.conn, tenant_id=T1,
                                 card_id=card).notices[0].words
            renders_for_the_signed = renderer.call_count
            unsigned = read_notices(self.conn, tenant_id=T1,
                                    card_id=control_card).notices[0].words
        self.assertEqual(words.source, "signed_artifact")
        self.assertIn(LINE, words.body)
        self.assertIsNone(words.refusal)
        self.assertEqual(0, renders_for_the_signed,
                         "the read re-rendered a notice whose words were "
                         "already signed — the artifact is the only lawful "
                         "source there (D-086 (2))")
        with self.conn.cursor() as cur:
            cur.execute("SELECT a.artifact->>'rendered_body' FROM "
                        "spine.approvals a JOIN spine.notices n "
                        "ON n.approval_id = a.approval_id "
                        "WHERE n.tenant_id = %s AND a.tenant_id = %s "
                        "AND n.notice_id = %s", (T1, T1, notice))
            self.assertEqual(words.body, cur.fetchone()[0],
                             "the read's body is not the sealed artifact's "
                             "— the well would show one thing and the wire "
                             "carry another")
        self.assertEqual(POISON, unsigned.body,
                         "the patch never reached the read, so the leg "
                         "above proved nothing")


if __name__ == "__main__":
    unittest.main()
