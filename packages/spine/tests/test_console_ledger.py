"""PILOT ARC A · phase 2 — THE SEALED-RECORD READ, WITNESSED.

`console/ledger.py` is the read behind DESIGN.md §5.7's header (`chain
verified 19:42 · 41 entries · 0 breaks`) and the entries under it; the export
route is §10's long-owed row ("the function exists"). This file holds four
properties the surface cannot hold for itself:

  1. an honest walk reads its entries in order and NAMES the human;
  2. **a broken chain reads as a BREAK** — the one condition §2.3 licenses
     alarm-red for, constructed here rather than imagined;
  3. **the measured refusal**: `spine_console_reader` is denied on
     `spine.events`, which is WHY `ledger.py` runs as the connected role
     with an explicit tenant predicate. When this assertion goes RED, a
     migration granted the role and the read should move onto it;
  4. the two card-scoped routes refuse a fabricated id with the SAME words
     they refuse a real-but-unsealed one — no enumeration oracle on an
     unauthenticated edge.

Plus the export route's bundle round-tripping through `verify_export`
against a CA pinned OUT OF BAND — the whole point of the file being served.
"""
import base64
import os
import pathlib
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console.ledger import read_ledger  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.proof.export import export_card  # noqa: E402
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card, local_tsa_signer)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# THE OPENSSL CA CEREMONY, IMPORTED RATHER THAN RE-TYPED. `ConsoleShell.
# test.tsx` records the house preference — "seven lines duplicated is a
# smaller debt than a test file importing another test file" — and this is
# the other side of that same line: `_generate_local_tsa` is twenty-five
# lines of `openssl req`/`x509`/`ts` configuration whose only job is to be
# identical to the one the proof suite trusts. A second copy that drifted
# would produce a test-local CA proving a test-local claim.
from packages.spine.tests.test_proof_export import (  # noqa: E402
    _generate_local_tsa)

TENANT = "00000000-0000-4000-8000-0000000000d2"
#: The export witness's OWN campus — one card, one checkpoint. See that
#: test's docstring: the reason is `proof/export.py`'s inherited residual,
#: measured through the route rather than assumed away.
EXPORT_TENANT = "00000000-0000-4000-8000-0000000000d3"
RELEASE = "console-ledger-graph/v1"
#: IN THE PAST, and the schema is why: `a_mirrored_belief_is_not_rewritten`
#: refuses an `as_of` later than `now()` ("this would make stale data look
#: infinitely fresh and switch §5.5's doubt-expansion OFF"). A fixture dated
#: today runs into it the moment the clock has not reached the hour.
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
#: A named human — §5.7's every entry is "act of *name*", and the surface
#: picks Switzer over mono off `actor_type`, so the witness needs both kinds.
APPROVER = "dean-okonkwo"


class ConsoleLedgerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = TENANT
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'console-ledger','Console Ledger "
                "College',true) ON CONFLICT DO NOTHING", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (arc A phase "
                "2)','2026-08-12','the console-ledger campus') "
                "ON CONFLICT DO NOTHING", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (TENANT, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"cl"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,'space-cl-1',"
                "'space','Halvorsen Hall','asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (TENANT, RELEASE, cls.ontology))
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-ledger-tsa-")
        _generate_local_tsa(cls.tsa_dir)
        with open(os.path.join(cls.tsa_dir, "ca.crt"), "rb") as f:
            cls.trusted_ca = f.read()
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)
        db_util.stop_db()

    def _sealed_card(self) -> str:
        """A card walked far enough to have a human's act sealed under it."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (TENANT,))
            card = str(cur.fetchone()[0])
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-cl-1','residence',"
                    "%s,'sis.housing',%s,%s)",
                    (TENANT, f"cl-{card[:8]}-{i}", NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=TENANT, card_id=card,
            entities=["space-cl-1"], owner_ref="ops-lead", now=NOW)
        record_approval(self.conn, tenant_id=TENANT,
                        notice_id=drafted["notice_id"], approver_ref=APPROVER,
                        reason="the outage affects Halvorsen Hall")
        fold_staging(self.conn, tenant_id=TENANT)
        return card

    # ── 1 · the honest read ────────────────────────────────────────────────
    def test_the_ledger_reads_its_entries_in_order_and_NAMES_the_human(self):
        card = self._sealed_card()
        led = read_ledger(self.conn, tenant_id=TENANT, card_id=card)

        self.assertEqual([e.seq for e in led.entries],
                         sorted(e.seq for e in led.entries),
                         "§5.7: time is the spine — entries must arrive in "
                         "seq order, not in whatever order the planner chose")
        self.assertEqual(led.chain.breaks, 0, led.chain.first_break)
        self.assertIsNone(led.chain.first_break)
        # THE CHAIN'S COUNT IS THE TENANT'S, THE LIST IS THE CARD'S. Two
        # scopes, and `ledger.py` says so rather than collapsing them into a
        # number true of neither.
        self.assertGreaterEqual(led.chain.entries, len(led.entries))

        # DON'T 11 — no anonymous gravity. The approval is a HUMAN act and
        # the record names them, which is what lets §5.7's `who` line render
        # "act of R. Okafor" in Switzer rather than a mono machine ref.
        approvals = [e for e in led.entries if e.literal == "notice.approved"]
        self.assertEqual(len(approvals), 1)
        self.assertEqual(approvals[0].actor_type, "human")
        self.assertEqual(approvals[0].actor_ref, APPROVER)
        # …and a machine act is marked as one, so the surface can pick the
        # other voice. A ledger where both render identically is §3.1 lost.
        self.assertTrue(any(e.actor_type != "human" for e in led.entries),
                        "the fixture must seal at least one machine act too, "
                        "or this file cannot witness the two voices")

        # THE PAYLOAD'S KEYS TRAVEL; ITS VALUES DO NOT (ledger.py's shield
        # paragraph). `spine.events.payload` has no shape constraint and no
        # view withholding anything from it — the operator console is the one
        # surface 0015 exists to keep person-data off.
        self.assertEqual(sorted(approvals[0].payload_keys),
                         ["approval_id", "notice_id"])
        blob = led.model_dump_json()
        self.assertNotIn("_actor", blob,
                         "the staged actor envelope must not ride out on the "
                         "wire — `fold.py` strips it before sealing")

        # DON'T 4 — the header may not imply more than it checked. The two
        # layers a DB walk can prove are named, and so are the three it
        # cannot reach without the export and a pinned CA.
        self.assertEqual(led.chain.checked, ["canonical", "chain"])
        self.assertEqual(led.chain.unchecked,
                         ["merkle", "timestamp", "coverage"])

        # THE SAME CARD IN UPPER CASE IS THE SAME CARD, and the refusal this
        # read raises is a flat 404 one layer up — so a spurious one would
        # tell an operator their card does not exist because of how they
        # capitalised it. `tenancy.py` records a door measuring exactly that.
        upper = read_ledger(self.conn, tenant_id=TENANT,
                            card_id=card.upper())
        self.assertEqual([e.event_id for e in upper.entries],
                         [e.event_id for e in led.entries])
        self.assertEqual(upper.card_id, led.card_id,
                         "the ledger echoes back whatever the caller typed "
                         "rather than the id the record actually holds")
        # A MALFORMED id is the same flat refusal, never a 500 an operator
        # cannot read.
        with self.assertRaises(LookupError):
            read_ledger(self.conn, tenant_id=TENANT, card_id="not-a-uuid")

    # ── 2 · the break ──────────────────────────────────────────────────────
    def test_a_BROKEN_chain_reads_as_a_BREAK(self):
        """§2.3: alarm-red is truth-of-breakage ONLY — so the breakage has to
        be true, and a console that cannot see one has no business owning the
        register. The tamper is built here, in a scratch database, because a
        break that is never constructed is a rendering nobody has proven.

        `spine.events` is INSERT-only at an `ENABLE ALWAYS` trigger (0002),
        so this does not edit a sealed row — it appends one whose `prev_hash`
        points nowhere, which is precisely the shape a forged event has.

        **THE TAMPER IS ROLLED BACK, and the first run of this file is why.**
        A forged row committed into a shared tenant leaves `chain_state.
        head_seq` behind the real head, so the very next `fold_staging`
        collides on `UNIQUE (tenant_id, seq)` and QUARANTINES every honest
        event after it — measured here as two sibling tests failing on a card
        with no sealed events at all. A witness that poisons the campus it
        borrowed is not measuring the console, it is measuring itself.
        """
        card = self._sealed_card()
        clean = read_ledger(self.conn, tenant_id=TENANT, card_id=card)
        self.assertEqual(clean.chain.breaks, 0,
                         "the fixture must be clean BEFORE the tamper, or "
                         "this witness proves nothing about the tamper")

        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute("SELECT max(seq) FROM spine.events "
                            "WHERE tenant_id=%s", (TENANT,))
                forged_seq = cur.fetchone()[0] + 1
                cur.execute(
                    "INSERT INTO spine.events (tenant_id, seq, card_id, "
                    "literal, actor_type, actor_ref, payload, "
                    "canonical_bytes, prev_hash, row_hash) VALUES "
                    "(%s,%s,%s,'notice.drafted','system_job','forged',"
                    "%s,%s,%s,%s)",
                    (TENANT, forged_seq, card, "{}", b"not the sealed bytes",
                     b"\x00" * 32, b"\x11" * 32))
            broken = read_ledger(self.conn, tenant_id=TENANT, card_id=card)
            raise psycopg.Rollback
        self.assertGreater(broken.chain.breaks, 0,
                           "a chain with a forged link read as intact — this "
                           "is the one failure the alarm register exists for")
        self.assertIn(f"seq {forged_seq}", broken.chain.first_break,
                      "DON'T 5: a break count with no break named is a bare "
                      "number")
        # AND THE COUNT DOES NOT INFLATE WITH DISTANCE. The walk re-roots on
        # the STORED hash, so one tamper is one region of breakage — not one
        # break per honest row that follows it.
        self.assertLessEqual(
            broken.chain.breaks, 3,
            "one forged row produced more than its own faults: the walk is "
            "re-rooting on the recomputed hash and inflating the count")
        # The forged row is still SHOWN. A ledger that hid it would be
        # deciding what the record says (DON'T 6).
        self.assertIn(forged_seq, [e.seq for e in broken.entries])
        # …and the tamper left with the transaction, so the campus the other
        # witnesses share is the one they were handed.
        self.assertEqual(
            read_ledger(self.conn, tenant_id=TENANT, card_id=card).chain.breaks,
            0, "the forged row survived the rollback")

    # ── 3 · the measured refusal ───────────────────────────────────────────
    def test_the_console_READER_ROLE_is_REFUSED_on_the_chain_tables(self):
        """**THIS IS A MEASUREMENT, AND IT IS WHY `ledger.py` DOES NOT USE
        THE ROLE.** `console/queue.py` reads under `SET LOCAL ROLE
        spine_console_reader` and calls that the shield. Every GRANT to that
        role in the tree gives it three `console.` views and no base table
        (0015:139, 0017:128, 0020:50, 0028:151; card_assignment 0048:164 was
        DROPPED at 0049:78; 0017:70-71 REVOKEs
        the two it once had) — so the chain tables are outside it, and a
        `console.ledger` DEFINER view is a migration `db/migrations` owns and
        this arc may not write.

        Recording it as a live assertion rather than as a comment: **the day
        a migration grants the role these tables, this test goes RED** and
        whoever sees it should move `read_ledger` onto the reduced role and
        delete this. A comment would have gone quietly stale instead.
        """
        # **THE PROBE NEEDS THE TRANSACTION, and the first run of this file
        # is why it says so.** On an autocommit connection `SET LOCAL ROLE`
        # is scoped to a transaction that ends with the statement itself, so
        # the SELECT ran back as `postgres` — a superuser — and reported that
        # the reader could read `spine.events`. A probe that silently loses
        # its reduced role measures nothing and says the shield is gone.
        # `console/queue.py` wraps the same call for the same reason.
        for table in ("events", "chain_state", "checkpoints", "card_merkle"):
            with psycopg.connect(db_util.DSN, autocommit=True) as probe:
                with probe.transaction():
                    with probe.cursor() as cur:
                        cur.execute("SET LOCAL ROLE spine_console_reader")
                        with self.assertRaises(
                                psycopg.errors.InsufficientPrivilege,
                                msg=f"spine_console_reader can now read "
                                    f"spine.{table} — a grant landed, so "
                                    f"console/ledger.py should read under the "
                                    f"role and its docstring is now wrong"):
                            cur.execute(
                                f"SELECT 1 FROM spine.{table} LIMIT 1")

    # ── 4 · the flat refusal ───────────────────────────────────────────────
    def test_an_UNSET_session_tenant_REFUSES_rather_than_reading_EMPTY(self):
        """`spine.events` is FORCE-RLS: on a connection whose `app.tenant_id`
        GUC is unset, RLS returns ZERO rows, and a reader that trusted that
        would report a card's WHOLE sealed chain as "nothing sealed yet" —
        zero rows mistaken for good news, the one shape the tenancy census
        exists to prevent. `read_ledger` calls `assert_session_tenant`, so
        the unset GUC is refused LOUDLY (naming `app.tenant_id`) instead.

        This is the BEHAVIOURAL teeth for that guard: the census flags
        `ledger.py` as a subject today, but by matching prose in its
        docstring — reword the docstring and the census drops it, and only
        THEN removing the assert would pass green (the phase-2 door's F2).
        This witness depends on neither the docstring nor the census: it
        drives the refusal on a real card that HAS a sealed chain, so a
        silent-empty regression cannot hide behind 'the card was empty
        anyway'."""
        card = self._sealed_card()  # a real chain exists for this card
        bare = psycopg.connect(db_util.DSN, autocommit=True)  # GUC unset
        try:
            with self.assertRaises(ValueError) as caught:
                read_ledger(bare, tenant_id=TENANT, card_id=card)
            self.assertIn("app.tenant_id", str(caught.exception),
                          "the refusal does not name the GUC an operator "
                          "must set — a psycopg error that never says "
                          "app.tenant_id tells them nothing")
            # And prove the counterfactual is real: WITH the GUC set, the
            # very same read returns the chain. Absent this, an assert that
            # always raised would pass the line above for the wrong reason.
            with bare.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (TENANT,))
            self.assertGreater(len(read_ledger(
                bare, tenant_id=TENANT, card_id=card).entries), 0,
                "the same read read empty even WITH the tenant set — the "
                "refusal was masking a real read failure, not RLS")
        finally:
            bare.close()

    def test_both_card_ROUTES_refuse_FLAT_with_no_enumeration_oracle(self):
        """A fabricated id and a real-but-unsealed card get the SAME words.

        These routes are unauthenticated (the declared house posture, §6's
        SSO still owed). A refusal that said "no such card" for one and "no
        events yet" for the other would let anyone walk the id space and
        learn which cards a campus holds — an enumeration oracle assembled
        out of two honest error messages.
        """
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (TENANT,))
            unsealed = str(cur.fetchone()[0])
        absent = "00000000-0000-4000-8000-00000000dead"

        for route in ("ledger", "export"):
            answers = []
            for card in (unsealed, absent):
                r = self.client.get(f"/api/console/cards/{card}/{route}")
                self.assertEqual(r.status_code, 404, f"{route} {card}")
                answers.append(r.json()["detail"])
            self.assertEqual(answers[0], answers[1],
                             f"/{route} tells a real unsealed card apart from "
                             f"a fabricated one — that difference IS the "
                             f"oracle")
            self.assertNotIn(str(unsealed), answers[0],
                             "the refusal echoes the id back at the caller")

    # ── 5 · the export, round-tripped through the verifier ─────────────────
    def test_the_export_ROUTE_round_trips_through_verify_export(self):
        """§5.7's export button serves "a file a skeptic verifies offline —
        no database, no trust in us", so the bytes the ROUTE hands over must
        be the bytes the verifier accepts. `test_proof_export.py` already
        proves `export_card` → file → `verify_export`; what is new and
        unproven here is the HTTP edge: FastAPI serialises the bundle, and a
        base64 field mangled in transit would hand a skeptic a doomed proof
        that our own suite still called green.

        **THE WITNESS NEEDS A CAMPUS WITH ONE CARD, AND THAT IS A FINDING
        ABOUT THE ROUTE, NOT A CONVENIENCE HERE.** Run against the shared
        tenant this file's other tests use, the served bundle came back
        `merkle: card <other card>: a card_merkle leaf does not match` —
        because the export carries the tenant's WHOLE genesis-rooted chain
        and `verify_export` then demands every card in it be anchored.
        `proof/export.py` names exactly this as its inherited residual ("a
        tenant carrying other cards' … events … needs per-tenant anchoring /
        a Merkle consistency proof that does not exist yet"). Serving it over
        HTTP does not fix it: **a campus with two cards and one checkpoint
        gets a bundle that fails honestly rather than one that verifies.**
        Raised in the phase report; not curable from this arc's files.
        """
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'console-export','Console Export "
                "College',true) ON CONFLICT DO NOTHING", (EXPORT_TENANT,))
        solo = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(solo.close)
        with solo.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (EXPORT_TENANT,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (EXPORT_TENANT,))
            card = str(cur.fetchone()[0])
            # A HUMAN'S ACT, staged the way `notify/compose.py` stages one —
            # `fold.py` lifts `_actor` out of the payload and seals it into
            # the two actor columns, which is what §5.7's `who` line reads.
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,'notice.approved',%s)",
                (EXPORT_TENANT, card,
                 '{"notice_id":"n-1","_actor":{"type":"human",'
                 f'"ref":"{APPROVER}"}}}}'))
        fold_staging(solo, tenant_id=EXPORT_TENANT)

        os.environ["SPINE_TENANT_ID"] = EXPORT_TENANT
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", TENANT)

        # An UNANCHORED card refuses — §5.7's own law one layer down: a
        # skeptic is never handed a proof that must fail.
        self.assertEqual(
            self.client.get(f"/api/console/cards/{card}/export").status_code,
            404)

        checkpoint_card(solo, tenant_id=EXPORT_TENANT, card_id=card,
                        sign=local_tsa_signer(self.tsa_dir))
        r = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(r.status_code, 200, r.text)
        bundle = r.json()

        # `read_export`'s reconstitution, over the WIRE's copy — the same
        # `validate=True` decode, so a corrupted field raises rather than
        # silently becoming a wrong-but-decodable value.
        for e in bundle["events"]:
            for k in ("canonical_bytes", "prev_hash", "row_hash"):
                e[k] = (None if e[k] is None
                        else base64.b64decode(e[k], validate=True))
        for m in bundle["card_merkle"]:
            m["leaf_hash"] = base64.b64decode(m["leaf_hash"], validate=True)
        for c in bundle["checkpoints"]:
            c["root_hash"] = base64.b64decode(c["root_hash"], validate=True)

        verdict = verify_export(bundle, trusted_ca_pem=self.trusted_ca)
        self.assertTrue(verdict.ok,
                        f"the bundle THIS ROUTE serves does not verify "
                        f"({verdict.failed_layer}: {verdict.detail})")
        # …and it is the same record the function mints, not a second one
        # the edge assembled.
        direct = export_card(solo, tenant_id=EXPORT_TENANT, card_id=card)
        self.assertEqual(len(bundle["events"]), len(direct["events"]))


if __name__ == "__main__":
    unittest.main()
