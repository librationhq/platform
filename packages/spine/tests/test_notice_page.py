"""G-23 slice D2 — THE NOTICE LANDING PAGE, and what a fetch may claim.

**CANON RULED THE HARD PART, NOT ME.** §5.6a's per-channel evidence table
says of SMS: confirmed-read is *"never — link-tap proxy only, bot-filtered,
branded short domain"* (email: "never claimed"). So the page-fetch is
recorded as a FIRST-PARTY PROXY FACT on the delivery row
(`first_fetched_at`, `fetch_count`) and NEVER as a state move: a tap is not
a read — a handset prefetch fetches links with no human present, and a
forwarded link is fetched by someone who is not the recipient. These
witnesses hold the machine to exactly that:

  * a real walk → a real token → the page renders §5.6's TRIAD and the
    fetch is recorded, while the ceiling STILL refuses `confirmed_read` on
    that row (the fact and the claim stay separate);
  * the fetch NEVER touches `updated_at` — that is the mover's clock and
    the sole input to the ambiguity sweep;
  * a failed fetch record NEVER costs the reader the page;
  * an unknown token is a flat 404 — no enumeration oracle;
  * a notice that is OVER still renders, saying WHICH way it ended
    (its STATE closed it, or its CLOCK ran out — they are different
    facts and a notice resolved early still carries a future expiry),
    because a notice that silently vanishes is a rewrite of what the
    institution told someone — but it STOPS COUNTING;
  * a notice with NO expiry never renders "valid until None";
  * re-fetches COUNT and never re-date the first;
  * the page carries NO other person's anything — an SMS URL is
    inherently shareable, so it must be safe in a stranger's hands.

**THE PREFETCH FILTER IS BUILT AND RULED (Q-28, 2026-08-07: 10s).**
Fetches inside the window of the gateway accept do not count — a handset
preview fetch is not a person. `fetch_count` still is not "reach"; it is
counted taps, minus the machine's own noise. These witnesses pin the
policy to 0 (they fetch within seconds of the send, by construction) and
the window's own witnesses set it to the ruled value and back.

**SEALED INTO THE CHAIN SINCE Q-27'S RATIFICATION (2026-08-07):**
`delivery.page_fetched`, on the FIRST counted fetch only, with the ruled
band — delivery_id, fetch_count, first_fetched_at, and nothing about the
requester. The history: D2 shipped with NO literal because none was
honest, the fact lived on the row, and the founder ratified the word.
"""
import base64
import html
import json
import pathlib
import re
import sys
import threading
import time
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import os  # noqa: E402

import psycopg  # noqa: E402

from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.send import (  # noqa: E402
    release_deferred, run_send)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "notice-page-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"
#: #833: the hand's draft where a notice's words cannot be shown, as the
#: receipt door's markup serves it (escaped once, the mark beside it); this
#: module's copy, never the product's constant.
CANNOT_DRAFT = (html.escape("This notice's words cannot be shown here.")
                + " <small>DRAFT — not seated</small>")


class Adapter:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


