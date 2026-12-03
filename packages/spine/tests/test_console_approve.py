"""THE HUMAN'S SEAT · APPROVALS HOLD-TO-SIGN — the witnessed approver.

**THE BOUNDARY THIS ARC CLOSES.** `record_approval` has always taken
`approver_ref` as an ARGUMENT the caller supplies (the C1 door's F1), and its
own comment admits *"no tenant-registry table exists yet, so membership cannot
be verified here"*. Every production caller before this route passed a
hard-coded string. The approve route derives the approver from
`operator.handle` — the SESSION, resolved from the signed cookie against the
directory — so the named human on the sealed `notice.approved` event is one
the SYSTEM WITNESSED. §5.6's *"a named human decides who a machine may
reach"*, made provable rather than asserted.

**AND THE SHOWN COUNT IS THE BOUND COUNT.** `record_approval` DERIVES the
newest snapshot of the notice's own lineage (0086) and binds it; the console
shows the recipient_count of the row that same derivation returns
(`notice_read.py` reads `compose.NEWEST_SNAPSHOT` — one home, so there is no
place for the shown and the bound to disagree). The P1-1 falsehood — an
approver shown 3 while the notice's audience was 400 — is refused here on the
READ side too, and the cross-lineage witness below is the one that catches it.

**MODULE-LEVEL NOTE — RUN THIS FILE DIRECTLY, NOT THE SHARDED ORACLE.**
`/tmp/spine-shard-gate.lock` was held while this was built, so
`evals/run_evals.py` was not run; this module was exercised on its own
(`SPINE_TEST_WORKER=250 python -m unittest packages.spine.tests.
test_console_approve -v`). It is auto-discovered by `evals/statespec_shards.py`
(`GLOB = "test*.py"`) and rides the gate the moment the lock lifts, with zero
edits to `evals/`.
"""
import inspect
import os
import pathlib
import sys
import threading
import time
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api.console_api import (  # noqa: E402
    ApproveIn, console_approve_notice)
from packages.spine.api.session import require_operator  # noqa: E402
from packages.spine.console.notice_read import read_notices  # noqa: E402
from packages.spine.notify.compose import (  # noqa: E402
    compose_notice, reviewed_digest, signing_artifact)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.token import issue_token, load_token  # noqa: E402
from packages.spine.reasons import has_visible_character  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "console-approve-graph/v1"
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
#: The seeded sandbox password (migration 0092, documented there in the open).
PW = "meridian-sandbox"
#: The two seeded seats this file signs in as — both FICTIONAL (0092).
SEAT = "dean-rivera"
OTHER_SEAT = "ops-lead"
#: #493's typed line: an operator's instruction, fictional.
LINE = "Use the east entrance until the opener is fixed."


def shown_digest(client, notice):
    """#493: what an approval through the route sends: the `reviewed_digest`
    the case room's read serves for this notice, read through the route
    first by the signed-in `client` (`None` where the read serves none).
    Shared by every module that approves through the route."""
    with psycopg.connect(db_util.DSN, autocommit=True) as c:
        card = c.execute("SELECT card_id::text FROM spine.notices WHERE "
                         "notice_id = %s", (str(notice),)).fetchone()[0]
    r = client.get(f"/api/console/cards/{card}/notices")
    assert r.status_code == 200, r.text
    return next(n["reviewed_digest"] for n in r.json()["notices"]
                if n["notice_id"] == str(notice))


