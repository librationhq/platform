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
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api.console_api import (  # noqa: E402
    ApproveIn, console_approve_notice)
from packages.spine.api.session import require_operator  # noqa: E402
from packages.spine.console.notice_read import read_notices  # noqa: E402
from packages.spine.notify.compose import words_digest  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.templates import render_body  # noqa: E402
from packages.spine.notify.token import issue_token, load_token  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "console-approve-graph/v1"
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
#: The seeded sandbox password (migration 0092, documented there in the open).
PW = "meridian-sandbox"
#: The two seeded seats this file signs in as — both FICTIONAL (0092).
SEAT = "dean-rivera"
OTHER_SEAT = "ops-lead"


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
            # Fixture space has no ancestor zone/building in its graph release;
            # grant OTHER_SEAT (`ops-lead`) the approver role on this fixture
            # space so #636's zoned approval guard admits its second-seat test.
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                "zone, granted_by) VALUES (%s,%s,'approver','space-approve-1',"
                "'test-console-approve') ON CONFLICT DO NOTHING",
                (T1, OTHER_SEAT))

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

    def _approve(self, notice, **body):
        if "words_sha256" not in body:
            try:
                body["words_sha256"] = words_digest(
                    render_body(self.conn, tenant_id=T1, notice_id=str(notice)))
            except Exception:
                body["words_sha256"] = "0" * 64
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
        r = self._approve(notice, reason="the outage affects Cadwell Commons")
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
        self.assertEqual(self._approve(notice, reason="second seat").status_code,
                         200)
        self.assertEqual(self._seals(card)[0]["_actor"]["ref"], OTHER_SEAT)

    # ── 2 · the refusals, each its own honest answer ────────────────────────
    def test_a_body_that_NAMES_AN_APPROVER_is_REFUSED_not_reinterpreted(self):
        """The withdraw lesson, taken as the house posture: a body smuggling
        an approver is REFUSED (extra=forbid → 422), never silently dropped
        and re-attributed to the session operator. On the act whose whole
        point is WHO signed, quiet reinterpretation is the defect."""
        card, notice, _ = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        r = self._approve(notice, reason="signed",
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
        _, notice, _ = self._drafted()
        r = self._approve(notice, reason="no session")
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
        self.assertEqual(self._approve(notice, reason="   ").status_code, 422)
        self.assertEqual(self._approve(notice, reason="").status_code, 422)
        self.assertEqual(self._notice_row(notice)[0], "draft")
        self.assertEqual(self._seals(card), [])

    def test_a_NON_APPROVABLE_state_refuses_409_and_never_RE_SIGNS(self):
        """The CAS (compose.py:550): an approval MOVES a draft or a re-touched
        `pending_approval`. Re-signing something already in flight would record
        a ceremony that did not happen — 409, a wrong-state conflict, distinct
        from the missing-record 404."""
        card, notice, _ = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._approve(notice, reason="first").status_code, 200)
        again = self._approve(notice, reason="second")
        self.assertEqual(again.status_code, 409, again.text)
        self.assertEqual(len(self._seals(card)), 1,
                         "a refused re-approval sealed a second ceremony")

    def test_a_MISSING_or_CROSS_TENANT_notice_is_the_FLAT_404(self):
        """A fabricated id and a notice this seat cannot see answer ONE flat
        sentence — never 409 'wrong state', which would make the route an
        enumeration oracle for which notice ids exist."""
        self.assertEqual(self._sign_in().status_code, 200)
        r = self._approve(str(uuid.uuid4()), reason="ghost")
        self.assertEqual(r.status_code, 404, r.text)
        self.assertIn("does not say which", r.json()["detail"])

    def test_a_seat_WITHOUT_THE_APPROVAL_RIGHT_is_REFUSED_403_and_WRITES_NOTHING(self):
        """#636: `r-okafor` holds `on_call` only (0137), and `shield-officer`
        holds `shield_officer` only — neither holds `approver`, so both are
        refused 403 and leave the draft untouched."""
        card, notice, _ = self._drafted()
        for seat in ("r-okafor", "shield-officer", "shield-backup"):
            self.assertEqual(self._sign_in(handle=seat).status_code, 200)
            r = self._approve(notice, reason="no approval right")
            self.assertEqual(r.status_code, 403, f"{seat}: {r.text}")
            self.assertEqual(self._notice_row(notice)[0], "draft")
            self.assertEqual(self._seals(card), [])

    def test_a_STALE_WORDS_DIGEST_is_REFUSED_409_and_fresh_digest_SUCCEEDS(self):
        """#493: editing the instruction invalidates an approval carrying the
        earlier `words_sha256` (409, nothing written); re-reading and sending
        the new digest succeeds (200)."""
        card, notice, _ = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        before = self.client.get(
            f"/api/console/cards/{card}/notices").json()["notices"][0]["words"]
        stale_sha = before["words_sha256"]
        self.assertEqual(len(stale_sha), 64)

        edited = self.client.post(
            f"/api/console/notices/{notice}/instruction",
            json={"line": "Use the east door until repairs finish."})
        self.assertEqual(edited.status_code, 200, edited.text)

        refused = self._approve(notice, reason="reviewed before edit",
                                words_sha256=stale_sha)
        self.assertEqual(refused.status_code, 409, refused.text)
        self.assertEqual(self._notice_row(notice)[0], "draft")
        self.assertEqual(self._seals(card), [])

        after = self.client.get(
            f"/api/console/cards/{card}/notices").json()["notices"][0]["words"]
        fresh_sha = after["words_sha256"]
        self.assertNotEqual(fresh_sha, stale_sha)
        ok = self._approve(notice, reason="reviewed after edit",
                           words_sha256=fresh_sha)
        self.assertEqual(ok.status_code, 200, ok.text)
        self.assertEqual(self._notice_row(notice)[0], "approved")
        self.assertEqual(len(self._seals(card)), 1)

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
        self.assertEqual(self._approve(notice, reason="bound").status_code, 200)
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
        self.assertEqual(self._approve(notice, reason="lineage").status_code,
                         200)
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
        _, notice, _ = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._approve(notice, reason="locks").status_code, 200)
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


if __name__ == "__main__":
    unittest.main()