class EmailAdapter:
    """The ESP seam — its accept lands at §5.6a's `dispatched` rung, which
    is the whole reason the email witnesses below exist."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append((endpoint, subject, body, client_ref))
        return f"SES-{client_ref[:8]}"


class LifecycleMap(unittest.TestCase):
    """The page's live/over split must cover the migrated lifecycle.

    A door read the previous version's comment — "keyed off the ratified
    lifecycle" — and pointed out that this was a claim about provenance
    with no mechanism behind it: nothing checked, so the map could drift
    the day someone added a state. This is the mechanism. It is DERIVED
    from the migration and from `statespec/model.py`, so no list here needs
    maintaining; adding a state to the schema and not to the page is a
    build failure instead of a resident being told a closed notice is live.
    """

    def _schema_states(self):
        root = pathlib.Path(__file__).resolve().parents[3] / "db" / "migrations"
        sql = (root / "0003_cards_and_tuple.sql").read_text()
        # the notices CHECK, taken from the file rather than restated.
        block = sql.split("CREATE TABLE spine.notices", 1)[1]
        block = block.split("CHECK (state IN (", 1)[1].split("))", 1)[0]
        states = {s.strip().strip("'") for s in block.split(",") if s.strip()}
        for migration in sorted(root.glob("[0-9]*.sql")):
            text = migration.read_text()
            marker = "ADD CONSTRAINT notices_state_check CHECK (state IN ("
            if marker in text:
                block = text.split(marker, 1)[1].split("))", 1)[0]
                states = {s.strip().strip("'") for s in block.split(",")
                          if s.strip()}
        return states

    def test_the_page_map_COVERS_the_whole_ratified_lifecycle(self):
        from packages.spine.api.app import LIVE_STATES, OVER_STATES
        schema = self._schema_states()
        self.assertEqual(
            LIVE_STATES | set(OVER_STATES), schema,
            "the notice page's lifecycle map and latest CHECK disagree — a "
            "state the page does not know is a state it would guess about "
            "to a person reading an emergency notice")
        self.assertEqual(LIVE_STATES & set(OVER_STATES), set(),
                         "a state cannot be both live and over")

    def test_the_split_matches_the_RATIFIED_terminal_set(self):
        """Second, independent cross-check: `statespec/model.py` is the
        ratified lifecycle model and names the terminals itself."""
        from packages.spine.api.app import OVER_STATES
        from packages.spine.statespec.model import NOTICE_TERMINAL
        self.assertEqual(
            {s.value if hasattr(s, "value") else str(s)
             for s in NOTICE_TERMINAL},
            set(OVER_STATES),
            "the page's over-states and the ratified terminal set differ")


class NoticePage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_PAGE_BASE_URL"] = "https://notice.example.edu"
        # THE PREFETCH WINDOW IS PINNED TO 0 FOR THIS MODULE: these
        # witnesses fetch within seconds of the send, which the ruled
        # 10-second window (Q-28) would rightly suppress — the window has
        # its OWN witnesses below, which set it and put it back. Policy is
        # data; the witnesses move the policy, not the clock.
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("UPDATE spine.send_policy SET value = "
                        "'{\"seconds\": 0}' WHERE policy_key = "
                        "'page_fetch_suppression'")
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (G-23 D2)',"
                "'2026-08-06','the notice-page campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"d2"}'))
            for sfx in ("page", "exp", "two", "tok", "many", "fail",
                        "stop", "noexp", "unk", "pre", "seal", "dlr",
                        "mail", "mx",
                        "closed0", "closed1", "closed2", "closed3", "closed4"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, cls.ontology, f"space-d2-{sfx}",
                     f"Page Hall {sfx}"))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _sent_notice(self, sfx, people=1, email=False):
        """`email=True` adds an email contact and drives BOTH channels on
        one pass. The notice is raised to `urgent` for exactly that
        reason: a routine notice's email leg is HELD behind the ratified
        cascade window (slate H), so it would never reach a rung at all —
        and the anchor witnesses need a driven email row, not a queued
        one. Same shape `test_send_worker` uses for its email leg."""
        space = f"space-d2-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for i in range(people):
                ref = f"d2-{sfx}-{i:02d}"
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T1, ref, space, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'sms',%s,'sis.contacts',"
                    # 555-01xx register only. Endpoints may repeat across
                    # fixtures — the one-live-contact index keys on the
                    # member, not the number.
                    "%s,%s)", (T1, ref, "+1201" + f"555010{i}",
                               NOW - timedelta(hours=1), NOW))
                if email:
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s,%s,'email',%s,"
                        "'sis.contacts',%s,%s)",
                        (T1, ref, f"{ref}@example.edu",
                         NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[space],
            owner_ref="ops-lead", now=NOW)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"], approver_ref=APPROVER,
                        reason="the outage affects Page Hall")
        with self.conn.cursor() as cur:
            if email:
                cur.execute("UPDATE spine.notices SET urgency = 'urgent' "
                            "WHERE notice_id = %s", (drafted["notice_id"],))
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            outbox = str(cur.fetchone()[0])
        adapter = Adapter()
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant=f"w-{sfx}", adapter=adapter,
                 email_adapter=EmailAdapter() if email else None)
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_token, delivery_id FROM "
                        "spine.delivery_projections WHERE notice_id = %s "
                        "ORDER BY recipient_ref", (drafted["notice_id"],))
            rows = cur.fetchall()
        return drafted["notice_id"], rows, adapter

    def test_the_page_RENDERS_the_triad_and_RECORDS_a_fetch_never_a_read(self):
        notice, rows, adapter = self._sent_notice("page")
        token, delivery_id = rows[0]
        # the SMS body carried THIS recipient's own capability URL.
        self.assertIn(f"/n/{token}", adapter.sent[0][1],
                      "the message did not carry the recipient's page URL")
        with self.conn.cursor() as cur:
            cur.execute("SELECT updated_at FROM spine.delivery_projections "
                        "WHERE delivery_id = %s", (delivery_id,))
            moved_at = cur.fetchone()[0]

        r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200, r.text)
        # §5.6's TRIAD, honestly rendered.
        self.assertIn("ops-lead", r.text, "the owner is not shown")
        self.assertIn(APPROVER, r.text, "the approver is not shown")
        self.assertIn("valid until", r.text, "the expiry is not shown")
        self.assertIn("911", r.text, "the standing safety line is missing")
        # the page carries the notice, and what it records — a page that
        # looks finished and carries no notice misleads by its shape even
        # when every sentence on it is true. **CHANGED 2026-11-24 (#833):**
        # this asserted "not published here", the honest sentence for a page
        # that carried no notice. The page now carries the signed words
        # (the bytes the wire sent before her link), so the same promise —
        # the page does not look complete while carrying no notice — is
        # stated by asserting the words, and that the retired sentence,
        # false beside them, is gone.
        said = adapter.sent[0][1].rsplit("\n", 1)[0]
        self.assertIn(html.escape(said, quote=True), r.text,
                      "the page looks complete and carries no notice")
        self.assertNotIn("not published here", r.text,
                         "the page says its words are absent beside them")
        self.assertIn("not a claim that anyone read it", r.text,
                      "the page counts a fetch against this person and "
                      "never tells them")
        # all three headers, not just the one that was easy to name — an
        # unwitnessed header is one refactor from gone.
        self.assertEqual(r.headers.get("Referrer-Policy"), "no-referrer",
                         "the capability rides in the URL — one outbound "
                         "link and the token walks out in the Referer")
        self.assertEqual(r.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(r.headers.get("Cache-Control"), "no-store",
                         "a per-person capability response must not be "
                         "stored by a shared cache")
        # the fetch is RECORDED...
        with self.conn.cursor() as cur:
            cur.execute("SELECT first_fetched_at, fetch_count, state, "
                        "updated_at FROM spine.delivery_projections "
                        "WHERE delivery_id = %s", (delivery_id,))
            first, count, state, updated = cur.fetchone()
        self.assertIsNotNone(first, "the fetch was not recorded")
        self.assertEqual(count, 1)
        # ...WITHOUT touching the mover's clock. `updated_at` is the only
        # input to mark_ambiguous's sweep window: if a public GET re-dates
        # it, a delivery stranded in `sending` by a crash is held out of
        # the sweep by the recipient's own handset re-fetching the link,
        # and the reconciliation clock never starts for the one person
        # whose outcome nobody knows.
        self.assertEqual(updated, moved_at,
                         "a page fetch re-dated the mover's clock")
        # ...and it is NOT a read: the state never moved, and the DATABASE
        # still refuses confirmed_read on an sms row.
        self.assertEqual(state, "dispatched",
                         "a fetch moved the delivery state")
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.delivery_projections SET "
                            "state='confirmed_read' WHERE delivery_id=%s",
                            (delivery_id,))
        # No read claim was sealed for this notice's CARD.
        #
        # **THE FIRST TWO VERSIONS OF THIS ASSERTION WERE BOTH WRONG, IN
        # OPPOSITE DIRECTIONS.** It began as an unscoped scan of the whole
        # staging table — a cross-module tripwire wearing the clothes of a
        # proof about this page. The "fix" scoped it by ANDing the
        # notice_id into the payload match, which made it unfailable by
        # construction: `_seal` builds `delivery.state_changed` payloads as
        # {delivery_id, from, to, detail, _actor} (+ `wire` and `channel`
        # on the drive's moves into and out of `sending` — out since N2b,
        # in since N2c) and never puts a
        # notice_id in one, so the two ILIKEs could not both match and the
        # count was 0 forever. Too broad became too narrow. The scope that
        # actually intersects the seal shape is the `card_id` COLUMN
        # `_seal` writes.
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id FROM spine.notices WHERE "
                        "notice_id = %s", (notice,))
            card_id = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "card_id = %s AND payload::text ILIKE %s",
                        (card_id, "%confirmed_read%"))
            self.assertEqual(cur.fetchone()[0], 0,
                             "something sealed a read claim for this card")
            # and the scope is not vacuous: this card DID seal events.
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "card_id = %s", (card_id,))
            self.assertGreater(cur.fetchone()[0], 0,
                               "the card_id scope matches nothing at all — "
                               "this assertion cannot fail and proves "
                               "nothing")

    def test_the_PAGE_SURVIVES_a_failed_fetch_RECORD(self):
        """The record never costs the reader the page. Everything the
        person needs is read before the bookkeeping; a read-only standby, a
        failover, a full volume, or a statement timeout under the
        open-burst must not turn an emergency notice into a 500."""
        notice, rows, _ = self._sent_notice("fail")
        token, delivery_id = rows[0]
        import packages.spine.api.app as appmod
        real = appmod._record_fetch
        appmod._record_fetch = lambda *a, **k: (_ for _ in ()).throw(
            psycopg.errors.ReadOnlySqlTransaction("standby"))
        try:
            r = self.client.get(f"/n/{token}")
        finally:
            appmod._record_fetch = real
        self.assertEqual(r.status_code, 200,
                         "a bookkeeping failure denied a person their "
                         "emergency notice")
        self.assertIn("ops-lead", r.text, "the triad went missing")
        self.assertIn("911", r.text, "the safety line went missing")
        with self.conn.cursor() as cur:
            cur.execute("SELECT fetch_count FROM spine.delivery_projections "
                        "WHERE delivery_id = %s", (delivery_id,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "the count moved despite the failure")
        # AND the page must not claim the count it did not get. The first
        # version of this cure made the sentence follow the behaviour on
        # the EXPIRY axis while still claiming a count on the FAILURE axis
        # the same cure created — the two halves of this one test would
        # have contradicted each other.
        self.assertIn("was not added", r.text,
                      "the record failed and the page still told the "
                      "reader their visit was counted")
        # SHADOW-BREAKER. Every assertion above also passes if the write
        # was never ATTEMPTED — if the notice were misclassified as over,
        # the patched function is never called, fetch_count stays 0 and
        # `counted` stays False, and this test would pass while proving
        # the opposite of its name. This line pins the notice as LIVE, so
        # the failure it witnesses is a real failed write.
        self.assertIn("is valid until", r.text,
                      "the notice was not treated as live — this test "
                      "would then pass without the write ever being "
                      "attempted")

    def test_an_EXPIRED_notice_RENDERS_but_STOPS_COUNTING(self):
        """A notice that is over cannot accrue more evidence about a
        person — and an unthrottled counter on a URL that gets forwarded,
        screenshotted and re-fetched forever is otherwise a permanent
        surface for driving a named person's number anywhere at all."""
        notice, rows, _ = self._sent_notice("stop")
        token, delivery_id = rows[0]
        self.client.get(f"/n/{token}")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET expiry = now() - "
                        "interval '1 day' WHERE notice_id = %s", (notice,))
        r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200, "the expired notice vanished")
        with self.conn.cursor() as cur:
            cur.execute("SELECT fetch_count FROM spine.delivery_projections "
                        "WHERE delivery_id = %s", (delivery_id,))
            self.assertEqual(cur.fetchone()[0], 1,
                             "an expired notice kept counting fetches")
        # and the page's own sentence follows the behaviour. Telling a
        # reader their visit is being counted when it is not is the same
        # class of lie as the reverse, just in the flattering direction.
        self.assertIn("was not added", r.text,
                      "the page claims to be counting a fetch it does not "
                      "count")

    def test_a_notice_CLOSED_BY_STATE_is_over_even_with_a_LIVE_CLOCK(self):
        """**THE REACHABLE INSTANCE THE FIRST CURE MISSED.** A notice ends
        two ways: its STATE ends it, or its CLOCK runs out. The first
        version read the clock alone — and `run_send` stamps
        `expiry = COALESCE(expiry, now() + 7 days)` on every dispatch, so a
        notice RESOLVED on day one still had six days on it.

        The person who feels it: ops resolves the incident, a resident
        forwards the SMS link to their floor group chat, and every
        stranger's tap renders "This notice is valid until <six days out>"
        with no banner — the institution's own page asserting a closed
        notice is live — while each tap keeps counting against that one
        named resident's row.

        **EVERY over-state is exercised, not just the convenient one.** A
        message the map can render is a message a person can read, and an
        unwitnessed one is a refactor from wrong — the same standard this
        slice applied to its security headers, now applied to the map that
        standard was written next to.

        **AND A HONEST CAVEAT, because a door had to tell me:** none of the
        four states is written by ANY production path today (Q-30). This
        witness drives them by hand. It proves the page reads state
        correctly and is forward-safe; it does NOT prove a resident can
        reach this page, because no act can yet end a notice.
        """
        from packages.spine.api.app import OVER_STATES
        # **STATED HERE, NOT READ FROM THE MAP.** The first version of this
        # loop pulled the expected phrase out of `OVER_STATES` itself and
        # asserted it appeared in the page — asserting the map against
        # itself, which no change to a message could ever redden. My own
        # sabotage caught it (rewording `expired` left the test SILENT):
        # a witness that cannot fail is not a witness, and I wrote that
        # law into this slice one commit before re-breaking it here.
        EXPECTED = {
            "notice_resolved": "This notice has been resolved.",
            "expired": "This notice has expired.",
            "dispatch_expired": "This notice has expired.",
            "withdrawn": "withdrawn before it was ever approved",
            "rejected": "not approved, and a message should not have gone",
        }
        self.assertEqual(set(EXPECTED), set(OVER_STATES),
                         "an over-state has no stated expectation here — "
                         "add one, or the message goes unwitnessed")
        for i, state in enumerate(sorted(OVER_STATES)):
            phrase = EXPECTED[state]
            with self.subTest(state=state):
                notice, rows, adapter = self._sent_notice(f"closed{i}")
                token, delivery_id = rows[0]
                said = html.escape(adapter.sent[0][1].rsplit("\n", 1)[0],
                                   quote=True)
                self.client.get(f"/n/{token}")
                with self.conn.cursor() as cur:
                    # state ends it; only the earlier terminals deliberately
                    # retain a future clock after their end.
                    cur.execute("UPDATE spine.notices SET state = %s, "
                                "expiry = CASE WHEN %s = 'dispatch_expired' "
                                "THEN clock_timestamp() ELSE expiry END "
                                "WHERE notice_id = %s", (state, state, notice))
                    cur.execute("SELECT expiry FROM spine.notices WHERE "
                                "notice_id = %s", (notice,))
                    expiry = cur.fetchone()[0]
                if state != "dispatch_expired":
                    self.assertGreater(
                        expiry, datetime.now(timezone.utc),
                        "the fixture did not reproduce the case — the clock "
                        "must still be running for this to bite")
                r = self.client.get(f"/n/{token}")
                self.assertEqual(r.status_code, 200,
                                 "a closed notice vanished")
                self.assertIn(phrase, r.text,
                              f"the page shows a {state} notice as live")
                self.assertNotIn("is valid until", r.text,
                                 "the page asserts a closed notice is "
                                 "still valid")
                # #833: a notice that ENDED keeps its words under its
                # banner, so the record of what she was told does not
                # vanish; a notice that never should have gone out (its
                # banner says so) shows none, and its page says the words
                # cannot be shown (the hand's draft, fictional campus only;
                # this module's campus is fictional, `db_util.TENANT`).
                # #483 composed on #870: a dispatch the clock ended ENDED
                # too, on the same clock as `expired` (its banner is
                # expired's), and she holds a message that was approved and
                # sent: its words stay, as expired's do.
                if state in ("notice_resolved", "expired",
                             "dispatch_expired"):
                    self.assertIn(said, r.text, f"a {state} notice lost "
                                  "the words she was told")
                else:
                    self.assertNotIn(said, r.text, f"a {state} notice "
                                     "carried on a message nobody should "
                                     "have sent")
                    self.assertIn(CANNOT_DRAFT, r.text)
                with self.conn.cursor() as cur:
                    cur.execute("SELECT fetch_count FROM "
                                "spine.delivery_projections WHERE "
                                "delivery_id = %s", (delivery_id,))
                    self.assertEqual(cur.fetchone()[0], 1,
                                     f"a {state} notice kept counting")

    def test_an_UNRECOGNISED_state_claims_NEITHER_live_nor_over(self):
        """Neither default is safe: guessing LIVE shows a closed notice as
        in effect (the defect this page was cured of), and guessing OVER
        tells someone a live gas-leak notice has been resolved. So an
        unmapped state claims neither, and counts nothing."""
        from packages.spine.api.app import UNKNOWN_STATE
        notice, rows, adapter = self._sent_notice("unk")
        token, delivery_id = rows[0]
        said = html.escape(adapter.sent[0][1].rsplit("\n", 1)[0], quote=True)
        with self.conn.cursor() as cur:
            # The latest migration's CHECK forbids a bogus state. Capture
            # the actual validated, table-bound definition before dropping
            # it: a later migration may have widened the vocabulary.
            cur.execute(
                "SELECT pg_get_constraintdef(c.oid), c.convalidated "
                "FROM pg_constraint AS c WHERE "
                "c.conrelid = 'spine.notices'::regclass "
                "AND c.conname = 'notices_state_check' "
                "AND c.contype = 'c'")
            original_check = cur.fetchone()
            self.assertIsNotNone(original_check)
            check_definition, validated = original_check
            self.assertTrue(validated, "the notice state CHECK was not validated")
            # Drop it only to prove the runtime's own unknown-state behaviour.
            cur.execute("ALTER TABLE spine.notices DROP CONSTRAINT "
                        "notices_state_check")
            try:
                cur.execute("UPDATE spine.notices SET state = "
                            "'notice_superseded' WHERE notice_id = %s",
                            (notice,))
                r = self.client.get(f"/n/{token}")
            finally:
                cur.execute("UPDATE spine.notices SET state = "
                            "'notice_active' WHERE notice_id = %s", (notice,))
                # This text came from pg_constraint for this exact table and
                # constraint, never from a request or a duplicated state list.
                cur.execute(
                    "ALTER TABLE spine.notices ADD CONSTRAINT "
                    "notices_state_check " + check_definition)
            cur.execute(
                "SELECT pg_get_constraintdef(c.oid), c.convalidated "
                "FROM pg_constraint AS c WHERE "
                "c.conrelid = 'spine.notices'::regclass "
                "AND c.conname = 'notices_state_check' "
                "AND c.contype = 'c'")
            self.assertEqual(cur.fetchone(), original_check,
                             "the exact validated notice CHECK was not restored")
        self.assertEqual(r.status_code, 200)
        self.assertIn(UNKNOWN_STATE, r.text,
                      "the page guessed at a status it does not know")
        self.assertNotIn("is valid until", r.text,
                         "the page claimed validity for a state it does "
                         "not recognise")
        self.assertNotIn("has been resolved", r.text,
                         "the page told a reader a possibly-live notice "
                         "was resolved")
        # #833: a page that cannot say whether a notice is in effect does
        # not show its instructions as if they were (they would read as
        # current); it says the words cannot be shown (the hand's draft).
        self.assertNotIn(said, r.text, "an unknown state showed the words")
        self.assertIn(CANNOT_DRAFT, r.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT fetch_count FROM spine.delivery_projections "
                        "WHERE delivery_id = %s", (delivery_id,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "an unrecognised state still counted")
        with self.assertRaises(psycopg.errors.CheckViolation) as refused:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.notices SET state = "
                            "'notice_superseded' WHERE notice_id = %s",
                            (notice,))
        self.assertEqual(refused.exception.diag.constraint_name,
                         "notices_state_check",
                         "a different guard refused the bogus state")

    def test_a_notice_with_NO_EXPIRY_never_says_None(self):
        """`spine.notices.expiry` is nullable — `expiry_in_flight` (0006)
        binds the NOT-NULL law only at `notice_active`, because "drafts
        lawfully carry none yet". So a notice whose incident has CLOSED may
        legally carry no expiry while its delivery rows and their tokens
        live on, and a resident who taps the SMS link the next day would
        have been told "This notice is valid until None" — an affirmative
        claim of validity with a Python sentinel where the date goes."""
        notice, rows, _ = self._sent_notice("noexp")
        token, _ = rows[0]
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'notice_resolved',"
                        " expiry = NULL WHERE notice_id = %s", (notice,))
        r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200)
        self.assertNotIn("None", r.text, "the page rendered a Python "
                                         "sentinel where a date goes")
        self.assertNotIn("valid until", r.text,
                         "the page claims a validity window it does not "
                         "have")
        self.assertIn("No expiry was recorded", r.text)

    def test_a_BOGUS_token_is_a_flat_404_no_enumeration_oracle(self):
        r = self.client.get(f"/n/{uuid.uuid4()}")
        self.assertEqual(r.status_code, 404)
        self.assertNotIn("ops-lead", r.text)

    def test_an_EXPIRED_notice_STILL_RENDERS_and_says_so(self):
        notice, rows, _ = self._sent_notice("exp")
        token, _ = rows[0]
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET expiry = now() - "
                        "interval '1 day' WHERE notice_id = %s", (notice,))
        r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200,
                         "an expired notice vanished — a silent rewrite of "
                         "what the institution told someone")
        self.assertIn("expired", r.text.lower(),
                      "the page does not say the notice expired")
        self.assertNotIn(
            "is valid until", r.text,
            "the page says the notice EXPIRED and that it IS valid until a "
            "past date — two claims in one breath, and the reader has to "
            "guess which the institution means")

    def test_RE_FETCHES_are_counted_and_never_RE_DATE_the_first(self):
        notice, rows, _ = self._sent_notice("two")
        token, delivery_id = rows[0]
        self.client.get(f"/n/{token}")
        with self.conn.cursor() as cur:
            cur.execute("SELECT first_fetched_at FROM "
                        "spine.delivery_projections WHERE delivery_id=%s",
                        (delivery_id,))
            first = cur.fetchone()[0]
        self.client.get(f"/n/{token}")
        self.client.get(f"/n/{token}")
        with self.conn.cursor() as cur:
            cur.execute("SELECT first_fetched_at, fetch_count FROM "
                        "spine.delivery_projections WHERE delivery_id=%s",
                        (delivery_id,))
            first_again, count = cur.fetchone()
        self.assertEqual(first_again, first,
                         "a later tap re-dated the first fetch")
        self.assertEqual(count, 3, "re-fetches were not counted")
        # and the schema itself refuses a re-dating, not just the code.
        with self.assertRaises(psycopg.errors.RaiseException):
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.delivery_projections SET "
                            "first_fetched_at = now() WHERE delivery_id=%s",
                            (delivery_id,))

    def test_the_page_carries_NO_OTHER_PERSONS_ANYTHING(self):
        """An SMS URL is inherently shareable — forwarded, screenshotted,
        pasted into a group chat. So the page must be safe in a stranger's
        hands: it may name the STAFF accountable for the notice (§5.6's
        triad is the whole point — a notice with no named human is what
        this company exists to refuse), and not one thing about any other
        recipient. This was asserted in prose before it was asserted in
        code."""
        notice, rows, _ = self._sent_notice("many", people=3)
        self.assertEqual(len(rows), 3, "the fixture did not fan out")
        token, delivery_id = rows[0]
        r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200)
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, endpoint, page_token FROM "
                        "spine.delivery_projections WHERE notice_id = %s "
                        "AND delivery_id <> %s", (notice, delivery_id))
            others = cur.fetchall()
        self.assertEqual(len(others), 2)
        for ref, endpoint, other_token in others:
            self.assertNotIn(ref, r.text, f"another member's ref leaked: {ref}")
            self.assertNotIn(endpoint, r.text,
                             "another member's phone number leaked")
            self.assertNotIn(str(other_token), r.text,
                             "another member's capability token leaked — the "
                             "page would hand a stranger their notice too")
        # nor this recipient's own contact details: the person holding the
        # link already knows their number, and printing it turns a shared
        # screenshot into a disclosure.
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, endpoint FROM "
                        "spine.delivery_projections WHERE delivery_id = %s",
                        (delivery_id,))
            mine_ref, mine_endpoint = cur.fetchone()
        self.assertNotIn(mine_endpoint, r.text,
                         "the page prints the recipient's own phone number")
        self.assertNotIn(mine_ref, r.text,
                         "the page prints the recipient's own member ref")

    def _window(self, seconds):
        """The ruled window is DATA (Q-28: 10 seconds). This module pins
        it to 0 in setUpClass; the witnesses below move the POLICY, never
        the clock, and put it back."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = %s WHERE "
                        "policy_key = 'page_fetch_suppression'",
                        (json.dumps({"seconds": seconds}),))

    def _leg(self, notice, channel):
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_token, delivery_id FROM "
                        "spine.delivery_projections WHERE notice_id = %s "
                        "AND channel = %s", (notice, channel))
            return cur.fetchone()

    def _fetch_record(self, delivery_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT fetch_count, first_fetched_at FROM "
                        "spine.delivery_projections WHERE delivery_id = %s",
                        (delivery_id,))
            return cur.fetchone()

    def test_a_FAST_DLR_does_NOT_END_the_window_EARLY(self):
        """**Q-28's DOCKETED DEFECT: THE ANCHOR MOVED.** The filter read
        `state = 'gateway_accepted' AND updated_at > now() - N` — a
        predicate on a state the record LEAVES. A carrier DLR two seconds
        after the accept moves the row to `carrier_delivered`, the
        predicate goes false, and the founder's ruled ten seconds end
        whenever the PROVIDER happens to answer: the handset preview fetch
        this window exists to drop is counted, on a clock nobody here
        controls. The ruling is untouched — N is still 10s, still the
        policy row — and only the anchor stops moving: the accept moment,
        recorded AT the move."""
        notice, rows, _ = self._sent_notice("dlr")
        token, delivery_id = rows[0]
        self._window(10)
        self.addCleanup(self._window, 0)
        # the carrier's fast report, which since #512 moves the SMS row
        # `dispatched → gateway_accepted` (`carrier_delivered` until then)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET state = "
                        "'gateway_accepted', updated_at = now() "
                        "WHERE delivery_id = %s", (delivery_id,))
        r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200, "the record cost the page")
        count, first = self._fetch_record(delivery_id)
        self.assertEqual(
            count, 0,
            "a fetch INSIDE the ruled window was counted because a fast "
            "DLR moved the row out of the filter's one-state predicate — "
            "the window was anchored on the provider's clock")
        self.assertIsNone(first, "the prefetch filled the first-fetch "
                                 "moment")
        self.assertIn("was not added", r.text,
                      "a suppressed fetch was disclosed as counted")

    def test_an_EMAIL_row_at_DISPATCHED_is_INSIDE_the_window_TOO(self):
        """**THE HOLE 0088 OPENED, ON THE CHANNEL WHERE IT MATTERS
        MOST.** §5.6a puts an ESP accept at `dispatched`, so after 0088 an
        email row's post-accept state was a word the one-state filter did
        not name at all and EVERY fetch on an email token counted,
        prefetch or not. Gmail's image proxy, Outlook SafeLinks and
        corporate scanners fetch links with no human anywhere near them —
        far more reliably than a handset previews an SMS."""
        # FOLDED HERE (the deletion batch after ruling 99's fan-out, G3b's
        # dispositions §5): THE PREMISE, MADE A WITNESS. This notice is
        # URGENT on a campus with no configured timezone, so it is SENT —
        # never refused for the missing clock (σ G3b-013 drops `urgent` from
        # the override and `_sent_notice` refuses it) — and its email leg is
        # DRIVEN on this pass to §5.6a's own accept rung, never held behind
        # the SMS (σ G3b-012 drops `urgent` from PARALLEL; the check just
        # below goes red). The tests it replaces:
        #   test_cascade.Cascade.test_URGENT_goes_PARALLEL_and_ignores_the_window
        #   test_cascade.Cascade.test_an_URGENT_notice_is_NEVER_blocked_by_the_missing_timezone
        #   test_cascade_wire.CascadeWire.test_URGENT_with_NO_campus_clock_still_SENDS
        #   test_cascade_wire.CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED
        # ponytail: `urgent` only here — the `critical` sub-case and the
        # accept moment's stamp are carried by the two restored (door 4565's
        # B2 and B3, σ D4565-B and σ D4565-F)
        #   test_cascade.Cascade.test_URGENT_goes_PARALLEL_and_ignores_the_window
        #   test_cascade_wire.CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED
        # — both listed above, restored, not replaced.
        notice, _, _ = self._sent_notice("mail", email=True)
        token, delivery_id = self._leg(notice, "email")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.delivery_projections "
                        "WHERE delivery_id = %s", (delivery_id,))
            self.assertEqual(cur.fetchone()[0], "dispatched",
                             "the urgent notice's email leg was not driven "
                             "to the ESP's accept rung on this pass")
        self._window(10)
        self.addCleanup(self._window, 0)
        r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200, "the record cost the page")
        count, first = self._fetch_record(delivery_id)
        self.assertEqual(count, 0,
                         "a scanner's fetch one second after the ESP "
                         "accept was counted — the window does not reach "
                         "email's own accept rung")
        self.assertIsNone(first, "the prefetch filled the first-fetch "
                                 "moment")
        self.assertIn("was not added", r.text)

    def test_the_MX_ANSWER_does_NOT_RE_OPEN_the_window(self):
        """**THE SAME DEFECT'S OTHER DIRECTION — AN UNDERCOUNT.** The
        webhook's `dispatched → gateway_accepted` move stamps `updated_at`
        at the WEBHOOK's arrival, so the ten seconds RE-OPENED minutes or
        hours after the accept and a real human tap inside them was
        silently dropped. The window here is ONE second and the witness
        waits it out, so nothing has to age a column: the accept is
        genuinely past, the MX answer is genuinely now."""
        notice, _, _ = self._sent_notice("mx", email=True)
        token, delivery_id = self._leg(notice, "email")
        self._window(1)
        self.addCleanup(self._window, 0)
        time.sleep(1.2)          # the accept is now OUTSIDE the window
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET state = "
                        "'gateway_accepted', updated_at = now() "
                        "WHERE delivery_id = %s", (delivery_id,))
        r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200, "the record cost the page")
        count, _ = self._fetch_record(delivery_id)
        self.assertEqual(count, 1,
                         "a human tap a full window after the ESP accept "
                         "was dropped because the MX answer re-opened the "
                         "window on the provider's clock")
        self.assertIn("was counted", r.text)

    def test_a_PREFETCH_inside_the_ruled_window_is_NOT_COUNTED(self):
        """Q-28, ruled 2026-08-07: fetches within 10 seconds of the
        gateway accept are the handset-prefetch window — no human is
        present, and counting them makes `fetch_count` a constant. The
        page still renders (the reader loses nothing) and its disclosure
        says the visit was NOT added, which is now true in a third way."""
        notice, rows, _ = self._sent_notice("pre")
        token, delivery_id = rows[0]
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = "
                        "'{\"seconds\": 10}' WHERE policy_key = "
                        "'page_fetch_suppression'")
        try:
            r = self.client.get(f"/n/{token}")
            self.assertEqual(r.status_code, 200,
                             "suppression cost the reader the page")
            self.assertIn("was not added", r.text,
                          "a suppressed fetch was disclosed as counted")
            with self.conn.cursor() as cur:
                cur.execute("SELECT fetch_count, first_fetched_at FROM "
                            "spine.delivery_projections WHERE "
                            "delivery_id = %s", (delivery_id,))
                count, first = cur.fetchone()
            self.assertEqual(count, 0, "a prefetch-window fetch counted")
            self.assertIsNone(first, "a prefetch filled the first-fetch "
                                     "moment")
            # ...and past the window — the human tapping later — the fetch
            # counts. **THIS LEG USED TO AGE `updated_at`, AND THE ANCHOR
            # MOVED HOUSES.** The window now measures from `accepted_at`,
            # which 0089 makes FILL-ONCE at the schema: no witness can age
            # it, by design (the whole point is an anchor that does not
            # move). So this waits out a one-second window instead — real
            # time against a real clock, which is the stronger witness
            # anyway.
            self._window(1)
            time.sleep(1.2)
            r = self.client.get(f"/n/{token}")
            self.assertIn("was counted", r.text)
            with self.conn.cursor() as cur:
                cur.execute("SELECT fetch_count FROM "
                            "spine.delivery_projections WHERE "
                            "delivery_id = %s", (delivery_id,))
                self.assertEqual(cur.fetchone()[0], 1,
                                 "the aged fetch did not count")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.send_policy SET value = "
                            "'{\"seconds\": 0}' WHERE policy_key = "
                            "'page_fetch_suppression'")

    def test_the_FIRST_counted_fetch_SEALS_page_fetched_with_the_band(self):
        """Q-27, ratified 2026-08-07: `delivery.page_fetched` joins the
        chain — on the FIRST counted fetch only (a per-fetch seal would
        hand any stranger holding the URL an unbounded chain-append
        primitive), with the ruled band: delivery_id, fetch_count,
        first_fetched_at, and NOTHING about the requester."""
        notice, rows, _ = self._sent_notice("seal")
        token, delivery_id = rows[0]
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id FROM spine.notices WHERE "
                        "notice_id = %s", (notice,))
            card_id = cur.fetchone()[0]
        self.client.get(f"/n/{token}")
        self.client.get(f"/n/{token}")
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "card_id = %s AND literal = "
                        "'delivery.page_fetched'", (card_id,))
            seals = cur.fetchall()
        self.assertEqual(len(seals), 1,
                         "the seal is not first-fetch-only — every tap "
                         "appends to the chain, an abuse primitive on an "
                         "unauthenticated URL")
        payload = seals[0][0]
        self.assertEqual(payload["delivery_id"], str(delivery_id))
        self.assertEqual(payload["fetch_count"], 1)
        self.assertIn("first_fetched_at", payload)
        # THE BAND: nothing about the requester, ever. Asserted against
        # the ruled words, not against a list read from the payload.
        for banned in ("user_agent", "ua", "ip", "address", "geo",
                       "location"):
            self.assertNotIn(banned, payload,
                             f"the seal carries {banned!r} — outside the "
                             "ruled band")

    def test_the_TOKEN_is_a_capability_the_schema_freezes(self):
        notice, rows, _ = self._sent_notice("tok")
        _, delivery_id = rows[0]
        with self.assertRaises(psycopg.errors.RaiseException):
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.delivery_projections SET "
                            "page_token = gen_random_uuid() WHERE "
                            "delivery_id = %s", (delivery_id,))


class EmailStopLink(unittest.TestCase):
    """RULING 116 (2026-09-25), G-J1-b2: *"STOP withholds only the channel it
    arrived on; email opt-out arrives with the first email's own link."*

    **THE WAYS IT CAN FAIL, WRITTEN BEFORE THE CODE (doctrine §4):**
      * an email leaves without the link, or only the first one carries it;
      * the link does not verify (the worker's signer and the API's reader
        disagree), or spells the address in the URL;
      * OPENING the link stops the email — a mail scanner's fetch would stop
        it for the member and spend the link;
      * using it withholds more than email (the same person's text, another
        person's email) or silences an emergency (Q-38's band);
      * using it does not withhold the next routine email;
      * a forged link (a flipped byte, another key, another campus, a text
        message's row, no row, a session token, garbage) or a used one acts,
        or refuses in words that vary with the cause — or in words none of
        which is true when the campus's key changed (door 4612's A1);
      * two POSTs of one link racing answer the member a 500 (door 4612's
        A1, its D8/E2);
      * an operator-session signature, under the same deploy key, reads as a
        stop link (door 4612's A5, its sD).

    Driven over the fake wires, through `run_send`, `release_deferred` and
    the app's own route, one Stop Hall per test so no test's stop is
    another's precondition.
    """

    BASE = "https://notice.example.edu"

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_PAGE_BASE_URL"] = cls.BASE
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        # A campus clock, and a quiet window six hours from now: a ROUTINE
        # notice here is decided by consent and the cascade, never held for
        # the night and never refused for want of a clock (Q-31/Q-32 are not
        # this suite's subject).
        quiet = (datetime.now(timezone.utc) + timedelta(hours=6)).strftime(
            "%H")
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("UPDATE spine.tenants SET timezone = 'UTC' "
                        "WHERE tenant_id = %s", (T1,))
            cur.execute("UPDATE spine.send_policy SET value = %s WHERE "
                        "policy_key = 'quiet_hours'",
                        (json.dumps({"start": f"{quiet}:00",
                                     "end": f"{quiet}:01"}),))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (116)',"
                "'2026-09-25','the email-stop campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, ontology,
                 '{"source":"synthetic fixture","ingestion_run":"116"}'))
            for sfx in ("first", "only", "forge", "race"):
                space = f"space-stop-{sfx}"
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, ontology, space, f"Stop Hall {sfx}"))
                # two residents each, 555-01xx and example.edu only.
                for who, phone in (("a", "+12015550150"), ("b", "+12015550151")):
                    ref = f"stop-{sfx}-{who}"
                    cur.execute(
                        "INSERT INTO spine.memberships (tenant_id, "
                        "member_ref, entity_ref, relation, valid_from, "
                        "source, as_of, mirrored_at) VALUES (%s,%s,%s,"
                        "'residence',%s,'sis.housing',%s,%s)",
                        (T1, ref, space, NOW - timedelta(days=30),
                         NOW - timedelta(hours=1), NOW))
                    for channel, endpoint in (("sms", phone),
                                              ("email",
                                               f"{ref}@example.edu")):
                        cur.execute(
                            "INSERT INTO spine.member_contacts (tenant_id, "
                            "member_ref, channel, endpoint, source, as_of, "
                            "mirrored_at) VALUES (%s,%s,%s,%s,"
                            "'sis.contacts',%s,%s)",
                            (T1, ref, channel, endpoint,
                             NOW - timedelta(hours=1), NOW))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _send(self, sfx, urgency):
        """One notice to Stop Hall `sfx`'s two residents at `urgency`, signed
        and driven over the fake wires. Returns (notice_id, phones, mail)."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card,
            entities=[f"space-stop-{sfx}"], owner_ref="ops-lead", now=NOW,
            urgency=urgency)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"], approver_ref=APPROVER,
                        reason="the outage affects Stop Hall")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            outbox = str(cur.fetchone()[0])
        phones, mail = Adapter(), EmailAdapter()
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant=f"w-stop-{uuid.uuid4().hex[:8]}", adapter=phones,
                 email_adapter=mail)
        return drafted["notice_id"], phones, mail

    def _link(self, mail, address):
        """The opt-out link's PATH, read off the one email `address` got."""
        [body] = [b for e, _, b, _ in mail.sent if e == address]
        found = re.search(re.escape(self.BASE) + r"(/stop-email/\S+)", body)
        self.assertIsNotNone(found, "the email carries no opt-out link — "
                                    "ruling 116: it arrives with the email")
        return found.group(1)

    def _stops(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT channel, endpoint, suppressed, source FROM "
                        "spine.channel_suppressions WHERE tenant_id = %s",
                        (T1,))
            return set(cur.fetchall())

    def _rows(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, channel, state, detail FROM "
                        "spine.delivery_projections WHERE tenant_id = %s "
                        "AND notice_id = %s", (T1, notice))
            return {(m, c): (s, d) for m, c, s, d in cur.fetchall()}

    def _email_row(self, notice, address):
        with self.conn.cursor() as cur:
            cur.execute("SELECT delivery_id FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND notice_id = %s AND "
                        "channel = 'email' AND endpoint = %s",
                        (T1, notice, address))
            return str(cur.fetchone()[0])

    def test_a_FIRST_EMAIL_carries_a_WORKING_link_and_so_does_the_NEXT(self):
        a, b = "stop-first-a@example.edu", "stop-first-b@example.edu"
        notice, _, mail = self._send("first", "urgent")
        self.assertEqual(sorted(e for e, *_ in mail.sent), [a, b])
        link = self._link(mail, a)
        self.assertNotEqual(link, self._link(mail, b),
                            "two people got the same opt-out link")
        self.assertNotIn("@", link, "the link spells an address")
        self.assertNotIn("stop-first", link, "the link names a person")
        before = self._stops()
        page = self.client.get(link)
        self.assertEqual(page.status_code, 200, page.text)
        self.assertIn("<form method=post>", page.text)
        self.assertIn("Opening this page changed nothing", page.text)
        self.assertNotIn(a, page.text, "the page prints the address")
        self.assertEqual(self._stops(), before,
                         "OPENING the link stopped the email — a mail "
                         "scanner's fetch would stop it for the member and "
                         "spend the link")
        # the artifact the human signed records what the wire appends
        # (D-086 (2); F-A45-7 fork (a)) — the opt-out line included.
        with self.conn.cursor() as cur:
            cur.execute("SELECT a.artifact FROM spine.notices n "
                        "JOIN spine.approvals a "
                        "  ON a.approval_id = n.approval_id "
                        "WHERE n.notice_id = %s", (notice,))
            self.assertIn("/stop-email/{token}",
                          cur.fetchone()[0]["link_rule"])
        _, _, later = self._send("first", "urgent")
        self.assertNotEqual(self._link(later, a), link,
                            "the next email re-used the first one's link")

    def test_the_link_withholds_ROUTINE_EMAIL_to_that_address_and_NOTHING_ELSE(  # noqa: E501
            self):
        a, b = "stop-only-a@example.edu", "stop-only-b@example.edu"
        first, _, mail = self._send("only", "urgent")
        before = self._stops()
        done = self.client.post(self._link(mail, a))
        self.assertEqual(done.status_code, 200, done.text)
        self.assertIn("Routine email to this address is stopped", done.text)
        self.assertNotIn(a, done.text, "the page prints the address")
        self.assertEqual(
            self._stops() - before,
            {("email", a, True, f"email_link:{self._email_row(first, a)}")},
            "the link wrote something other than ONE email opt-out for "
            "that address")
        # THE NEXT ROUTINE NOTICE: her text still goes, her email is
        # withheld at the mint, and the other resident's email is held only
        # by the cascade window.
        notice, phones, mail = self._send("only", "routine")
        self.assertEqual(sorted(e for e, *_ in phones.sent),
                         ["+12015550150", "+12015550151"],
                         "the email opt-out stopped a text (116: per "
                         "channel)")
        self.assertEqual(mail.sent, [])
        rows = self._rows(notice)
        self.assertEqual(rows[("stop-only-a", "email")],
                         ("endpoint_suppressed", "opted_out"),
                         "her next routine email was not withheld")
        self.assertEqual(rows[("stop-only-b", "email")][0], "queued")
        # the cascade's clock passes (the lawful direction) and the held
        # email goes — to the other resident alone, carrying its own link.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET "
                        "deferred_until = now() - interval '1 second' "
                        "WHERE tenant_id = %s AND notice_id = %s "
                        "AND channel = 'email' AND state = 'queued'",
                        (T1, notice))
        held = EmailAdapter()
        release_deferred(self.conn, tenant_id=T1, adapter=Adapter(),
                         email_adapter=held)
        self.assertEqual([e for e, *_ in held.sent], [b],
                         "the opt-out withheld another person's email, or "
                         "let hers through at release")
        self.assertIsNotNone(self._link(held, b))
        # AN EMERGENCY STILL REACHES HER ADDRESS (Q-38's band, untouched).
        _, _, urgent = self._send("only", "urgent")
        self.assertEqual(sorted(e for e, *_ in urgent.sent), [a, b],
                         "the email opt-out silenced an urgent notice")

    def test_a_FORGED_or_USED_link_is_REFUSED_flat_and_WRITES_NOTHING(self):
        a = "stop-forge-a@example.edu"
        notice, _, mail = self._send("forge", "urgent")
        link = self._link(mail, a)
        token = link.rsplit("/", 1)[1]
        from packages.spine.api.session import mint_token
        from packages.spine.notify.send import email_stop_token
        with self.conn.cursor() as cur:
            cur.execute("SELECT channel, delivery_id FROM "
                        "spine.delivery_projections WHERE tenant_id = %s "
                        "AND notice_id = %s AND recipient_ref = %s",
                        (T1, notice, "stop-forge-a"))
            row = dict(cur.fetchall())
        with mock.patch.dict(os.environ,
                             {"SPINE_SESSION_SECRET": "another-campus-key"}):
            other_key = email_stop_token(T1, row["email"])
        forged = {
            "a flipped byte": (token[:60] + ("B" if token[60] == "A" else "A")
                               + token[61:]),
            "another key": other_key,
            "another campus": email_stop_token(str(uuid.uuid4()),
                                               row["email"]),
            "a text message's row": email_stop_token(T1, row["sms"]),
            "no row at all": email_stop_token(T1, uuid.uuid4()),
            "a session token": mint_token(str(uuid.uuid4()), T1),
            "garbage": "not-a-token",
        }
        before, refusals = self._stops(), set()
        for why, bad in forged.items():
            for verb in ("get", "post"):
                with self.subTest(forged=why, verb=verb):
                    r = getattr(self.client, verb)(f"/stop-email/{bad}")
                    self.assertEqual(r.status_code, 404, f"{why}: {r.text}")
                    refusals.add(r.text)
        self.assertEqual(self._stops(), before, "a forged link wrote")
        self.assertEqual(len(refusals), 1,
                         "the refusal varies with its cause — an oracle")
        self.assertIn("a different key", next(iter(refusals)),
                      "a genuine link signed under a key the campus no "
                      "longer checks with (a rotation, or an unset key in "
                      "either runtime) is refused in words none of which "
                      "is then true")
        self.assertEqual(self.client.post(link).status_code, 200)
        for verb in ("get", "post"):
            again = getattr(self.client, verb)(link)
            self.assertEqual((again.status_code, again.text),
                             (404, next(iter(refusals))),
                             f"a USED link answered a {verb} as if unused")
        self.assertEqual(len(self._stops() - before), 1,
                         "the used link wrote a second time")

    def test_two_RACING_POSTs_of_one_link_one_STOPS_the_other_REFUSED_flat(
            self):
        """A double-submit (door 4612's A1; its D8/E2): both POSTs pass the
        check before either writes, the one-live index refuses the loser, and
        the member must meet the flat refusal, never a 500, while the
        winner's stop stands.

        THE INTERLEAVING IS FORCED, NOT HOPED FOR. A third writer holds an
        uncommitted live row for the same address, so both POSTs pass the
        check (the row is invisible to them) and both wait at the index;
        once both wait, it rolls back, one POST inserts, and the other meets
        that insert at the index."""
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        a = "stop-race-a@example.edu"
        _, _, mail = self._send("race", "urgent")
        link = self._link(mail, a)
        before, answers = self._stops(), []

        def post():
            answers.append(TestClient(app, raise_server_exceptions=False)
                           .post(link))

        third = psycopg.connect(db_util.DSN)   # one open transaction
        try:
            with third.cursor() as cur:
                cur.execute("INSERT INTO spine.channel_suppressions "
                            "(tenant_id, channel, endpoint, suppressed, "
                            "source, as_of) VALUES (%s,'email',%s,true,"
                            "'the third writer',now())", (T1, a))
            racers = [threading.Thread(target=post) for _ in range(2)]
            for racer in racers:
                racer.start()
            deadline = time.monotonic() + 30
            while True:
                with self.conn.cursor() as cur:
                    cur.execute("SELECT count(*) FROM pg_locks WHERE "
                                "locktype = 'transactionid' AND NOT granted")
                    if cur.fetchone()[0] == 2:
                        break
                self.assertLess(time.monotonic(), deadline,
                                "the two POSTs never both reached the index")
                time.sleep(0.05)
        finally:
            third.rollback()
            third.close()
        for racer in racers:
            racer.join(30)
        got = sorted((r.status_code, r.text) for r in answers)
        self.assertEqual([code for code, _ in got], [200, 404],
                         "two racing POSTs did not answer one stop and one "
                         f"flat refusal: {[(c, t[:60]) for c, t in got]}")
        self.assertEqual(got[1][1],
                         self.client.post("/stop-email/not-a-token").text,
                         "the loser's refusal is not the flat one")
        self.assertEqual(len(self._stops() - before), 1,
                         "the race wrote other than one suppression")

    def test_a_SESSION_signature_never_reads_as_a_STOP_link(self):
        """Domain separation (door 4612's A5, its sD). The stop MAC and the
        operator session's share the deploy's key, so a session signature
        over the same bytes must never verify as a link. The session signer
        signs only ASCII, so the ids here are ASCII ('0's for the campus,
        '1's for the row) — the one shape it could ever sign; no production
        caller signs chosen bytes today, which is why this is a witness and
        not an exploit. The control shows the same shape verifies when the
        stop signer signs it, so the refusal is the separation's."""
        from packages.spine.api import session
        from packages.spine.notify.send import (email_stop_token,
                                                read_email_stop_token)
        ids = b"0" * 16 + b"1" * 16
        campus = str(uuid.UUID(bytes=ids[:16]))
        row = str(uuid.UUID(bytes=ids[16:]))
        with mock.patch.dict(os.environ,
                             {"SPINE_SESSION_SECRET": "one-deploy-key"}):
            self.assertEqual(
                read_email_stop_token(email_stop_token(campus, row), campus),
                row, "the control: the stop signer's own token is refused")
            mac = session._b64d(session._sign(ids.decode("ascii")))
            borrowed = base64.urlsafe_b64encode(ids + mac).rstrip(b"=")
            self.assertIsNone(
                read_email_stop_token(borrowed.decode("ascii"), campus),
                "an operator-session signature reads as an email stop link")


if __name__ == "__main__":
    unittest.main()