class ApproveRoute(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        # A FIXED signing secret so sign-in is deterministic (test_session.py's
        # reason: unset, the module signs with an ephemeral per-run key).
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
                "ratified_at, note) VALUES (%s,'graph','founder (hold-to-"
                "sign)','2026-08-12','the approve campus') "
                "ON CONFLICT DO NOTHING", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"approve"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,"
                "'space-approve-1','space','Cadwell Commons','asserted_fact',"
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
    def _drafted(self, people=3):
        """A card with `people` members and a DRAFT notice over them. The
        assessed recipient_count comes back from `assess_and_draft` itself, so
        the shown/bound witnesses compare against the engine's own number and
        never against one this file invented."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for i in range(people):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-approve-1','residence',"
                    "%s,'sis.housing',%s,%s)",
                    (T1, f"ap-{card[:8]}-{i}", NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=["space-approve-1"],
                                   owner_ref="ops-lead", now=NOW)
        return card, drafted["notice_id"], drafted["recipient_count"]

    def _sign_in(self, handle=SEAT, password=PW):
        self.client.cookies.clear()
        return self.client.post("/api/console/session/login",
                                json={"handle": handle, "password": password})

    def _approve(self, notice, card=None, **body):
        """Approve as the case room does (#493): read the card's notices
        first and send the digest of what was read, unless the caller names
        one."""
        if card is not None and "reviewed_digest" not in body:
            body["reviewed_digest"] = self._reviewed(card, notice)
        return self.client.post(f"/api/console/notices/{notice}/approve",
                                json=body)

    def _notice_row(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, approval_id FROM spine.notices "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice))
            return cur.fetchone()

    def _seals(self, card, literal="notice.approved"):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s AND literal = %s",
                        (T1, card, literal))
            return [r[0] for r in cur.fetchall()]

    # ── 1 · the payoff: the sealed approver is the SESSION's ────────────────
    def test_the_route_APPROVES_and_the_SEAL_NAMES_THE_SESSION_OPERATOR(self):
        """**THE ACT THIS ARC EXISTS FOR.** A named human, at their seat,
        approves a notice with their own hand — and the permanent record names
        the human the SYSTEM witnessed, not a string a caller supplied. RED
        before the route existed (404, no such path)."""
        card, notice, _ = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        r = self._approve(notice, card,
                          reason="the outage affects Cadwell Commons")
        self.assertEqual(r.status_code, 200, r.text)

        state, approval_id = self._notice_row(notice)
        self.assertEqual(state, "approved")
        self.assertIsNotNone(approval_id,
                             "§5.6's schema lock: an approved notice with a "
                             "NULL approval_id is a notice that may fly with "
                             "no human behind it")
        self.assertEqual(r.json()["approval_id"], str(approval_id))

        with self.conn.cursor() as cur:
            cur.execute("SELECT approver_ref, reason, snapshot_digest "
                        "FROM spine.approvals WHERE tenant_id = %s AND "
                        "approval_id = %s", (T1, approval_id))
            approver_ref, reason, digest = cur.fetchone()
        self.assertEqual(approver_ref, SEAT,
                         "the approval row does not name the SESSION operator "
                         "— the approver is still a caller's string")
        self.assertIn("Cadwell Commons", reason)
        self.assertIsNotNone(digest, "the approval bound no snapshot")

        seals = self._seals(card)
        self.assertEqual(len(seals), 1, "the act did not seal")
        self.assertEqual(seals[0]["_actor"], {"type": "human", "ref": SEAT},
                         "the sealed actor is not the witnessed human — a "
                         "verifier would read a PERSON who never signed")
        self.assertEqual(seals[0]["approval_id"], str(approval_id))

    def test_the_approver_is_the_SESSION_seat_not_the_first_seat(self):
        """A DIFFERENT seat signs in and the seal follows the session — proof
        the name tracks the cookie rather than a constant that happens to
        match. A stuck-`dean-rivera` route passes the test above and fails
        this one."""
        card, notice, _ = self._drafted()
        self.assertEqual(self._sign_in(handle=OTHER_SEAT).status_code, 200)
        self.assertEqual(
            self._approve(notice, card, reason="second seat").status_code, 200)
        self.assertEqual(self._seals(card)[0]["_actor"]["ref"], OTHER_SEAT)

    # ── 2 · the refusals, each its own honest answer ────────────────────────
    def test_a_body_that_NAMES_AN_APPROVER_is_REFUSED_not_reinterpreted(self):
        """The withdraw lesson, taken as the house posture: a body smuggling
        an approver is REFUSED (extra=forbid → 422), never silently dropped
        and re-attributed to the session operator. On the act whose whole
        point is WHO signed, quiet reinterpretation is the defect."""
        card, notice, _ = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        r = self._approve(notice, card, reason="signed",
                          approver_ref="ghost-in-the-body")
        self.assertEqual(r.status_code, 422, r.text)
        self.assertEqual(self._notice_row(notice)[0], "draft")
        self.assertEqual(self._seals(card), [],
                         "a refused approval still sealed an event")

    def test_NO_SESSION_refuses_401_and_A_MACHINE_CANNOT_APPROVE(self):
        """No cookie → the acting-plane guard's flat 401, before any notice is
        touched. **There is no machine path to an approval**: the route is the
        only writer of `notices.state='approved'` this API exposes, and it
        carries `require_operator`. The dependency is asserted STRUCTURALLY
        below, because a route that merely happens to 401 today could be
        un-guarded by an edit no behavioural test would catch."""
        card, notice, _ = self._drafted()
        # no session can read the case room, so the digest is read where the
        # route reads it (#493: the body is whole; only the session is not)
        digest = read_notices(self.conn, tenant_id=T1,
                              card_id=card).notices[0].reviewed_digest
        r = self._approve(notice, reason="no session", reviewed_digest=digest)
        self.assertEqual(r.status_code, 401, r.text)
        self.assertEqual(self._notice_row(notice)[0], "draft",
                         "an unwitnessed caller moved a notice")

        # THE HANDLER'S OWN SIGNATURE, not the router's internals: the operator
        # comes from `Depends(require_operator)`, and NO parameter exists that
        # a body, query or path could bind an approver to. Read off the
        # function so this survives a FastAPI version that changes how included
        # routers are stored (0.141 wraps them in `_IncludedRouter`).
        sig = inspect.signature(console_approve_notice)
        self.assertIs(sig.parameters["operator"].default.dependency,
                      require_operator,
                      "the approve route is not behind the acting-plane guard "
                      "— ONLY a named human approves")
        self.assertEqual(
            [p for p in sig.parameters if "approver" in p], [],
            "the handler has a parameter a caller could bind an approver to")
        self.assertEqual(ApproveIn.model_config.get("extra"), "forbid",
                         "the approve body does not FORBID extras — a "
                         "smuggled approver would be silently dropped")

    def test_a_BLANK_reason_refuses_422(self):
        """§5.6 has the approval carry a RECORDED REASON. `Field(min_length=1)`
        refuses ""; this refuses the whitespace one space over."""
        card, notice, _ = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._approve(notice, card, reason="   ").status_code,
                         422)
        self.assertEqual(self._approve(notice, card, reason="").status_code,
                         422)
        self.assertEqual(self._notice_row(notice)[0], "draft")
        self.assertEqual(self._seals(card), [])

    def test_a_NON_APPROVABLE_state_refuses_409_and_never_RE_SIGNS(self):
        """The CAS (compose.py:550): an approval MOVES a draft or a re-touched
        `pending_approval`. Re-signing something already in flight would record
        a ceremony that did not happen — 409, a wrong-state conflict, distinct
        from the missing-record 404."""
        card, notice, _ = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        # the double press: both carry the digest she read before the first
        read = self._reviewed(card, notice)
        self.assertEqual(self._approve(notice, reason="first",
                                       reviewed_digest=read).status_code, 200)
        again = self._approve(notice, reason="second", reviewed_digest=read)
        self.assertEqual(again.status_code, 409, again.text)
        self.assertEqual(len(self._seals(card)), 1,
                         "a refused re-approval sealed a second ceremony")

    def test_a_MISSING_or_CROSS_TENANT_notice_is_the_FLAT_404(self):
        """A fabricated id and a notice this seat cannot see answer ONE flat
        sentence — never 409 'wrong state', which would make the route an
        enumeration oracle for which notice ids exist."""
        self.assertEqual(self._sign_in().status_code, 200)
        # nothing to read: a well-formed digest, so only the miss answers
        r = self._approve(str(uuid.uuid4()), reason="ghost",
                          reviewed_digest="0" * 64)
        self.assertEqual(r.status_code, 404, r.text)
        self.assertIn("does not say which", r.json()["detail"])

    # ── 3 · SHOWN == BOUND ──────────────────────────────────────────────────
    def test_the_SHOWN_count_is_the_count_the_approval_BINDS(self):
        """**THE CONSEQUENCE-IN-PEOPLE IS THE REAL NUMBER** (§5.2's law: every
        send states its human consequence in PEOPLE beside the button). The
        count the case-room shows before the hold is the recipient_count of
        the snapshot `record_approval` then binds — read, approve, and the
        sealed artifact carries the same number."""
        card, notice, assessed = self._drafted(people=4)
        shown = read_notices(self.conn, tenant_id=T1,
                             card_id=card).notices[0].recipient_count
        self.assertEqual(shown, assessed,
                         "the surface would show a count the engine never "
                         "assessed")
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._approve(notice, card, reason="bound").status_code,
                         200)
        with self.conn.cursor() as cur:
            cur.execute("SELECT a.artifact FROM spine.approvals a "
                        "JOIN spine.notices n ON n.approval_id = a.approval_id "
                        "WHERE n.tenant_id = %s AND n.notice_id = %s",
                        (T1, notice))
            artifact = cur.fetchone()[0]
        self.assertEqual(artifact["recipient_count"], shown,
                         "the human signed over a different number than the "
                         "one they were shown — P0-1's falsehood restored")

    def test_the_shown_count_is_THIS_NOTICE_S_LINEAGE_not_the_card_s(self):
        """**THE P1-1 DEFECT, REFUSED ON THE READ SIDE.** A confession seals a
        SECOND snapshot on the same card — the people a human named as harmed.
        `record_approval` derives the newest snapshot OF THIS NOTICE'S KIND, so
        an ordinary notice binds the ordinary audience; a card-wide `LIMIT 1`
        on the read would show the approver the CONFESSION's 3 while the
        approval bound 400. Sabotaging `notice_read`'s lineage filter turns
        this red."""
        card, notice, assessed = self._drafted(people=4)
        with self.conn.cursor() as cur:
            # A harm_correction snapshot sealed AFTER the ordinary one, with a
            # deliberately different count. Inserted directly: this is a READ
            # witness and it owns its fixture (test_console_notices.py's
            # precedent for delivery rungs), and the C1a confession path that
            # writes one in production is not this arc's.
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count, harm_correction) "
                "VALUES (%s,%s,'criteria/v1',%s,%s,'{}',%s,true)",
                (T1, card, RELEASE, b"\x00" * 32, assessed + 97))
        shown = read_notices(self.conn, tenant_id=T1,
                             card_id=card).notices[0].recipient_count
        self.assertEqual(shown, assessed,
                         "the ordinary notice showed the CONFESSION's count — "
                         "the approver would be shown one audience and bind "
                         "another")
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(
            self._approve(notice, card, reason="lineage").status_code, 200)
        with self.conn.cursor() as cur:
            cur.execute("SELECT a.artifact FROM spine.approvals a "
                        "JOIN spine.notices n ON n.approval_id = a.approval_id "
                        "WHERE n.tenant_id = %s AND n.notice_id = %s",
                        (T1, notice))
            self.assertEqual(cur.fetchone()[0]["recipient_count"], shown)

    def test_a_notice_the_surface_cannot_count_says_NOTHING_never_zero(self):
        """DON'T 6 / the silent-zero law: a lineage with no sealed assessment
        reads `None`, not `0`. "0 phones will ring" over an audience nobody
        assessed is the machine inventing a consequence."""
        card, notice, _ = self._drafted()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET harm_correction = true "
                        "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
        n = read_notices(self.conn, tenant_id=T1, card_id=card).notices[0]
        self.assertIsNone(n.recipient_count,
                          "the read invented a count for a lineage that has "
                          "no sealed assessment")

    # ── 4 · the three locks still hold, with the witnessed human as lock 1's
    #        named approver ────────────────────────────────────────────────
    def test_the_THREE_LOCKS_hold_over_the_WITNESSED_approval(self):
        """§5.6's invariant (ARCHITECTURE.md:532-541), each lock exercised
        against the approval a SESSION operator signed:

          1. TYPE lock — `ApprovalToken` is constructible only from a
             persisted approval row (`issue_token`/`load_token`), and the
             token that lets this notice fly descends from THIS human's
             signature; a fabricated approval mints nothing.
          2. SCHEMA lock — `0004`'s `approval_before_flight` CHECK refuses an
             in-flight notice whose `approval_id` is NULL.
          3. ACTION-PLANE lock — the token's digest IS the approval's sealed
             `snapshot_digest`, so the wire re-verifies against the set the
             human signed and an approval cannot be replayed onto another.
        """
        card, notice, _ = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._approve(notice, card, reason="locks").status_code,
                         200)
        _, approval_id = self._notice_row(notice)

        # lock 1 — the type lock, over the witnessed approval.
        token_id = issue_token(self.conn, tenant_id=T1,
                               approval_id=str(approval_id), kind="case")
        token = load_token(self.conn, tenant_id=T1, token_id=token_id)
        self.assertEqual(token.approval_id, str(approval_id))
        with self.assertRaises(ValueError):
            issue_token(self.conn, tenant_id=T1,
                        approval_id=str(uuid.uuid4()), kind="case")

        # lock 2 — the schema lock. The CHECK is what makes the notice unable
        # to reach 'approved' without a human's row behind it.
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.notices SET approval_id = NULL "
                            "WHERE tenant_id = %s AND notice_id = %s",
                            (T1, notice))

        # lock 3 — the digest the wire re-verifies is the approval's own.
        with self.conn.cursor() as cur:
            cur.execute("SELECT snapshot_digest FROM spine.approvals WHERE "
                        "tenant_id = %s AND approval_id = %s",
                        (T1, approval_id))
            sealed = cur.fetchone()[0]
        self.assertEqual(bytes(token.digest), bytes(sealed),
                         "the token attests a digest the human never sealed")

    # ── 5 · #493: she signs the artifact she read, or nothing ───────────────
    def _read(self, card, notice, client=None):
        """The notice as her session's case room reads it."""
        r = (client or self.client).get(f"/api/console/cards/{card}/notices")
        self.assertEqual(r.status_code, 200, r.text)
        [n] = [n for n in r.json()["notices"] if n["notice_id"] == notice]
        return n

    def _reviewed(self, card, notice, client=None):
        digest = self._read(card, notice, client).get("reviewed_digest")
        self.assertRegex(str(digest), r"^[0-9a-f]{64}$",
                         "the case room's read serves no digest of the "
                         "artifact an approval would sign")
        return digest

    def _sealed(self, card):
        """Every approval row on the card: (rendering_hash hex, artifact)."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT rendering_hash, artifact FROM spine.approvals "
                        "WHERE tenant_id = %s AND card_id = %s", (T1, card))
            return [(bytes(h).hex(), a) for h, a in cur.fetchall()]

    def _instruction(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT instruction FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s", (T1, notice))
            return cur.fetchone()[0]

    def _client(self):
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        c = TestClient(app)
        r = c.post("/api/console/session/login",
                   json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        return c

    def test_a_line_typed_AFTER_HER_READ_is_refused_and_her_fresh_read_signs(
            self):
        """**#493, THE GAP.** She reads the draft; a line is typed into it; she
        signs from the screen she read. The approval carries the digest of
        what she read, so it is refused (409, nothing written, the notice stays
        a draft). Her fresh read serves the digest of the words with the line,
        and that approval seals exactly that digest."""
        card, notice, _ = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        d0 = self._reviewed(card, notice)
        typed = self.client.post(f"/api/console/notices/{notice}/instruction",
                                 json={"line": LINE})
        self.assertEqual(typed.status_code, 200, typed.text)

        stale = self._approve(notice, reason="as I read it", reviewed_digest=d0)
        self.assertEqual(stale.status_code, 409, stale.text)
        self.assertTrue(has_visible_character(stale.json()["detail"]))
        self.assertEqual(self._notice_row(notice), ("draft", None))
        self.assertEqual(self._sealed(card), [],
                         "a stale review was signed: an approvals row exists")
        self.assertEqual(self._seals(card), [])

        d1 = self._reviewed(card, notice)
        self.assertNotEqual(d1, d0, "the typed line did not move the digest")
        signed = self._approve(notice, reason="as I read it now",
                               reviewed_digest=d1)
        self.assertEqual(signed.status_code, 200, signed.text)
        [(rendering_hash, artifact)] = self._sealed(card)
        self.assertEqual(rendering_hash, d1,
                         "the sealed rendering_hash is not the digest she sent")
        self.assertEqual(artifact["instruction"], LINE)
        self.assertIsNone(self._read(card, notice).get("reviewed_digest", 0),
                          "a signed notice still serves a digest to sign")

    def test_an_approval_with_NO_or_a_MALFORMED_digest_is_refused_422(self):
        """**THE DIGEST IS REQUIRED.** A client that simply omits it must not
        sign a stale review: refused at the model (422, the route's own
        validation style), nothing written."""
        card, notice, _ = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        for body in ({}, {"reviewed_digest": None},
                     {"reviewed_digest": "abc"},
                     {"reviewed_digest": "G" * 64},
                     # the read serves lower-case hex; any other spelling
                     # is a body the route never served
                     {"reviewed_digest": "A" * 64}):
            with self.subTest(body=body):
                r = self._approve(notice, reason="no digest", **body)
                self.assertEqual(r.status_code, 422, r.text)
        self.assertEqual(self._notice_row(notice), ("draft", None))
        self.assertEqual(self._sealed(card), [])
        self.assertEqual(self._seals(card), [])

    def test_a_digest_that_differs_in_ANY_DIGIT_from_what_she_read_is_refused(
            self):
        """**THE WHOLE DIGEST IS COMPARED.** Nothing changed on the notice;
        only the digest sent differs from the one her read served, in its
        first digit or in its last. Each is refused (409, nothing written).
        The digest she was served then signs."""
        card, notice, _ = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        d0 = self._reviewed(card, notice)
        flip = {c: "1" if c == "0" else "0" for c in "0123456789abcdef"}
        for other in (flip[d0[0]] + d0[1:], d0[:-1] + flip[d0[-1]]):
            with self.subTest(other=other):
                r = self._approve(notice, reason="near", reviewed_digest=other)
                self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(self._notice_row(notice), ("draft", None))
        self.assertEqual(self._sealed(card), [])
        signed = self._approve(notice, reason="as read", reviewed_digest=d0)
        self.assertEqual(signed.status_code, 200, signed.text)
        [(rendering_hash, _)] = self._sealed(card)
        self.assertEqual(rendering_hash, d0)

    def test_a_line_COMMITTED_WHILE_THE_APPROVAL_WAITS_for_its_locks_is_refused(
            self):
        """**NO RACE WINDOW.** The test holds the card's lock. Her approval
        (with the digest she read) reads what it reads and then waits for that
        lock; the line is typed and committed meanwhile. When the lock is
        released the approval must see the line and refuse: the artifact it
        would seal is recomputed under the locks, never before them."""
        card, notice, _ = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        d0 = self._reviewed(card, notice)
        signer, typist = self._client(), self._client()
        holder = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(holder.close)
        holder.execute("SET statement_timeout = '20s'")
        out = {}
        with holder.transaction():
            holder.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s AND "
                           "card_id = %s FOR NO KEY UPDATE", (T1, card))
            t = self._in_thread(out, lambda: signer.post(
                f"/api/console/notices/{notice}/approve",
                json={"reason": "as I read it", "reviewed_digest": d0}))
            self._until_waiting(1, out)
            typed = typist.post(f"/api/console/notices/{notice}/instruction",
                                json={"line": LINE})
            self.assertEqual(typed.status_code, 200, typed.text)
        t.join(30)
        self.assertFalse(t.is_alive(), "the approval did not finish")
        signed = out["value"]
        self.assertEqual(signed.status_code, 409, signed.text)
        self.assertEqual(self._notice_row(notice), ("draft", None))
        self.assertEqual(self._sealed(card), [],
                         "the approval sealed an artifact derived before the "
                         "line it waited behind")
        self.assertEqual(self._instruction(notice), LINE)

    def test_the_approval_SEALS_WHAT_IT_COMPARED_under_its_locks(self):
        """**THE SEAL IS THE COMPARED ARTIFACT, NOT AN EARLIER ONE.** She
        reads the draft (D0). A line is typed; her approval (D0) starts,
        reads the notice with the line, and waits for the card's lock that
        the test holds; meanwhile the line is cleared. Under the locks the
        notice is again what she read, so the approval signs, and what it
        seals is that artifact (rendering_hash D0, no line): never the one
        derived before the locks, which held a line she never read."""
        card, notice, _ = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        d0 = self._reviewed(card, notice)
        signer, typist = self._client(), self._client()
        typed = typist.post(f"/api/console/notices/{notice}/instruction",
                            json={"line": LINE})
        self.assertEqual(typed.status_code, 200, typed.text)
        holder = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(holder.close)
        holder.execute("SET statement_timeout = '20s'")
        out = {}
        with holder.transaction():
            holder.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s AND "
                           "card_id = %s FOR NO KEY UPDATE", (T1, card))
            t = self._in_thread(out, lambda: signer.post(
                f"/api/console/notices/{notice}/approve",
                json={"reason": "as I read it", "reviewed_digest": d0}))
            self._until_waiting(1, out)
            cleared = typist.post(f"/api/console/notices/{notice}/instruction",
                                  json={"line": None})
            self.assertEqual(cleared.status_code, 200, cleared.text)
        t.join(30)
        self.assertFalse(t.is_alive(), "the approval did not finish")
        self.assertEqual(out["value"].status_code, 200, out["value"].text)
        [(rendering_hash, artifact)] = self._sealed(card)
        self.assertEqual(rendering_hash, d0,
                         "the approval sealed an artifact other than the one "
                         "it compared with her digest")
        self.assertIsNone(artifact["instruction"],
                          "a line she never read was sealed under her name")

    def test_an_approval_QUEUED_FIRST_commits_and_the_line_after_it_is_refused(
            self):
        """**THE OTHER ORDER.** The test holds the notice's row; her approval
        queues on it first, the typed line second. The approval commits with
        the artifact she read, and the line that arrives after it is refused
        (0106): the sealed digest is hers and the notice's words never move
        under it."""
        card, notice, _ = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        d0 = self._reviewed(card, notice)
        signer, typist = self._client(), self._client()
        holder = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(holder.close)
        holder.execute("SET statement_timeout = '20s'")
        signed, typed = {}, {}
        with holder.transaction():
            holder.execute("SELECT 1 FROM spine.notices WHERE tenant_id = %s "
                           "AND notice_id = %s FOR NO KEY UPDATE", (T1, notice))
            ts = self._in_thread(signed, lambda: signer.post(
                f"/api/console/notices/{notice}/approve",
                json={"reason": "as I read it", "reviewed_digest": d0}))
            self._until_waiting(1, signed)
            tt = self._in_thread(typed, lambda: typist.post(
                f"/api/console/notices/{notice}/instruction",
                json={"line": LINE}))
            self._until_waiting(2, typed)
        for t in (ts, tt):
            t.join(30)
            self.assertFalse(t.is_alive(), "an act did not finish")
        self.assertEqual(signed["value"].status_code, 200, signed["value"].text)
        self.assertEqual(typed["value"].status_code, 409, typed["value"].text)
        [(rendering_hash, artifact)] = self._sealed(card)
        self.assertEqual(rendering_hash, d0)
        self.assertIsNone(artifact["instruction"])
        self.assertIsNone(self._instruction(notice),
                          "a line was written under a signature")

    # ── 6 · #493, round three: the audience, two notices, and the tenant ─────
    def test_a_NEWER_AUDIENCE_sealed_after_her_read_is_refused_and_her_re_read_binds_it(
            self):
        """**THE DIGEST BINDS THE AUDIENCE, NOT ONLY THE WORDS.** She reads
        the draft over its assessed audience; a newer assessment of the same
        lineage is sealed after her read (a different count). Her approval
        with what she read is refused (409, nothing written). Her re-read
        shows the newer count and a different digest, and that approval
        seals the newer snapshot and its count."""
        card, notice, assessed = self._drafted(people=3)
        self.assertEqual(self._sign_in().status_code, 200)
        first = self._read(card, notice)
        self.assertEqual(first["recipient_count"], assessed)
        with self.conn.cursor() as cur:
            # newer than the draft's own snapshot by the record's own clock
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count, harm_correction, "
                "created_at) SELECT %s, %s, 'criteria/v1', %s, %s, '{}', %s, "
                "false, max(created_at) + interval '1 second' "
                "FROM spine.impact_snapshots WHERE tenant_id = %s AND "
                "card_id = %s RETURNING snapshot_id",
                (T1, card, RELEASE, b"\x00" * 32, assessed + 5, T1, card))
            newer = str(cur.fetchone()[0])

        stale = self._approve(notice, reason="as I read it",
                              reviewed_digest=first["reviewed_digest"])
        self.assertEqual(stale.status_code, 409, stale.text)
        self.assertEqual(stale.json()["detail"],
                         "This notice changed after you read it, so nothing "
                         "was signed: read it again and sign what it says "
                         "now.")
        self.assertEqual(self._notice_row(notice), ("draft", None))
        self.assertEqual(self._sealed(card), [],
                         "an approval was sealed over an audience she was "
                         "not shown")
        self.assertEqual(self._seals(card), [])

        again = self._read(card, notice)
        self.assertEqual(again["recipient_count"], assessed + 5)
        self.assertNotEqual(again["reviewed_digest"], first["reviewed_digest"],
                            "a newer audience did not move the digest")
        signed = self._approve(notice, reason="as I read it now",
                               reviewed_digest=again["reviewed_digest"])
        self.assertEqual(signed.status_code, 200, signed.text)
        [(rendering_hash, artifact)] = self._sealed(card)
        self.assertEqual(rendering_hash, again["reviewed_digest"])
        self.assertEqual((artifact["snapshot_id"], artifact["recipient_count"]),
                         (newer, assessed + 5))

    def test_TWO_DRAFTS_on_one_card_are_each_served_and_sealed_their_OWN_digest(
            self):
        """**ONE NOTICE'S DIGEST IS NEVER ANOTHER'S.** Two ordinary drafts
        on one card, worded differently (one elevated), are read in one
        pass. Each is served the digest of its own artifact, and each,
        approved through the route with what the read served for it, seals
        exactly that digest over its own words."""
        card, first, _ = self._drafted()
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,1)", (T1, card))
        second = compose_notice(self.conn, tenant_id=T1, card_id=card,
                                audience_idx=1, owner_ref="ops-lead",
                                entities=["space-approve-1"],
                                urgency="elevated")
        self.assertEqual(self._sign_in().status_code, 200)
        served = {n: shown_digest(self.client, n) for n in (first, second)}
        bodies = {n: self._read(card, n)["words"]["body"]
                  for n in (first, second)}
        self.assertNotEqual(bodies[first], bodies[second], "fixture: the two "
                            "drafts carry the same words")
        self.assertNotEqual(served[first], served[second],
                            "two notices with different words were served "
                            "one digest")
        for n in (second, first):
            with self.subTest(notice=n):
                r = self._approve(n, reason="as read",
                                  reviewed_digest=served[n])
                self.assertEqual(r.status_code, 200, r.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT n.notice_id::text, a.rendering_hash, "
                        "a.artifact->>'rendered_body' FROM spine.notices n "
                        "JOIN spine.approvals a ON a.approval_id = "
                        "n.approval_id WHERE n.tenant_id = %s AND "
                        "n.card_id = %s", (T1, card))
            sealed = {nid: (bytes(h).hex(), body)
                      for nid, h, body in cur.fetchall()}
        self.assertEqual(sealed, {n: (served[n], bodies[n])
                                  for n in (first, second)})

    def test_the_DIGEST_HELPERS_refuse_a_session_of_another_tenant(self):
        """**A TENANCY REFUSAL IS RAISED, NEVER READ AS "NOTHING TO SIGN".**
        `signing_artifact` is public and reads FORCE-RLS
        `spine.impact_snapshots`: it proves the session's tenant itself, so a
        call naming a tenant the session is not answers the guard's refusal,
        not `None`. And `reviewed_digest` turns only a notice that cannot be
        lawfully worded into `None`; the guard's refusal goes out raised. (No
        route can show this: each sets the session's tenant before it
        reads.)"""
        card, notice, _ = self._drafted()
        other = str(uuid.uuid4())
        # the session is T1's; the work names another tenant, which has no
        # snapshot of this card, so an unguarded read finds nothing
        with self.assertRaisesRegex(ValueError, "the session's tenant is"):
            signing_artifact(self.conn, tenant_id=other, card_id=card,
                             notice_id=notice, harm_correction=False)
        # the session is another tenant's; the work names T1's notice
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",
                          (other,))
        try:
            with self.assertRaisesRegex(ValueError, "the session's tenant is"):
                reviewed_digest(self.conn, tenant_id=T1, card_id=card,
                                notice_id=notice, harm_correction=False)
        finally:
            self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",
                              (T1,))
        # and in its own tenant both answer, the digest the read serves
        self.assertEqual(
            reviewed_digest(self.conn, tenant_id=T1, card_id=card,
                            notice_id=notice, harm_correction=False),
            read_notices(self.conn, tenant_id=T1,
                         card_id=card).notices[0].reviewed_digest)

    @staticmethod
    def _in_thread(out, act):
        def run():
            try:
                out["value"] = act()
            except Exception as exc:  # surfaced by the KeyError on "value"
                out["error"] = exc
            finally:
                out["done"] = True
        t = threading.Thread(target=run)
        t.start()
        return t

    def _until_waiting(self, n, out):
        """Until `n` sessions wait on a lock (a held lock, never the machine's
        speed, keeps them there). Bounded; an act that finishes first fails
        the witness, because its order was not the one this test holds. Read
        on the autocommit connection: inside the holder's transaction
        `pg_stat_activity` is one snapshot and would never change."""
        deadline = time.monotonic() + 15
        pace = threading.Event()
        while time.monotonic() < deadline:
            self.assertNotIn("done", out, f"the act finished without waiting "
                             f"for the held lock: {out}")
            waiting = self.conn.execute(
                "SELECT count(*) FROM pg_stat_activity WHERE wait_event_type "
                "= 'Lock' AND pid <> pg_backend_pid()").fetchone()[0]
            if waiting >= n:
                return
            pace.wait(.01)
        seen = self.conn.execute(
            "SELECT state, wait_event_type, left(query, 60) FROM "
            "pg_stat_activity WHERE pid <> pg_backend_pid() AND "
            "backend_type = 'client backend'").fetchall()
        self.fail(f"fixture: {n} lock waits never came; sessions: {seen}")


if __name__ == "__main__":
    unittest.main()
