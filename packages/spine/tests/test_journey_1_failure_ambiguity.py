"""ESSENTIAL JOURNEY 1, A FAILURE PATH — A U3 STEP THAT ABSTAINS, walked as
one story.

**WHAT THIS WALKS.** `test_journey_1_member_reports.py` names, under its legs
not walked, "a U3 step that ABSTAINS (J-1.ambiguity's other half; ⑤ walks
only the ambiguity gap)", and the ledger row J-1.ambiguity
(`exchange/CAPABILITY_LEDGER.md`) says "U3 abstention is not walked". This
module walks it: a member reports by web; the worker's beat understands the
report, and the mind declines U3 in the contract's own shape (`contracts.py`
law 2: abstention is a member of every step's output, not an error; the one
cause a model may return is `low_confidence`, `MODEL_DECLINABLE_CAUSES`);
the pipeline parks the card in `triage_review` and routes nothing on a guess
(§5.1's U3 gate, "never a guessed entity"); a signed-in seat sees it on the
queue; an unwitnessed caller is refused and writes nothing, and a body that
names the human is refused; a witnessed seat ratifies, and the next beat's
`ratified` organ routes the card and drafts a notice; and the route's export
is verified by the published verifier IN ITS OWN PROCESS with the CA and the
head pinned, where the stranger reads, in order, the member's report, the
machine's declination at U3, the seat's `claim.ratified`, the route and the
draft.

**WHICH SIDE OF THE LINE EACH ACT IS ON** (the living loop's rule, as
journey 1 states it): after the fixture this file calls no organ. Every
member act and every human act is an HTTP route; every machine act is
`worker.beat`; everything else is a read (a row) or a refusal probe that
writes nothing.

| leg | act | who |
|---|---|---|
| ① report | `POST /api/reports` | the MEMBER |
| ② understanding | **BEAT 1**, U3 declined `low_confidence` | the WORKER |
| ③ the queue | `GET /api/console/queue`, signed in | NAMED HUMAN |
| ④ ratify | `POST …/ratify`: no session (401), a body naming the human (422), the honest body (200) | ANYONE · NAMED HUMAN |
| ⑤ carried on | **BEAT 2**, the `ratified` organ routes and drafts | the WORKER |
| ⑥ the stranger | **BEAT 3** folds and anchors · `GET …/export` · `verifier/verify_libration_export.py` | worker · named human · ANOTHER PROCESS |

**THE SEAM, NAMED.** `worker.beat(conn, *, tenant_id, adapter,
understanding, sign, window_at, now, trusted_ca_pem)` takes the mind as its
`understanding` argument, a `worker.Understanding` namedtuple (`call
prompts_for model_for taxonomy_release window_at health provider`); the
worker hands `understanding.call` to the real pipeline
(`walk.understand_and_route` → `run_pipeline`). This module builds that
bundle exactly as journey 1's `_beat` does. Its answers are the living
loop's `_confident` for every step but U3; for U3 the stub returns the
contract's declination as a provider's parsed JSON would arrive —
`{"abstained": True, "cause": "low_confidence", "detail": …}` — which
`runs.parse_response` reads. The abstention enters through
`Understanding.call` and nowhere else: no `Abstained` object is built here
and no abstention row is written.

**WHAT THIS CANNOT DO.** The model is a stub — the living loop's
`_confident`, and one declination at U3 — so every `ai_run` sealed here is a
seal of a stub. The campus window is a stub too (`WINDOW`). No provider's
real declination rate is measured: whether a real model ever returns this
shape, and how often, is outside this file. `refusal` is unproducible on
main (`contracts.py`: nothing produces it until a client reads a
`stop_reason`), so the only declination walked is `low_confidence`. There is
no ratify screen (the ledger's "there is no screen"), so the human's act is
walked by API only. The member's status-page words are not asserted here.
Nothing is approved or sent: the story ends at a draft no human has signed.
For the two refused ratifies, writing nothing is measured as no change
to a row of any base table and to the last value of any sequence; a
change to the catalog alone, a comment on a table for example, is
outside that measure.
"""
import json
import os
import pathlib
import sys
import unittest
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_living_loop as living  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth)

T1 = db_util.TENANT
#: The living loop's campus, clock and seat (`test_living_loop.py`).
HALL, ANNEX, DESK, NOW, SEAT = (living.HALL, living.ANNEX, living.DESK,
                                living.NOW, living.SEAT)
