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
     half-open edge (the ledger read open; the export gated, C2-3).

Plus the export route's bundle round-tripping through `verify_export`
against a CA pinned OUT OF BAND — the whole point of the file being served.
"""
import base64
import http.client
import json
import os
import pathlib
import shutil
import socket
import sys
import tempfile
import threading
import time
import unittest
from datetime import datetime, timedelta, timezone
from functools import partial
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine.api import console_api  # noqa: E402
from packages.spine.console.ledger import read_ledger  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.proof import export as proof_export  # noqa: E402
from packages.spine.proof.export import export_card  # noqa: E402
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card, local_tsa_signer)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402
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
#: test's docstring: ~~the reason is `proof/export.py`'s inherited residual,
#: measured through the route rather than assumed away.~~ — NARROWED
#: 2026-10-31 (proof-tenant-checkpoint): that residual is retired there; the
#: reason that stands is that every card in the chain needs its own verified
#: checkpoint, measured through the route rather than assumed away.
EXPORT_TENANT = "00000000-0000-4000-8000-0000000000d3"
#: **C2-3's LEAK WITNESS gets a THIRD campus, and the isolation is the
#: point.** It stages TEN named people into one card's sealed payloads, and
#: `verify_export`'s coverage rule means a campus's card count is load-bearing
#: for the round-trip witness above — so borrowing `EXPORT_TENANT` would make
#: two tests depend on which ran first. A separate campus costs one tenant row
#: and buys order-independence.
LEAK_TENANT = "00000000-0000-4000-8000-0000000000d4"
#: **THE OPEN-READS CAMPUS (the re-door's WAVE-2 F-01, 2026-08-21).** Its own
#: tenant for the same reason the leak campus has one: it mints a card through
#: the REAL intake path, and a card count is load-bearing for `verify_export`'s
#: coverage rule two witnesses up.
OPEN_TENANT = "00000000-0000-4000-8000-0000000000d5"
#: A campus whose record names more people than one export may carry.
WIDE_TENANT = "00000000-0000-4000-8000-0000000000d6"
#: The same record, and no checkpoint yet.
UNSEALED_TENANT = "00000000-0000-4000-8000-0000000000d7"
WIDE_REFUSAL = (
    "bulk person-data export (160 subjects exceeds threshold 150) requires "
    "two-person dual-control authorization (pass dual_control_request_id)")
ABSENT_CARD = "00000000-0000-4000-8000-00000000ab5e"
#: The reporter's own contact, in the fictional register (`555-01xx`), which is
#: what `intake.py` writes into the sealed chain as the `report.received`
#: actor — refused (naming nobody) to a cookieless caller since the ledger was
#: gated 2026-08-27, and since #675 (2026-11-22) withheld from a witnessed
#: seat too (`actor_ref: null`, `actor_kind: member`); the export still
#: carries it.
REPORTER = "+12015550142"
#: The seeded sandbox password (migration 0092, documented there in the open).
PW = "meridian-sandbox"
#: TEN NAMED PEOPLE, all fictional, sealed into one card's payloads. Ten and
#: not one because the finding this gate answers was a ROSTER: the export
#: served the campus's whole chain, so a single ref would understate what a
#: cookieless caller used to receive in one response.
PEOPLE = tuple(f"leak-witness-{n}" for n in (
    "abernathy", "boateng", "castellanos", "duong", "eskildsen",
    "fitzwilliam", "gyllenhammar", "haverford", "ionescu", "jankowski"))
RELEASE = "console-ledger-graph/v1"
#: IN THE PAST, and the schema is why: `a_mirrored_belief_is_not_rewritten`
#: refuses an `as_of` later than `now()` ("this would make stale data look
#: infinitely fresh and switch §5.5's doubt-expansion OFF"). A fixture dated
#: today runs into it the moment the clock has not reached the hour.
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
#: A named human — §5.7's every entry is "act of *name*", and the surface
#: picks Switzer over mono off `actor_type`, so the witness needs both kinds.
APPROVER = "dean-okonkwo"


def _seat(cur, tenant_id):
    """One witnessed seat on a campus of this file's own making.

    `crypt(..., gen_salt('bf'))` is migration 0092's own idiom, not a second
    one: the column's CHECK requires a bcrypt hash, so a test that stored a
    plaintext password would be refused at the schema — which is the point of
    the CHECK. The caller's cursor must already carry this tenant's
    `app.tenant_id` (spine.operators is FORCE-RLS)."""
    cur.execute(
        "INSERT INTO spine.operators (tenant_id, handle, display_name, "
        "password_hash) VALUES (%s,%s,'Dean Okonkwo',crypt(%s,gen_salt('bf')))"
        " ON CONFLICT DO NOTHING", (tenant_id, APPROVER, PW))
    seed_approver_cur(cur, tenant_id, APPROVER)


class _WeighedCursor(psycopg.Cursor):
    """Adds up the bytes of every result the database sends the program."""
    received = 0

    def execute(self, *args, **kwargs):
        super().execute(*args, **kwargs)
        rows = self.pgresult
        _WeighedCursor.received += sum(
            len(rows.get_value(i, j) or b"")
            for i in range(rows.ntuples) for j in range(rows.nfields))
        return self


class ConsoleLedgerTest(unittest.TestCase):
    #: The card of each wide campus made so far.
    wide_cards: dict[str, str] = {}

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = TENANT
        # C2-3: the export is gated, so this file signs in. A FIXED signing
        # secret (the `test_console_approve.py` protocol) — unset, `session.py`
        # signs with an ephemeral per-process key it announces, and the cookie
        # this file mints would depend on which module booted the process.
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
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
            # C2-3's seat on THIS campus. 0092 seeds its fictional directory
            # into Meridian Ridge alone, and every campus in this file is its
            # own — so the seat is minted the same way 0092 mints one (bcrypt
            # via pgcrypto, never a plaintext column), on the connection whose
            # `app.tenant_id` the FORCE-RLS policy will check.
            _seat(cur, TENANT)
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
        """`spine.events` is FORCE-RLS. ~~"on a connection whose
        `app.tenant_id` GUC is unset, RLS returns ZERO rows"~~ — RETIRED
        2026-08-25 (the census arc; its subject `console/ledger.py` was
        retire-formed 2026-08-21 and this witness had kept the retired
        sentence): on THIS suite's measured-rolsuper connection RLS does
        not bind; the guard fires anyway (`current_tenant()` NULL for any
        role). Where RLS binds, a trusted zero would report a card's
        WHOLE sealed chain as "nothing sealed yet" — zero rows mistaken
        for good news, the one shape the tenancy census exists to
        prevent; where it does not bind, the read serves whatever tenant
        was handed. `read_ledger` calls `assert_session_tenant`, so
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

    def _sign_in(self, handle=APPROVER):
        """A witnessed seat, through the real login seam. Signing in against
        the CURRENT `SPINE_TENANT_ID`, because `_resolve_operator` refuses a
        token whose `tid` is not it — a test that signed in before switching
        campuses would meet the gate's flat 401 and read it as the gate."""
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def test_both_card_ROUTES_refuse_FLAT_with_no_enumeration_oracle(self):
        """A fabricated id and a real-but-unsealed card get the SAME words.

        Both card routes are GATED now — the ledger since 2026-08-27 (the
        reckoning's reporter-shield ruling), the export since C2-3 — and the
        flatness is owed on both. A refusal that said "no such card" for one
        and "no events
        yet" for the other would let a caller walk the id space and learn
        which cards a campus holds — an enumeration oracle assembled out of
        two honest error messages. The gate narrows WHO may walk it; it does
        not make the oracle acceptable to whoever gets through, which is why
        this witness signs in and asks anyway.
        """
        self._sign_in()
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
        ~~`proof/export.py` names exactly this as its inherited residual ("a
        tenant carrying other cards' … events … needs per-tenant anchoring /
        a Merkle consistency proof that does not exist yet").~~ — NARROWED
        2026-10-31 (proof-tenant-checkpoint): per-tenant anchoring exists
        now (a tenant checkpoint covers card-free events only, never another
        card's), so every card in the chain still needs its own verified
        checkpoint. Serving it over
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

        with solo.cursor() as cur:
            _seat(cur, EXPORT_TENANT)          # this campus's own seat (C2-3)

        os.environ["SPINE_TENANT_ID"] = EXPORT_TENANT
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", TENANT)
        self.addCleanup(self.client.cookies.clear)
        # AFTER the campus switch, never before: the token carries a `tid` and
        # `_resolve_operator` refuses one that is not the console's current
        # tenant, so a cookie minted on the other campus would answer 401 and
        # this witness would read the GATE where it means to read the ROUTE.
        self._sign_in()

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

    # ── 6 · C2-3 · THE EXPORT IS BEHIND THE SEAT ───────────────────────────
    def _leak_campus(self):
        """A campus whose sealed payloads NAME TEN PEOPLE, anchored so the
        route can answer 200 — the thing the gate exists to keep off an
        unwitnessed caller's screen.

        The payload shape is `send.py::_seal`'s own, not one invented here:
        `delivery.endpoint_suppressed` carries `member_ref` verbatim into the
        chain, which is exactly the finding that queued this question."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'console-leak','Console Leak College',"
                "true) ON CONFLICT DO NOTHING", (LEAK_TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (LEAK_TENANT,))
            _seat(cur, LEAK_TENANT)
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (LEAK_TENANT,))
            card = str(cur.fetchone()[0])
            for ref in PEOPLE:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES "
                    "(%s,%s,'delivery.endpoint_suppressed',%s)",
                    (LEAK_TENANT, card, json.dumps(
                        {"notice_id": "n-leak", "member_ref": ref,
                         "channel": "sms", "why": "opted_out",
                         "_actor": {"type": "system_job",
                                    "ref": "notify.send"}})))
        fold_staging(conn, tenant_id=LEAK_TENANT)
        checkpoint_card(conn, tenant_id=LEAK_TENANT, card_id=card,
                        sign=local_tsa_signer(self.tsa_dir))
        os.environ["SPINE_TENANT_ID"] = LEAK_TENANT
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", TENANT)
        self.addCleanup(self.client.cookies.clear)
        return card

    def test_the_export_REFUSES_without_a_session_and_NAMES_NOBODY(self):
        """**C2-3 — THE GRAVEST PAYLOAD ON THIS ROUTER STOPS BEING ONE CURL
        AWAY** (THE SECOND COUNCIL, 2026-08-13: *"the export is gated now —
        one Depends(require_operator) on the R3 precedent"*).

        The export was never aggregate-only. It serves the sealed chain's
        payloads VERBATIM, and `send.py::_seal` writes a `member_ref` into
        every `delivery.endpoint_suppressed` — so before this gate, one card
        id handed a caller with no session the campus's whole sealed record
        with its named people inside it. This witness stages TEN of them and
        proves the refusal carries NONE.

        **THE REFUSAL IS THE GUARD'S OWN, FLAT, AND NAMES NOBODY** — the same
        one-signal contract `/escalations` stands on (absent / expired /
        forged indistinguishable), raised before the body runs, so it never
        touches the database and never names whom it is refusing to serve.

        RED-first: drop `Depends(require_operator)` from the route and a
        cookieless caller gets 200 with all ten names in the body."""
        card = self._leak_campus()
        self.client.cookies.clear()
        r = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(r.status_code, 401, r.text[:400])
        self.assertIn("no witnessed session", r.json()["detail"],
                      "the refusal is not the acting-plane guard's own flat "
                      "sentence — a second refusal string here is a second "
                      "contract to keep in sync")
        leaked = sorted(p for p in PEOPLE if p in r.text)
        self.assertEqual([], leaked,
                         f"the 401 NAMED {leaked} — the person-data this gate "
                         "exists for leaked through the refusal itself")
        self.assertNotIn("member_ref", r.text,
                         "the refusal carries the person-data field at all — "
                         "an unwitnessed caller learns the shape of what is "
                         "behind the seat")

    # ── 7 · THE POSTURE AS IT ACTUALLY IS — pinned, not claimed ────────────
    def test_the_LEDGER_REFUSES_without_a_session_and_NAMES_NOBODY(self):
        """**THE MOMENT, NAMED (founder ruling, 2026-08-27, the reckoning's
        reporter-shield finding).** This was the pin that measured the leak:
        `GET /api/console/cards/<card_id>/ledger` was UNGATED, and its entries
        carry `actor.ref` — for `report.received` that actor IS THE REPORTER,
        their own contact (written by `intake.py` as `_actor {type: human,
        ref: reporter_ref}`, popped into `spine.events.actor_ref` by `fold.py`,
        served by `ledger.py`). Two hops from the open queue, no cookie, a
        person's phone number — a breach of floor 2 (3_Engineering.md, section 7; reporter identity is
        never exposed to accused parties, vendors, or recipients).

        The founder ruled the ledger GATED, extending the C2-3 / R3 gate from
        the export route (its 401 twin is
        `test_the_export_REFUSES_without_a_session_and_NAMES_NOBODY`). This is
        the re-grade the pin promised: the cookieless ledger now REFUSES with
        the acting-plane guard's own flat sentence, naming nobody.

        ~~THE QUEUE STAYS OPEN and is the control: `console.queue` is the
        shield's own projection (0015/0017) and serves no `actor.ref`, so hop
        1 still holds and carries no identity. Only the ledger — the leak —
        moved behind the seat.~~ RE-GRADED, as this pin said it would be
        (ruling 213, 2026-10-01, landed with #534 on 2026-11-24): the queue
        was gated too, so hop 1 is closed — a caller with no session is
        refused the queue with the same flat 401, naming neither the card nor
        the reporter. The control moves to a SEAT: the queue a seat reads
        still hands out the card id and still serves no `actor.ref`, so the
        leak this pin measured is the ledger's and not a queue regression.
        """
        from packages.spine.intake.intake import intake_report
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'console-open','Console Open College',"
                "true) ON CONFLICT DO NOTHING", (OPEN_TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (OPEN_TENANT,))
        # THE REAL INTAKE PATH, not a staged imitation: the actor envelope
        # this witness is about is `intake_report`'s own, and a hand-written
        # `_actor` here would make the test true of a fixture rather than of
        # the product.
        out = intake_report(
            conn, tenant_id=OPEN_TENANT, source_channel="member_web",
            reporter_ref=REPORTER, verification_tier="unverified",
            content_text="Smoke in the east stairwell of Halvorsen Hall.",
            provenance={"source": "member_web", "chain": "web"},
            intake_priority="normal")
        card = out["card_id"]
        fold_staging(conn, tenant_id=OPEN_TENANT)
        os.environ["SPINE_TENANT_ID"] = OPEN_TENANT
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", TENANT)
        self.addCleanup(self.client.cookies.clear)

        self.client.cookies.clear()
        # ~~200, and the card id in it: "hop 1 of the measured path … If the
        # queue was gated, THIS is the line to re-grade — and `session.py`'s
        # docstring with it"~~ — it was gated (ruling 213, #534), and both
        # are re-graded: hop 1 now REFUSES a caller with no session.
        queue = self.client.get("/api/console/queue")
        self.assertEqual(queue.status_code, 401, queue.text[:400])
        self.assertIn("no witnessed session", queue.json()["detail"])
        self.assertNotIn(card, queue.text,
                         "the queue's refusal hands out the card id")
        self.assertNotIn(REPORTER, queue.text)
        # …and the queue a SEAT reads keeps the reporter OFF the seat, which
        # is the control: the leak below is the LEDGER's, not a queue
        # regression. A seat of this campus, seated the way 0092 seats one.
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s,%s,'Dean Okonkwo',"
                "crypt(%s,gen_salt('bf'))) ON CONFLICT DO NOTHING",
                (OPEN_TENANT, APPROVER, PW))
        self._sign_in()
        seated = self.client.get("/api/console/queue")
        self.assertEqual(seated.status_code, 200, seated.text[:400])
        self.assertIn(card, seated.text,
                      "a seat's queue does not hand out this card id")
        self.assertNotIn(
            REPORTER, seated.text,
            "the queue is serving the reporter's contact — `console.queue` is "
            "the shield's own projection and 0015/0017 exist so it cannot")
        self.client.cookies.clear()

        ledger = self.client.get(f"/api/console/cards/{card}/ledger")
        self.assertEqual(ledger.status_code, 401, ledger.text[:400])
        self.assertIn("no witnessed session", ledger.json()["detail"],
                      "the refusal is not the acting-plane guard's own flat "
                      "sentence — a second refusal string here is a second "
                      "contract to keep in sync (cf. the export's 401 twin)")
        self.assertNotIn(
            REPORTER, ledger.text,
            "the 401 NAMED the reporter — the person-data this gate exists "
            "for leaked through the refusal itself")

    def test_a_SIGNED_IN_seat_STILL_GETS_the_whole_sealed_proof(self):
        """THE POSITIVE CONTROL, and it is load-bearing: a route that refused
        EVERYONE would pass the witness above green while §5.7's whole promise
        — *"a file a skeptic verifies offline"* — quietly stopped being
        reachable. The gate changed WHO may ask, never WHAT is answered.

        So this asks for the same card with a witnessed cookie and requires
        the bundle back WITH the ten names in it. That is not a leak: a seat
        the system witnessed is exactly who §5.7 hands the record to."""
        card = self._leak_campus()
        self._sign_in()
        r = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(r.status_code, 200, r.text[:400])
        self.assertEqual(sorted(PEOPLE), sorted(p for p in PEOPLE
                                                if p in r.text),
                         "a witnessed seat cannot read the sealed payloads it "
                         "is entitled to — the gate closed the export instead "
                         "of guarding it")

    def _wide_campus(self, tenant_id=WIDE_TENANT) -> str:
        """One card of a campus whose record names 160 people, its seat
        signed in."""
        cards = ConsoleLedgerTest.wide_cards
        if tenant_id not in cards:
            cards[tenant_id] = self._make_wide_campus(tenant_id)
        os.environ["SPINE_TENANT_ID"] = tenant_id
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", TENANT)
        self.addCleanup(self.client.cookies.clear)
        self._sign_in()
        return cards[tenant_id]

    def _make_wide_campus(self, tenant_id) -> str:
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,%s,'Console Wide College',true)",
                (tenant_id, f"console-wide-{tenant_id[-2:]}"))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant_id,))
            _seat(cur, tenant_id)
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (tenant_id,))
            card = str(cur.fetchone()[0])
            cur.executemany(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES "
                "(%s,%s,'delivery.endpoint_suppressed',%s)",
                [(tenant_id, card, json.dumps(
                    {"notice_id": "n-wide", "member_ref": f"wide-{n}",
                     "channel": "sms", "why": "opted out " * 200,
                     "_actor": {"type": "system_job", "ref": "notify.send"}}))
                 for n in range(160)])
        fold_staging(conn, tenant_id=tenant_id)
        if tenant_id == WIDE_TENANT:
            checkpoint_card(conn, tenant_id=tenant_id, card_id=card,
                            sign=local_tsa_signer(self.tsa_dir))
        return card

    def _export(self, card: str):
        return self.client.get(f"/api/console/cards/{card}/export")

    def test_a_REFUSED_export_never_fetches_the_record(self):
        """Every refusal is decided in the database: the program is sent what
        the count needs, not the record, and the refusal over
        `blast_radius_cap` still names the exact number, also when that is
        the snapshots'."""
        unsealed = self._wide_campus(UNSEALED_TENANT)
        card = self._wide_campus()
        record = 160 * len("opted out " * 200)
        plain = {"read_snapshot_subject_sum":
                 proof_export.read_snapshot_subject_sum}
        for name, tenant_id, asked, change, status, words in (
                ("too many", WIDE_TENANT, card, plain, 403, WIDE_REFUSAL),
                ("too many in the snapshots", WIDE_TENANT, card,
                 {"read_bulk_export_threshold": lambda cur: 160,
                  "read_snapshot_subject_sum": lambda cur, **_: 170}, 403,
                 WIDE_REFUSAL.replace("160", "170").replace("150", "160")),
                ("no such card", WIDE_TENANT, ABSENT_CARD, plain, 404, None),
                ("no checkpoint", UNSEALED_TENANT, unsealed, plain, 404, None)):
            os.environ["SPINE_TENANT_ID"] = tenant_id
            self._sign_in()
            _WeighedCursor.received = 0
            with self.subTest(name), patch.object(psycopg, "connect", partial(
                    psycopg.connect, cursor_factory=_WeighedCursor)), \
                    patch.multiple(proof_export, **change):
                r = self._export(asked)
                self.assertEqual(r.status_code, status, r.text[:400])
                if words:
                    self.assertEqual(r.json()["detail"], words)
                self.assertGreater(_WeighedCursor.received, 0)
                self.assertLess(
                    _WeighedCursor.received, record / 10,
                    "a refusal fetched the record it refuses")

    def test_the_place_is_asked_AFTER_the_right_and_before_a_connection(self):
        """Who may not have the file is told so, also while the place is
        taken; who finds it taken costs the database nothing."""
        card = self._wide_campus()
        with console_api._the_one_export(), patch.object(
                console_api, "_open_conn",
                side_effect=AssertionError("a connection")):
            self.assertEqual(self._export(card).status_code, 429)
        with console_api._the_one_export():
            self.client.cookies.clear()
            self.assertEqual(self._export(card).status_code, 401)

    def test_a_record_the_early_count_MISSES_is_still_refused(self):
        """What leaves is counted once more, from the record itself."""
        card = self._wide_campus()
        with patch.object(proof_export, "read_events_naming_people",
                          return_value=[]) as early:
            r = self._export(card)
        early.assert_called_once()
        self.assertEqual((r.status_code, r.json().get("detail")),
                         (403, WIDE_REFUSAL))

    def test_ONE_export_counts_and_everybody_else_is_answered(self):
        """Forty ask while the first is still counting. The others neither
        count nor wait, and their answer is the same for a card that is not
        there."""
        card = self._wide_campus()
        count = proof_export.read_events_naming_people
        counting, answers = [], []
        settled, go_on = threading.Event(), threading.Event()

        def held(cur, **asked):
            counting.append(cur)
            if len(counting) == 40:
                settled.set()
            go_on.wait(60)
            return count(cur, **asked)

        def ask():
            answers.append(self._export(card))
            if len(answers) >= 39:
                settled.set()

        crowd = [threading.Thread(target=ask) for _ in range(40)]
        with patch.object(proof_export, "read_events_naming_people", held):
            try:
                for one in crowd:
                    one.start()
                self.assertTrue(settled.wait(60), "the others wait")
                absent = self._export(ABSENT_CARD)
            finally:
                go_on.set()
                for one in crowd:
                    one.join()
        self.assertEqual(len(counting), 1, "exports counted at the same time")
        self.assertEqual(sorted(r.status_code for r in answers),
                         [403] + [429] * 39)
        self.assertEqual(
            {(r.status_code, r.text, r.headers.get("retry-after"))
             for r in [*answers, absent] if r.status_code != 403},
            {(429, '{"detail":"This page cannot be shown right now. Please '
                   'try again later."}', "5")})

    def test_the_place_is_FREE_after_every_way_out(self):
        """An export that ends in any way lets the next one in."""
        card = self._wide_campus()
        count = proof_export.read_events_naming_people

        def broken(cur, **_):
            raise RuntimeError("a fictional fault")

        def lost(cur, **_):
            cur.execute("SELECT pg_terminate_backend(pg_backend_pid())")

        def cancelled(cur, **_):
            cur.execute("SET LOCAL statement_timeout = '20ms'")
            cur.execute("SELECT pg_sleep(30)")

        def next_one():
            return self._export(ABSENT_CARD).status_code

        for way, change, ends in (
                ("refused", {"read_events_naming_people": count}, 403),
                ("served", {"read_bulk_export_threshold": lambda cur: 999},
                 200),
                ("a fault", {"read_events_naming_people": broken},
                 RuntimeError),
                ("the connection lost", {"read_events_naming_people": lost},
                 psycopg.OperationalError),
                ("the statement cancelled",
                 {"read_events_naming_people": cancelled},
                 psycopg.errors.QueryCanceled)):
            with self.subTest(way), patch.multiple(proof_export, **change):
                if isinstance(ends, int):
                    self.assertEqual(self._export(card).status_code, ends)
                else:
                    with self.assertRaises(ends):
                        self._export(card)
                self.assertEqual(next_one(), 404)

        with self.subTest("the caller hangs up"):
            started, go_on = threading.Event(), threading.Event()

            def held(cur, **asked):
                started.set()
                go_on.wait(60)
                return count(cur, **asked)

            listener = socket.create_server(("127.0.0.1", 0))
            server = uvicorn.Server(uvicorn.Config(
                self.client.app, lifespan="off", log_level="error"))
            serving = threading.Thread(
                target=server.run, kwargs={"sockets": [listener]})
            serving.start()
            with patch.object(proof_export, "read_events_naming_people",
                              held):
                try:
                    caller = http.client.HTTPConnection(
                        *listener.getsockname(), timeout=60)
                    caller.request(
                        "GET", f"/api/console/cards/{card}/export",
                        headers={"Cookie": "; ".join(
                            f"{k}={v}" for k, v in
                            self.client.cookies.items())})
                    self.assertTrue(started.wait(60))
                    caller.close()
                    self.assertEqual(next_one(), 429)
                finally:
                    go_on.set()
                    server.should_exit = True
                    serving.join(60)
            until = time.monotonic() + 30
            while (said := next_one()) == 429 and time.monotonic() < until:
                time.sleep(0.05)
            self.assertEqual(said, 404)


if __name__ == "__main__":
    unittest.main()