#: The reporter journey 1's ⑤ uses. Fictional.
WREN = "wren@example.edu"
WINDOW = lambda now: "business_hours"  # noqa: E731 — the seam, as a stub
#: The stub's own words for why it declines: a prose field, so the seal
#: must withhold it (`runs._PROSE_FIELDS`).
DECLINED = "The note names two buildings and I cannot tell which one."


def _declines_u3(step):
    """Every step but U3 gets the confident answer. U3 declines instead, in
    the contract's own shape, giving the one cause a model may return."""
    if step == "u3":
        return {"abstained": True, "cause": "low_confidence",
                "detail": DECLINED}
    return living._confident(step)


class JourneyOneAbstention(unittest.TestCase):
    # Reused whole from the living loop: its sign-in, its local authority
    # (a real RFC-3161 signer and the CA a stranger pins) and its skeptic
    # (the route's export, verified by the CLI in another process).
    _sign_in = living.LivingLoop._sign_in
    _authority = living.LivingLoop._authority
    _skeptic = living.LivingLoop._skeptic

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api import app as api
        cls.client = TestClient(api.app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        # THE CAMPUS — the release, hall, annex, desk, the `route_to` edge
        # and the residents' memberships and SMS contacts, so
        # `living._confident` names places that exist and a routed card
        # has an audience to draft for.
        # ponytail: copied from journey 1's setUpClass, not imported —
        # that module is queued to be rewritten, and importing its class
        # would run its whole evening here; a shared campus helper if a
        # third journey needs the same fixture.
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (C2-1)',"
                "'2026-08-13','the living-loop campus')", (living.RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, living.RELEASE, ontology,
                 '{"source":"synthetic fixture","ingestion_run":"j1-u3"}'))
            for node, kind, label in ((HALL, "space", "Loop Hall"),
                                      (ANNEX, "space", "Loop Annex"),
                                      (DESK, "duty_seat", "Loop Facilities")):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, living.RELEASE, ontology, node, kind, label))
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s,%s,%s,'route_to',%s,%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}',"
                "'{\"issue_class\":\"utility.electric_power\"}')",
                (T1, living.RELEASE, ontology, HALL, DESK))
            for ref, endpoint in living.EP.items():
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T1, ref, HALL, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'sms',%s,'sis.contacts',"
                    "%s,%s)",
                    (T1, ref, endpoint, NOW - timedelta(hours=1), NOW))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    # ── the worker's clock, and the reads ───────────────────────────────
    def _beat(self, answers=None):
        """ONE beat of the real worker: the stub mind (when the story has a
        card to understand), the fake wire, the local authority and the
        campus window — the seams `worker.beat` takes as arguments."""
        mind = answers and worker.Understanding(
            call=lambda step, prompt, on_progress: answers(step),
            prompts_for=living._scripted_prompt,
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0", window_at=WINDOW,
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True)))
        out = worker.beat(self.conn, tenant_id=T1,
                          adapter=living.FakeWire(), understanding=mind,
                          sign=self.sign, window_at=WINDOW, now=NOW,
                          trusted_ca_pem=None)
        self.assertEqual(out["errors"], {},
                         f"a beat refused in an organ: {out}")
        return out

    def _card(self, card_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, overlay FROM spine.cards WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card_id))
            return cur.fetchone()

    def _staged(self, card_id, literal):
        """The payloads staged for `card_id` under `literal`, oldest
        first (rows staged in one transaction share `created_at`)."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s AND literal = %s "
                        "ORDER BY created_at",
                        (T1, card_id, literal))
            return [p for (p,) in cur.fetchall()]

    def _tables(self):
        """The base tables of every schema but pg_catalog and
        information_schema, as (schema, table) pairs, read on the
        connection of the fixture. The snapshot and the whole-store scan
        both read this one list."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT table_schema, table_name FROM "
                        "information_schema.tables WHERE table_type = "
                        "'BASE TABLE' AND table_schema NOT IN "
                        "('pg_catalog', 'information_schema')")
            return cur.fetchall()

    def _store(self):
        """A snapshot of the test database, read on the connection of the
        fixture. For each base table of _tables it keeps the row count and
        an md5 of the text of the rows joined in sorted order, and for
        each sequence in every schema but pg_catalog and
        information_schema it keeps the last value, under its name with
        the prefix sequence and a space; no table and no sequence is left
        out. Outside the snapshot: a change to the catalog alone (a
        comment on a table, for example), a large object, a notification,
        a file, a log line, a message to another process, and a write that
        lands after the comparison."""
        # ponytail: every row of every table is read and hashed, which is
        # cheap at the size of this fixture; a per-table change log fed
        # by triggers if the store ever grows past that.
        found = {}
        tables = self._tables()
        with self.conn.cursor() as cur:
            for schema, table in tables:
                cur.execute(sql.SQL(
                    "SELECT count(*), md5(coalesce(string_agg("
                    "ROW(t.*)::text, chr(10) ORDER BY ROW(t.*)::text), "
                    "'')) FROM {} AS t").format(
                        sql.Identifier(schema, table)))
                found[f"{schema}.{table}"] = cur.fetchone()
            cur.execute("SELECT schemaname, sequencename, last_value "
                        "FROM pg_sequences WHERE schemaname <> "
                        "'pg_catalog' AND schemaname <> "
                        "'information_schema'")
            for schema, name, last in cur.fetchall():
                found[f"sequence {schema}.{name}"] = last
        return found

    def _moved(self, before):
        """The names of the tables whose row count or md5 differ between
        the snapshot taken before the act and a fresh one, and of the
        sequences whose last value differs, as sorted _store keys. It first
        requires that snapshot to hold spine.cards and spine.event_staging
        with a row each, so a snapshot that read no table cannot pass a
        write."""
        for name in ("spine.cards", "spine.event_staging"):
            self.assertGreaterEqual(
                before.get(name, (0, None))[0], 1,
                f"the snapshot did not read {name} with a row in it")
        after = self._store()
        return sorted(name for name in before.keys() | after.keys()
                      if before.get(name) != after.get(name))

    def _holding(self, text):
        """The sorted names of the base tables of _tables that have a row
        whose row text holds text, read on the connection of the fixture.
        A bytea value is rendered in hex in the row text, so the scan does
        not see text inside one."""
        found = []
        with self.conn.cursor() as cur:
            for schema, table in self._tables():
                cur.execute(sql.SQL(
                    "SELECT count(*) FROM {} AS t WHERE "
                    "strpos(ROW(t.*)::text, %s) > 0").format(
                        sql.Identifier(schema, table)), (text,))
                if cur.fetchone()[0]:
                    found.append(f"{schema}.{table}")
        return sorted(found)

    # ── THE STORY ───────────────────────────────────────────────────────
    # ponytail: one method, so the first red leg hides every leg after it;
    # split per leg, each on its own tenant, if a red ever needs the later
    # legs measured in the same run.
    def test_a_U3_ABSTENTION_waits_for_a_NAMED_HUMAN_and_a_STRANGER_SEES_IT(
            self):
        self.sign, _, ca_path = self._authority()

        # ── ① THE MEMBER REPORTS, BY WEB.
        r = self.client.post("/api/reports", json={
            "reporter_ref": WREN,
            "content_text": "The lights are out by the north stairwell and "
                            "I am not sure which building that is."})
        self.assertEqual(r.status_code, 200,
                         f"the member's report was refused: {r.text}")
        self.assertEqual(r.json()["disposition"], "admitted",
                         f"the member's report was not admitted: {r.text}")
        card = r.json()["card_id"]

        # ── ② BEAT 1 — the mind declines U3 in the contract's own shape.
        # (a) the beat is clean, and the card went to a person.
        b1 = self._beat(_declines_u3)
        self.assertEqual(b1["understanding"]["to_a_human"], 1,
                         f"an abstained card was not handed to a person: "
                         f"{b1['understanding']}")
        # (b) parked, and nothing routed or drafted on a guess.
        self.assertEqual(self._card(card), ("triage_review", "none"),
                         "an abstained card was not parked for a person")
        for literal in ("route.resolved", "notice.drafted"):
            self.assertEqual(self._staged(card, literal), [],
                             f"an abstained card was routed on a guess "
                             f"({literal} staged)")
        # (c) the abstention is the model's own declination and nothing
        # else, read back from the stores that hold it.
        with self.conn.cursor() as cur:
            cur.execute("SELECT output, confidence FROM spine.ai_runs "
                        "WHERE tenant_id = %s AND card_id = %s AND "
                        "step = 'u3'", (T1, card))
            [(sealed, confidence)] = cur.fetchall()
        self.assertEqual(
            (sealed.get("abstained"), sealed.get("cause"), confidence),
            (True, "low_confidence", None),
            f"U3's sealed run is not the model's declination: {sealed}")
        # U5 is not asked (`pipeline.STEPS_WITHOUT_AN_INPUT`): its
        # structural skip is sealed beside U3's declination on this card,
        # and the pipeline does not count it as degraded.
        self.assertEqual(
            sorted((p["step"], p["cause"])
                   for p in self._staged(card, "understand.abstained")),
            [("u3", "low_confidence"), ("u5", "not_dispatched")],
            "the staged abstentions are not U3's declination beside U5's "
            "structural skip")
        [concluded] = self._staged(card, "understand.pipeline_degraded")
        self.assertEqual(
            (concluded["steps_degraded"], concluded["cause"],
             concluded["needs_operator"]),
            (["u3"], ["low_confidence"], True),
            f"the understanding did not conclude on U3's declination: "
            f"{concluded}")
        # …and the stub's own words never reach the unerasable row.
        self.assertNotIn("detail", sealed,
                         "a model's prose was sealed into ai_runs")
        self.assertIn("detail", sealed.get("_prose_withheld", []),
                      "the seal does not say it withheld the declination's "
                      "words")
        self.assertNotIn(DECLINED, json.dumps(sealed),
                         "the declination's words reached the sealed row")

        # ── ③ THE QUEUE — a signed-in seat sees the card.
        self._sign_in()
        queue = self.client.get("/api/console/queue")
        self.assertEqual(queue.status_code, 200, queue.text)
        self.assertIn(card, [row["card_id"] for row in queue.json()["rows"]],
                      "the parked card is not on the seat's queue")

        # ── ④ RATIFY — only a witnessed seat, never a named body.
        claims = {"issue_class": "utility.electric_power", "entity_ref": HALL,
                  "urgency": "elevated", "safety_adjacent": False,
                  "reason": "the north stairwell is in the hall"}
        self.client.cookies.clear()
        before = self._store()
        self.assertEqual(self.client.post(
            f"/api/console/cards/{card}/ratify", json=claims).status_code,
            401, "an unwitnessed caller ratified a card")
        self.assertEqual(self._staged(card, "claim.ratified"), [],
                         "a refused ratification was written")
        # The 401 must leave every base table and every sequence as it
        # was, not only the claim.ratified rows of the card.
        moved = self._moved(before)
        self.assertEqual(moved, [], f"the refused unwitnessed ratify changed "
                                    f"these tables or sequences: {moved}")
        self._sign_in()
        before = self._store()
        self.assertEqual(self.client.post(
            f"/api/console/cards/{card}/ratify",
            json={**claims, "actor_ref": "somebody-else"}).status_code, 422,
            "a body named the human who ratified")
        moved = self._moved(before)
        self.assertEqual(moved, [], f"the refused named-body ratify changed "
                                    f"these tables or sequences: {moved}")
        ratified = self.client.post(f"/api/console/cards/{card}/ratify",
                                    json=claims)
        self.assertEqual(ratified.status_code, 200,
                         f"the witnessed seat's ratification was refused: "
                         f"{ratified.text}")
        self.assertEqual(self._card(card), ("triaged", "none"),
                         "the ratified card did not move to triaged")

        # ── ⑤ BEAT 2 — the `ratified` organ carries it on.
        b2 = self._beat()
        self.assertEqual(b2["ratified"], {"routed": 1, "drafted": 1,
                                          "unclaimed": 0, "failures": []},
                         "the ratified card was not carried on")
        self.assertEqual(self._card(card), ("active", "none"),
                         "the routed card is not active")

        # ── ⑥ THE STRANGER. One beat folds and anchors; the route's export
        # is verified by the published CLI in its own process, the CA and
        # the head pinned.
        self._beat()
        mine = [e for e in self._skeptic(card, ca_path)
                if e["card_id"] == card]
        acts = [(e["literal"], e["actor_type"], e["actor_ref"]) for e in mine]
        self.assertEqual(acts[0], ("report.received", "human", WREN),
                         f"the verified chain does not open on her report: "
                         f"{acts}")
        # The machine's declination, read from the VERIFIED events: U3,
        # `low_confidence`, and the conclusion that a person must decide.
        declined = [e["payload"] for e in mine
                    if e["literal"] == "understand.abstained"]
        self.assertEqual(sorted((p["step"], p["cause"]) for p in declined),
                         [("u3", "low_confidence"), ("u5", "not_dispatched")],
                         "the verified chain cannot tell that U3 declined")
        [verdict] = [e["payload"] for e in mine
                     if e["literal"] == "understand.pipeline_degraded"]
        self.assertEqual((verdict["steps_degraded"], verdict["cause"],
                          verdict["needs_operator"]),
                         (["u3"], ["low_confidence"], True),
                         "the verified chain does not conclude on U3's "
                         "declination")
        rest = acts
        for act in (("understand.abstained", "ai_run"),
                    ("understand.pipeline_degraded", "system_job"),
                    ("claim.ratified", "human", SEAT),
                    ("route.resolved",), ("notice.drafted",)):
            at = [i for i, a in enumerate(rest) if a[:len(act)] == act]
            self.assertTrue(at, f"the verified chain is missing {act} after "
                                f"the acts before it ({acts})")
            rest = rest[at[0] + 1:]

        # The whole sentence of the stub, exactly as it sends it, must be
        # absent from every event staged for this card, under any literal:
        # a staged row is never deleted and its payload never rewritten
        # (migration 0131), so these rows are one record that cannot be
        # erased. The chain in spine.events cannot be erased either, and
        # the export the stranger receives is the record that leaves the
        # store: the checks after this one read both. Every scan here
        # looks for the exact whole sentence. A fragment of it, or the
        # sentence in another encoding, is outside the scans. The pins at
        # the end compare these records whole, every key and value: the
        # staged and verified payloads of claim.ratified,
        # understand.abstained and understand.pipeline_degraded, and the
        # output U3 sealed in spine.ai_runs. Everywhere else the scans
        # read, in the card's other staged payloads, in the other rows and
        # columns of every table and in the rest of the export, a
        # fragment or another encoding is outside the scans and the pins.
        # The store scan reads row text, where a bytea value is hex, so
        # the chain's canonical bytes are outside it; the verifier
        # recomputes those bytes from each exported event's columns and
        # payload and refuses a mismatch
        # (verifier/verify_libration_export.py:437-456), so in the
        # verified export they carry nothing that the event's columns and
        # payload do not. The erasable home of the sentence,
        # spine.ai_prose, is the one table the store scan expects to find
        # it in: holding it there is the design of the product.
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            staged = [p for (p,) in cur.fetchall()]
        self.assertTrue(staged, "the scan read no staged event of the card")
        self.assertNotIn(DECLINED, json.dumps(staged),
                         "at the end of the story, the words of the "
                         "declination are in a staged event of the card")

        # The sentence sits in exactly one table of the whole store, its
        # shreddable home. That home is also the scan's positive control:
        # a scan that reads no table cannot pass.
        holding = self._holding(DECLINED)
        self.assertEqual(
            holding, ["spine.ai_prose"],
            f"the declination's words are in these tables: {holding}")

        # The export the stranger receives, read once more by the same
        # route: its events of this card are the ones verified above, and
        # the sentence is nowhere in its text.
        served = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(served.status_code, 200,
                         "the second read of the export was refused")
        body = served.json()
        self.assertEqual(sorted((e for e in body["events"]
                                 if e["card_id"] == card),
                                key=lambda e: e["seq"]), mine,
                         "the second read of the export is not the one "
                         "the stranger verified")
        carrying = sorted(k for k, v in body.items()
                          if DECLINED in json.dumps(v))
        self.assertFalse(
            DECLINED in served.text,
            f"the declination's words are in export keys {carrying}")

        # The honest ratification, pinned whole: what the seat sent is
        # what was staged and what the verified chain holds, as the
        # product writes it (packages/spine/triage/ratify.py:185-202);
        # a first ratification carries no supersedes_seq (that key is
        # written only on a later act, ratify.py:298-334).
        sent = {"issue_class": claims["issue_class"],
                "entities": [claims["entity_ref"]],
                "urgency": claims["urgency"],
                "safety_adjacent": claims["safety_adjacent"],
                "ratification_reason": claims["reason"]}
        self.assertEqual(
            (self._staged(card, "claim.ratified"),
             [(e["actor_type"], e["actor_ref"], e["payload"]) for e in mine
              if e["literal"] == "claim.ratified"]),
            ([{**sent, "_actor": {"type": "human", "ref": SEAT}}],
             [("human", SEAT, sent)]),
            "the honest ratification was sealed with other claims than "
            "the seat sent")

        # The prose-claim payloads, pinned whole: every key and value of
        # the staged twin, and of the verified event, whose actor is in
        # its columns. The abstentions are what record_step writes
        # (packages/spine/understand/runs.py:691-713): ai_run_id is the
        # text of the step's run_id, read from spine.ai_runs and compared
        # as text; the model pair is the stub's own; model_served is None,
        # because the stub returns a bare output and only a provider's
        # call result carries a served id
        # (packages/spine/understand/pipeline.py:334-342).
        with self.conn.cursor() as cur:
            cur.execute("SELECT step, run_id::text FROM spine.ai_runs "
                        "WHERE tenant_id = %s AND card_id = %s AND "
                        "step IN ('u3', 'u5')", (T1, card))
            run_of = dict(cur.fetchall())
        cause_of = {"u3": "low_confidence", "u5": "not_dispatched"}
        twin = {s: {"step": s, "ai_run_id": run_of.get(s),
                    "model": {"id": "stub-model", "version": "v0"},
                    "model_requested": "stub-model", "model_served": None,
                    "cause": cause_of[s]} for s in ("u3", "u5")}
        by_step = lambda p: str(p.get("step"))  # noqa: E731
        self.assertEqual(
            (sorted(self._staged(card, "understand.abstained"),
                    key=by_step),
             sorted([(e["actor_type"], e["actor_ref"], e["payload"])
                     for e in mine if e["literal"] ==
                     "understand.abstained"], key=lambda a: by_step(a[2]))),
            ([{**twin[s], "_actor": {"type": "ai_run", "ref": run_of.get(s)}}
              for s in ("u3", "u5")],
             [("ai_run", run_of.get(s), twin[s]) for s in ("u3", "u5")]),
            "the abstentions were sealed with other keys or values than "
            "the product writes for this stub")
        # The conclusion, as _seal_pipeline writes it
        # (packages/spine/understand/pipeline.py:1990-2005): U3 alone
        # degraded, U1 did not gate (the stub's U1 is campus relevant,
        # pipeline.py:1157-1160), a person must decide, and the one
        # cause. The keys it writes only when true (2017, 2032, 2039)
        # are absent: no question was drafted under danger, no served id
        # disagreed, and the pass was built.
        verdict_of = {"steps_degraded": ["u3"], "gated_at_u1": False,
                      "needs_operator": True, "cause": ["low_confidence"]}
        job = {"type": "system_job", "ref": "understand.pipeline"}
        self.assertEqual(
            (self._staged(card, "understand.pipeline_degraded"),
             [(e["actor_type"], e["actor_ref"], e["payload"]) for e in mine
              if e["literal"] == "understand.pipeline_degraded"]),
            ([{**verdict_of, "_actor": job}],
             [(job["type"], job["ref"], verdict_of)]),
            "the conclusion was sealed with other keys or values than "
            "the product writes for this pass")

        # U3's sealed output, pinned whole: the output record_step writes
        # to spine.ai_runs for this abstention
        # (packages/spine/understand/runs.py:609-681). The re-made
        # declination is dumped with failure_kind None (runs.py:460-462;
        # packages/spine/understand/contracts.py:124-148), its prose is
        # withheld and named (runs.py:611-614), and that prose, a dict
        # holding the stub's detail whole (it is under the 200 characters
        # runs.py:461 keeps), is committed under the card's envelope
        # (runs.py:642-666): dek_ref is the envelope's id, and hex the
        # salted digest of the prose dumped with sorted keys
        # (packages/spine/store/envelope.py:18-46; this version keeps the
        # salt in wrapped_dek). The test reads the card's one live
        # ai_prose envelope in spine.dek_registry and recomputes that
        # digest from its salt in the query, as content_commitment does;
        # the id is compared as text. The comparison's message names
        # keys, never a value.
        with self.conn.cursor() as cur:
            cur.execute("SELECT dek_id::text, encode(sha256(wrapped_dek "
                        "|| convert_to(%s, 'UTF8')), 'hex') FROM "
                        "spine.dek_registry WHERE tenant_id = %s AND "
                        "card_id = %s AND data_class = 'ai_prose' AND "
                        "shredded_at IS NULL",
                        (json.dumps({"detail": DECLINED}, sort_keys=True),
                         T1, card))
            envelopes = cur.fetchall()
        self.assertEqual(len(envelopes), 1,
                         "the card has not exactly one live envelope for "
                         "its prose")
        [(dek_ref, digest)] = envelopes
        expected = {"abstained": True, "cause": "low_confidence",
                    "failure_kind": None, "_prose_withheld": ["detail"],
                    "_prose_commitment": {"alg": "sha256-salted-v1",
                                          "hex": digest,
                                          "dek_ref": dek_ref}}
        differing = sorted(k for k in sealed.keys() | expected.keys()
                           if sealed.get(k) != expected.get(k))
        self.assertTrue(sealed == expected,
                        f"the sealed output of U3 differs in keys {differing}")


if __name__ == "__main__":
    unittest.main()
