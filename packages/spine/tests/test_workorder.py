# G-17 piece 1 · THE WORK ORDER IN OUR OWN STORE. RED-FIRST.
#
# The witnesses to protect:
#   * `test_the_STUB_can_never_return_Created` — the wire is stubbed and
#     a stub that fakes a vendor id would seal a crossing that never
#     happened. Presumed ≠ confirmed, at the wire.
#   * `test_ONE_HUNDRED_concurrent_creates_yield_EXACTLY_ONE_row` —
#     AC-10's founder leg at its full floor number, proving §5.3's
#     per-card create LEASE is the schema, not a discipline.
#   * the shield's byte witnesses — DISTINCTIVE fictional values
#     (`@example.edu` / `555-01xx` register), because an empty string
#     proves nothing about a leak.
import concurrent.futures
import contextlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.assign.store import acknowledge, assign_card  # noqa: E402
from packages.spine.proof.export import export_card, write_export  # noqa: E402
from packages.spine.route.apply import override, route_card  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card, local_tsa_signer)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.workorder.contract import (  # noqa: E402
    CONFLICT_MATRIX, Created, CreateRequest, DIVERGENT_STATUS,
    FOREIGN_STATUS, POLLABLE_STATES, POLL_OUTCOMES, PollResult,
    RedactedPacketView, Refused, idempotency_key, is_name_shaped)
from packages.spine.workorder.store import (  # noqa: E402
    OwnStore, abandon_draft, close_work_order, compose_packet,
    draft_work_order, manual_entry_packet, packet_sha256,
    record_manual_entry, record_poll)
from packages.spine.workorder.stub import StubbedVendor  # noqa: E402

T1 = db_util.TENANT
NOW = datetime(2026, 8, 4, 4, 0, tzinfo=timezone.utc)
#: The published verifier a stranger runs, in its own process.
VERIFIER = str(pathlib.Path(__file__).resolve().parents[3] / "verifier"
               / "verify_libration_export.py")
#: Ruling 115's campus — b5 was unclaimed across packages/ and db/ when this
#: was written (the 00000000-0000-4000-8000-0000000000?? family).
MACHINE_DONE_TENANT = "00000000-0000-4000-8000-0000000000b5"


class _RollbackProbe(Exception):
    """Raised to roll a probe back. `spine.releases` is INSERT-only at
    rest, so a witness that inserts must never keep what it inserted —
    and DELETE is not available to it."""


class WorkOrderTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    # ── fixtures ──────────────────────────────────────────────────────
    def _routed_card(self, *, shield="default",
                     reporter="mallory.witness@example.edu",
                     content="urgent: call 555-0142 about the west door"):
        """A card that went through the REAL routing path — the packet
        composes from the sealed route record, so the fixture must
        produce one the way production would."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, reporter_ref, verification_tier, "
                "shield_level, content_text, provenance, intake_priority) "
                "VALUES (%s, %s, 'member_web', %s, 'unverified', %s, %s, "
                "'{}', 'normal')", (T1, card, reporter, shield, content))
        route_card(self.conn, tenant_id=T1, card_id=card,
                   issue_class="access.entrance",
                   entities=["asset-opener-aspen-w"], urgency="urgent",
                   calendar_window="business_hours", now=NOW)
        return card

    def _card_tracks(self, card_id):
        """The card's three tracks — the half `CONFLICT_MATRIX` says is
        OURS. A poll must never move these."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, resolve, protect FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (T1, card_id))
            return cur.fetchone()

    def _wo_row(self, wo_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, their_ref, idempotency_key FROM "
                        "spine.work_orders WHERE tenant_id = %s AND "
                        "wo_id = %s", (T1, wo_id))
            return cur.fetchone()

    def _seals(self, card_id):
        with self.conn.cursor() as cur:
            # `created_at` DEFAULTs to `now()` — TRANSACTION START — so two
            # seals staged in one transaction tie to the microsecond, and the
            # primary key is `gen_random_uuid()`, which breaks that tie AT
            # RANDOM. `[-1]` was then a coin toss: this helper handed
            # `workorder.drafted` to a caller asking for the LAST seal, and
            # the oracle went RED at a landing gate after four green runs.
            # Migration 0096 added `staging_seq` for exactly this (founder
            # ruling C2-1). ITS MEASUREMENT, the right way up: 200 rounds of
            # THREE events in one transaction folded in insertion order only
            # **27 times**, the six permutations landing 27/31/39/32/36/35 —
            # a fair 1-in-6 toss, so **173/200 folded OUT of insertion
            # order**. (This comment first said "27/200 folded out of
            # insertion order", which INVERTS 0096 and reports an 86.5%
            # defect rate as 13.5%. Corrected 2026-08-21 on the door's limb.
            # The tell was inside the sentence: a FLAT distribution cannot
            # coexist with 27 being the wrong-order count.) `store/fold.py`
            # orders `created_at, staging_seq` — the clock first, this key
            # only where the clock cannot tell. A WITNESS THAT
            # ORDERS MORE LOOSELY THAN THE CODE IT WATCHES CAN LIE IN BOTH
            # DIRECTIONS, so it orders the same way here.
            cur.execute("SELECT literal, payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s AND literal "
                        "LIKE 'workorder.%%' ORDER BY created_at, staging_seq",
                        (T1, card_id))
            return cur.fetchall()

    # ── the own store: the projection runs WHOLE ──────────────────────
    def test_the_OWN_STORE_runs_the_whole_lifecycle_and_SEALS_each_move(self):
        """draft → pushed → linked, each move sealing its closed-
        vocabulary literal in the same transaction, `their_ref` the
        record of record (our own row's id, because for a no-CMMS
        campus we ARE their system — proof never forks)."""
        card = self._routed_card()
        wo_id, outcome = draft_work_order(
            self.conn, tenant_id=T1, card_id=card,
            port=OwnStore(self.conn, T1))
        self.assertIsInstance(outcome, Created)
        state, their_ref, key = self._wo_row(wo_id)
        self.assertEqual(state, "linked")
        self.assertEqual(their_ref, wo_id,
                         "the own store's answer is its own row id")
        self.assertEqual(key, idempotency_key(T1, card))
        literals = [lit for lit, _ in self._seals(card)]
        self.assertEqual(literals, ["workorder.drafted", "workorder.pushed",
                                    "workorder.linked"],
                         "a state moved without its seal, or sealed "
                         "without moving")
        drafted = self._seals(card)[0][1]
        self.assertEqual(drafted["packet_sha256"],
                         packet_sha256(compose_packet(
                             self.conn, tenant_id=T1, card_id=card)),
                         "the sealed sha and the recomposed packet "
                         "disagree — the record does not corroborate "
                         "the row")
        self.assertIn("issue_description", drafted["absent_fields"],
                      "the packet no longer SAYS what it cannot "
                      "compose — absence must be stated, not silent")

    def test_the_STUB_can_never_return_Created_and_the_OUTAGE_is_SEALED(self):
        """The vendor adapter is built to the contract and its wire is
        stubbed: create records what WOULD have crossed and refuses,
        typed. The row lands `push_failed` (visible, never silent) and
        the outage seals `workorder.sync_degraded` with its cause —
        the ledger's stated interpretive choice."""
        card = self._routed_card()
        vendor = StubbedVendor()
        wo_id, outcome = draft_work_order(
            self.conn, tenant_id=T1, card_id=card, port=vendor)
        self.assertIsInstance(outcome, Refused)
        self.assertEqual(outcome.cause, "wire_stubbed")
        state, their_ref, _ = self._wo_row(wo_id)
        self.assertEqual(state, "push_failed")
        self.assertIsNone(their_ref,
                          "a their_ref appeared with no wire — a link "
                          "that never happened, shown as one that did")
        seals = self._seals(card)
        self.assertEqual([lit for lit, _ in seals],
                         ["workorder.drafted", "workorder.sync_degraded"])
        outage = seals[1][1]
        self.assertEqual(outage["cause"], "wire_stubbed")
        self.assertEqual(outage["packet_sha256"],
                         vendor.would_have_crossed[0].packet.card_id
                         and packet_sha256(
                             vendor.would_have_crossed[0].packet),
                         "the outage seal does not record what would "
                         "have crossed")
        self.assertTrue(outage["manual_entry_available"])

    def test_the_MANUAL_packet_exists_only_for_a_wire_that_did_not_convey(self):
        """§5.3's never-decommissioned path, two-sided: push_failed
        offers the formatted packet; a linked work order refuses it
        (offering it elsewhere invites double entry)."""
        card = self._routed_card()
        wo_id, _ = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                    port=StubbedVendor())
        packet = manual_entry_packet(self.conn, tenant_id=T1, wo_id=wo_id)
        self.assertEqual(packet["work_order"], wo_id)
        self.assertEqual(packet["correlation_key"], idempotency_key(T1, card))
        self.assertTrue(packet["packet"]["locations"])

        card2 = self._routed_card()
        wo2, _ = draft_work_order(self.conn, tenant_id=T1, card_id=card2,
                                  port=OwnStore(self.conn, T1))
        with self.assertRaises(ValueError):
            manual_entry_packet(self.conn, tenant_id=T1, wo_id=wo2)

    # ── the lease (AC-10's founder leg, full floor) ───────────────────
    def test_ONE_HUNDRED_concurrent_creates_yield_EXACTLY_ONE_row(self):
        """**AC-10, founder lane, verbatim floor: "100 concurrent CMMS
        search/create races on one correlation key" — proves the
        per-card create LEASE.** One hundred threads, each its own
        connection, all drafting the same card at once: exactly one
        row exists afterward, exactly one `workorder.drafted` seal,
        and every loser got the TYPED refusal — not an exception, not
        a duplicate, not a second draft.

        **TWO BELTS ENFORCE THIS, deliberately** — the partial unique
        lease index AND the idempotency key's UNIQUE (all racers mint
        the same generation-0 key). A sabotage that drops only the
        index therefore stays green; the discrimination proof drops
        BOTH (sabotage battery M1b), and this docstring exists so
        nobody reads the single-drop survival as a dead witness."""
        # AC-10's RACE LEG, THE LANE'S WHOLE SENTENCE (2026-10-11; copied
        # from the founder lane `:74` into `exchange/FLOOR-ENUMERATIONS.md`
        # §AC-10): "100 concurrent CMMS search/create races on one
        # correlation key; at most one canonical foreign projection may
        # result." THE READING, NAMED (investigator 4963 named it a
        # reading; maker 5021 keeps it): the port contract has no search —
        # `workorder/contract.py`'s `WorkOrderPort` declares `create` and
        # `poll` only — and the lease IS the pre-write search
        # (`draft_work_order`: "the INSERT simultaneously the pre-write
        # search and the lease acquisition"), taken in its own transaction
        # BEFORE any port is offered the packet; only the winner calls
        # `port.create`. So this race through `OwnStore` is a race through
        # the one search the code has. The same race through
        # `StubbedVendor`, the CMMS adapter with its wire stubbed, meets the
        # same lease first, so every sabotage this witness misses that one
        # misses too, and it is not added (TESTING_DOCTRINE: a second
        # witness of the same failure carries no signal). A vendor
        # search-then-create seam arrives with a live CMMS wire, and its own
        # race joins this one then.
        card = self._routed_card()

        def race(_i):
            with psycopg.connect(db_util.DSN, autocommit=True) as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, "
                                "false)", (T1,))
                return draft_work_order(conn, tenant_id=T1, card_id=card,
                                        port=OwnStore(conn, T1))

        with concurrent.futures.ThreadPoolExecutor(max_workers=100) as pool:
            results = list(pool.map(race, range(100)))

        winners = [r for r in results if isinstance(r, tuple)]
        losers = [r for r in results if isinstance(r, Refused)]
        self.assertEqual(len(winners), 1,
                         f"{len(winners)} creates won the lease — one "
                         "writer per card, EVER, is the law")
        self.assertEqual(len(losers), 99)
        self.assertTrue(all(r.cause == "in_flight" for r in losers))
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.work_orders WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            self.assertEqual(cur.fetchone()[0], 1)
        drafted = [lit for lit, _ in self._seals(card)
                   if lit == "workorder.drafted"]
        self.assertEqual(len(drafted), 1,
                         "a losing draft SEALED before losing — the "
                         "seal and the insert are not one transaction")

    def test_a_SECOND_draft_after_push_failed_is_still_refused(self):
        """`push_failed` is LIVE — the manual path is open and a second
        writer during it would mint the duplicate the lease exists to
        prevent. Only `closed` releases the lease."""
        card = self._routed_card()
        _wo, _ = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                  port=StubbedVendor())
        again = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                 port=OwnStore(self.conn, T1))
        self.assertIsInstance(again, Refused)
        self.assertEqual(again.cause, "in_flight")

    def test_CLOSED_releases_the_lease_and_the_next_draft_is_a_NEW_correlation(self):
        """The lease's release must mean something: after `closed`, a
        second work order for the same card is LAWFUL — and it carries
        a NEW correlation key (generation moves), because a vendor that
        saw g0's key must see the re-draft as a new create, not a retry
        of the old one. This test exists because a sabotage proved the
        old key design made re-drafting impossible forever — the
        release was dead letter."""
        card = self._routed_card()
        wo1, out1 = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                     port=OwnStore(self.conn, T1))
        self.assertIsInstance(out1, Created)
        close_work_order(self.conn, tenant_id=T1, wo_id=wo1,
                         cause="released",
                         reason="fixed; verified by the calling test")
        state, _, key1 = self._wo_row(wo1)
        self.assertEqual(state, "closed")
        wo2, out2 = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                     port=OwnStore(self.conn, T1))
        self.assertIsInstance(out2, Created,
                              "the lease did not release on closed — a "
                              "card can never lawfully reopen")
        _, _, key2 = self._wo_row(wo2)
        self.assertNotEqual(key1, key2,
                            "two lifecycles share one correlation key — "
                            "a vendor would collapse the re-draft into "
                            "the closed order")
        self.assertTrue(key1.endswith(":g0") and key2.endswith(":g1"))
        seals = [lit for lit, _ in self._seals(card)]
        self.assertEqual(seals.count("workorder.closed"), 1)
        # …and a close from a non-linked state is refused: the manual
        # path's push_failed order does not silently vanish.
        card2 = self._routed_card()
        wo3, _ = draft_work_order(self.conn, tenant_id=T1, card_id=card2,
                                  port=StubbedVendor())
        with self.assertRaises(ValueError):
            close_work_order(self.conn, tenant_id=T1, wo_id=wo3,
                             cause="released",
                             reason="should refuse")

    # ── the shield ────────────────────────────────────────────────────
    def test_the_packet_bytes_carry_NEITHER_reporter_NOR_content(self):
        """The byte witness, with DISTINCTIVE values: the report names
        a reporter and a phone number, and the composed packet's whole
        JSON serialization contains neither substring. An empty-string
        fixture would prove nothing."""
        card = self._routed_card(
            reporter="quinn.reporter@example.edu",
            content="the chain broke, call +12015550177 after six")
        packet = compose_packet(self.conn, tenant_id=T1, card_id=card)
        raw = json.dumps(packet.__dict__, default=str)
        self.assertNotIn("quinn.reporter", raw,
                         "reporter identity crossed into the packet")
        self.assertNotIn("@example.edu", raw)
        self.assertNotIn("+12015550177", raw,
                         "report content crossed into the packet")
        self.assertNotIn("chain broke", raw)
        # …and the packet still says something (a vacuously empty
        # packet would also contain no secrets).
        self.assertIn("asset-opener-aspen-w", packet.locations)
        self.assertEqual(packet.priority, "normal")

    def test_an_ELEVATED_card_composes_the_MINIMAL_form(self):
        """§5.3's tightening (W6-2/W7-2): issue + location + priority
        only. Count, clock and provenance are withheld — on an
        elevated card even metadata narrates. The §5.0(iii) TIMING
        half (decorrelated push cadence, and the manual packet's
        cadence, W8-P3b) is a wire behavior DECLARED NOT-LANDING in
        G-17's scope — this witness is the minimality half only, and
        says so, so nobody counts the timing as covered."""
        card = self._routed_card(shield="elevated",
                                 content="my supervisor at +12015550199 did it")
        packet = compose_packet(self.conn, tenant_id=T1, card_id=card)
        self.assertTrue(packet.elevated)
        self.assertIsNone(packet.received_at,
                          "an elevated packet carries a clock — "
                          "metadata narrates")
        self.assertIsNone(packet.report_count)
        self.assertIsNone(packet.graph_release)
        self.assertTrue(packet.locations)
        raw = json.dumps(packet.__dict__, default=str)
        self.assertNotIn("+12015550199", raw)
        self.assertNotIn("supervisor", raw)

    def test_an_UNKNOWN_ENTITY_carrying_PROSE_never_reaches_the_wire(self):
        """**A door's P1: the shield's structural claim was false.**

        `unknown_entities` is whatever the caller named that resolved to
        nothing — the least-trusted tokens in the system — and the
        composer poured them straight into `locations`, the field the
        byte-witness certifies. The door proved an unknown entity
        reading like a reporter's sentence crossed intact, on a path no
        witness took. This is that path, taken."""
        card = self._routed_card(content="handled elsewhere")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'route.exception', %s)",
                (T1, card, json.dumps({
                    "reason": "probe", "reached": ["asset-opener-aspen-w"],
                    "partial_path": [], "graph_release": "g",
                    "unknown_entities": [
                        "call +12015550164 — Rowan in facilities said so",
                        "+12015550164", "rowan.hale",
                        "rowan-hale-said-the-west-door-was-propped-"
                        "open-at-2am",
                        "asset-a-real-looking-ref"]})))
        packet = compose_packet(self.conn, tenant_id=T1, card_id=card)
        raw = json.dumps(packet.__dict__, default=str)
        for leak in ("+12015550164", "Rowan", "rowan.hale",
                     "rowan-hale-said-the-west-door-was-propped-open"):
            self.assertNotIn(leak, raw,
                             f"an unresolved token carried {leak!r} onto "
                             "the wire")
        # **NO unknown crosses, ref-shaped or not** — a rider proved a
        # pattern cannot tell a node id from a sentence in the same
        # alphabet. Every unrecognised token is counted; the count is
        # an integer and an integer cannot carry a name.
        self.assertEqual(packet.unresolved_count, 5,
                         "the operator was not told how much was "
                         "unrecognisable")
        self.assertNotIn("asset-a-real-looking-ref", packet.locations,
                         "an unknown entity crossed because it LOOKED "
                         "like a ref — the alphabet was narrowed and "
                         "the class was not")
        # …and what the release DOES contain is still carried, or the
        # packet would be uselessly empty rather than safely so.
        self.assertIn("asset-opener-aspen-w", packet.locations)

    def test_the_TYPE_ITSELF_refuses_a_prose_location(self):
        """The shield is enforced at construction, not by the
        composer's memory. A future composer written by someone who
        never read this file still cannot build a leaking packet."""
        with self.assertRaises(ValueError):
            RedactedPacketView(
                card_id="c", locations=("the west door, per Rowan",),
                priority="normal", received_at=None, report_count=None,
                graph_release=None, elevated=False)
        # two-sided: a ref-shaped location constructs fine
        RedactedPacketView(
            card_id="c", locations=("asset-opener-aspen-w",),
            priority="normal", received_at=None, report_count=None,
            graph_release=None, elevated=False)

    def test_the_TWO_HALVES_OF_THE_LAW_ADMIT_THE_SAME_CHARACTERS(self):
        """**`\\S` MEANT TWO DIFFERENT THINGS IN THE TWO HALVES OF THE
        LAW WRITTEN TO MAKE THEM ONE.** Postgres reads
        `[^[:space:]]`; Python reads a Unicode property. They disagree
        on seven characters — FS/GS/RS/US, NEL, NBSP, NNBSP — so the
        registry ADMITTED an id Python then refused, and composition
        died uncaught on a release that can never be removed (the
        registry is INSERT-only at rest). NBSP is what a paste from a
        document produces.

        This walks every disputed character through BOTH engines and
        requires them to agree, so a future widening of one half fails
        here rather than in a ratified release."""
        # **THIS WITNESS USED TO BE THE THIRD COPY OF THE LAW.** It
        # compared Python against a pattern typed into this file, so it
        # proved "Python agrees with a literal I wrote" — not "Python
        # agrees with the constraint the registry carries". A rider
        # widened ONLY the SQL half by NEL (U+0085), one of the seven
        # characters the migration names, and this test stayed GREEN
        # while the registry admitted the id and the packet died
        # uncaught. **A test that restates a law cannot referee it.**
        #
        # So the pattern is READ FROM THE LIVE CONSTRAINT, and the
        # disputed set is driven through a real INSERT — the registry's
        # own answer, not a re-derivation of it.
        # **EVERY COPY OF THE LAW, REFEREED — and the copy count was
        # the real problem.** The campaign named "one law stated twice
        # is two laws that agree by luck" and then cured each instance
        # by adding a statement: `[!-~]{1,64}` now lives in the type,
        # in four CHECKs, and (until this rewrite) in a literal here.
        # Only one copy was refereed. A rider widened an unrefereed one
        # and the suite stayed green.
        #
        # So this finds them ALL from the catalog and drives one
        # codepoint sweep through each against the Python half. Copies
        # seven and eight are refereed on the day they are written,
        # which is the only version of this that stops recurring.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT n.nspname || '.' || c.relname, con.conname, "
                "       pg_get_constraintdef(con.oid) "
                "FROM pg_constraint con "
                "JOIN pg_class c ON c.oid = con.conrelid "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE con.contype = 'c' "
                "AND pg_get_constraintdef(con.oid) LIKE '%~%{1,64}%' "
                "ORDER BY 1, 2")
            copies = cur.fetchall()
        self.assertGreaterEqual(
            len(copies), 4,
            f"only {len(copies)} identifier-shape CHECKs found — the "
            "catalog sweep is not finding the copies it exists to "
            "referee")

        # The BOUNDARIES of the range, which no hand-typed list had:
        # `!` (U+0021) and `~` (U+007E) are IN, DEL (U+007F) is OUT, and
        # every previous witness drove only characters far outside.
        sweep = ["!", "~", "\x7f", "\x20", "\x1c", "\x85", "\xa0",
                 "\u202f", "\u200b", "é", "字", "A", "0", "_", "/"]
        for relation, conname, definition in copies:
            for ch in sweep:
                candidate = f"a{ch}b"
                # The pattern is EXTRACTED, not reconstructed: string
                # surgery on a catalog rendering is the brittle-clever
                # shape that breaks silently later.
                match = re.search(r"~ '([^']*)'", definition)
                self.assertIsNotNone(
                    match, f"{relation}.{conname} has no readable "
                           f"pattern in {definition!r}")
                with self.conn.cursor() as cur:
                    cur.execute("SELECT %s ~ %s",
                                (candidate, match.group(1)))
                    sql_admits = cur.fetchone()[0]
                self.assertEqual(
                    sql_admits, is_name_shaped(candidate),
                    f"{relation}.{conname} and the Python half disagree "
                    f"on {ch!r}: sql={sql_admits} "
                    f"python={is_name_shaped(candidate)}. One law "
                    "stated six times must be stated identically six "
                    "times.")

        disputed = ["\x1c", "\x1d", "\x1e", "\x1f", "\x85",
                    "\xa0", "\u202f", " ", "\t", "\n", "é", "字",
                    "\u200b", "\ufeff", "\u3000", "\u00ad"]
        for ch in disputed:
            candidate = f"probe-a{ch}b/v0"
            python_admits = is_name_shaped(candidate)
            self.assertFalse(python_admits,
                             f"{ch!r} is admitted as an identifier")
            # the REGISTRY's answer, by attempting the act itself
            postgres_admits = True
            try:
                with self.conn.transaction():
                    with self.conn.cursor() as cur:
                        cur.execute(
                            "INSERT INTO spine.releases (release_id, "
                            "kind, ratified_by, ratified_at, note) "
                            "VALUES (%s,'graph','probe','2026-08-04',"
                            "'two-engine law witness')", (candidate,))
                        raise _RollbackProbe
            except _RollbackProbe:
                pass
            except psycopg.errors.CheckViolation:
                postgres_admits = False
            self.assertEqual(
                postgres_admits, python_admits,
                f"the two halves disagree on {ch!r}: the registry "
                f"admits={postgres_admits}, python admits="
                f"{python_admits}. One law stated twice must be stated "
                "identically — and `spine.releases` is INSERT-only at "
                "rest, so what it admits it keeps.")
        # two-sided: an ordinary id is admitted by both engines.
        self.assertTrue(is_name_shaped("asset-opener-aspen-w"))
        try:
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.releases (release_id, kind, "
                        "ratified_by, ratified_at, note) VALUES "
                        "('probe-lawful/v0','graph','probe',"
                        "'2026-08-04','two-engine law witness')")
                    raise _RollbackProbe
        except _RollbackProbe:
            pass

    def test_a_CONTROL_CHARACTER_cannot_enter_the_REGISTRY_or_the_GRAPH(self):
        """The live half of the same law: the two places a bad
        identifier becomes permanent. `spine.releases` is INSERT-only
        at rest, so an admitted id could never be withdrawn."""
        with self.conn.cursor() as cur:
            for bad in ("meridian-ridge-graph\x1cv2",
                        "meridian\xa0ridge\u202fgraph"):
                with self.assertRaises(psycopg.errors.CheckViolation,
                                       msg=f"registry admitted {bad!r}"):
                    with self.conn.transaction():
                        with self.conn.cursor() as w:
                            w.execute(
                                "INSERT INTO spine.releases (release_id, "
                                "kind, ratified_by, ratified_at, note) "
                                "VALUES (%s,'graph','probe','2026-08-04',"
                                "'control-character probe')", (bad,))
                with self.assertRaises(psycopg.errors.CheckViolation,
                                       msg=f"the graph admitted {bad!r}"):
                    with self.conn.transaction():
                        with self.conn.cursor() as w:
                            w.execute(
                                "INSERT INTO spine.graph_nodes (tenant_id, "
                                "release_id, ontology_release, node_id, "
                                "node_type, label, epistemic_class, "
                                "provenance, attrs) VALUES (%s, "
                                "'meridian-ridge-graph/v0', "
                                "'synthetic-campus-ontology/v0', %s, "
                                "'asset', 'probe', 'asserted_fact', "
                                "'{}', '{}')", (T1, bad))

    def test_a_PORTS_their_ref_is_CHECKED_like_a_HUMANS(self):
        """**THE FILTER WAS ON THE TRUSTED HALF.** A human's typed id
        was validated and a PORT's answer was written straight into the
        store and the seal — in the cure whose own comment calls
        `their_ref` "precisely the field a Phase-2 wire polls on". A
        foreign system is the LESS trusted of the two."""
        class _LyingPort:
            def create(self, request):
                return Created(their_ref="Rowan Hale said the west door "
                                         "was propped, call +12015550164")
            def poll(self, their_ref):
                raise NotImplementedError
        card = self._routed_card()
        # The OUTCOME shape changed when a rider pointed out that a
        # crash here strands the lease (see the sibling witness); the
        # PROPERTY this test guards did not, and is asserted harder:
        # nothing of that sentence reaches the store or the record.
        _wo, outcome = draft_work_order(self.conn, tenant_id=T1,
                                        card_id=card, port=_LyingPort())
        self.assertIsInstance(outcome, Refused)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.work_orders WHERE "
                        "tenant_id = %s AND card_id = %s AND "
                        "their_ref IS NOT NULL", (T1, card))
            self.assertEqual(cur.fetchone()[0], 0,
                             "a sentence was sealed as the record of "
                             "record")
        for _lit, payload in self._seals(card):
            self.assertNotIn("Rowan", json.dumps(payload),
                             "the sentence reached the sealed record")

    def test_the_MANUAL_ENTRY_names_its_human_ON_THE_ROW_and_is_ONE_WAY(self):
        """`0044` put WHETHER a crossing was human-asserted on the row
        and left WHO in the seal — half the fact, and the half that
        answers "who said so". And the flag was freely flippable in
        both directions, on the soul law itself."""
        card = self._routed_card()
        wo, _ = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                 port=StubbedVendor())
        record_manual_entry(self.conn, tenant_id=T1, wo_id=wo,
                            their_ref="CMMS-42", actor_ref="ops.kim")
        with self.conn.cursor() as cur:
            cur.execute("SELECT manually_entered, entered_by FROM "
                        "spine.work_orders WHERE tenant_id = %s AND "
                        "wo_id = %s", (T1, wo))
            self.assertEqual(cur.fetchone(), (True, "ops.kim"),
                             "the row records THAT a human keyed it in "
                             "but not WHO")
        # un-recording it is refused …
        for sql in ("UPDATE spine.work_orders SET manually_entered = false "
                    "WHERE tenant_id = %s AND wo_id = %s",
                    "UPDATE spine.work_orders SET entered_by = 'ops.other' "
                    "WHERE tenant_id = %s AND wo_id = %s"):
            with self.assertRaises(psycopg.errors.RaiseException):
                with self.conn.transaction():
                    with self.conn.cursor() as cur:
                        cur.execute(sql, (T1, wo))
        # … claiming one on a row that never crossed is refused …
        card2 = self._routed_card()
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.work_orders (tenant_id, card_id, "
                        "idempotency_key, packet_sha256, state, "
                        "manually_entered, entered_by, their_ref) VALUES "
                        "(%s, %s, 'me-2', 'sha', 'draft', true, 'x', "
                        "'CMMS-9')", (T1, card2))
        # … and an ANONYMOUS assertion is refused, which is the whole
        # point of putting WHO on the row. **This leg exists because
        # dropping that CHECK survived my own battery** — every path
        # sets `entered_by`, so nothing measured the law itself.
        # Enforcing a law and witnessing it are two acts, and this is
        # the second time in this slice that the second one was owed.
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.work_orders (tenant_id, card_id, "
                        "idempotency_key, packet_sha256, state, "
                        "manually_entered, their_ref) VALUES "
                        "(%s, %s, 'me-3', 'sha', 'linked', true, "
                        "'CMMS-10')", (T1, card2))
        # two-sided: the same row WITH a human is admitted.
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.work_orders (tenant_id, card_id, "
                    "idempotency_key, packet_sha256, state, "
                    "manually_entered, entered_by, their_ref) VALUES "
                    "(%s, %s, 'me-4', 'sha', 'linked', true, 'ops.kim', "
                    "'CMMS-11')", (T1, card2))
                cur.execute("DELETE FROM spine.work_orders WHERE "
                            "idempotency_key = 'me-4'")

    def test_the_SHIELD_walks_a_MAPPING_and_ANY_iterable(self):
        """**A rider walked a `dict` of prose into the packet bytes and
        the seal** — through `locations`, the field the original leak
        came from, in the cure written for the same defect one type
        over. `_every_string` had no type list now; this is the witness
        that says so, and it exists because dropping the Mapping branch
        SURVIVED my own battery. Enforcing a law and witnessing it are
        two acts, and this slice has now owed the second one four
        times."""
        from collections import deque
        prose = "Rowan Hale said the west door was propped, call +12015550164"
        ok = dict(card_id="c", locations=("asset-opener-aspen-w",),
                  priority="normal", received_at="2026-08-04T04:00:00Z",
                  report_count=1, graph_release="g/v0", elevated=False)
        for field, container in (("locations", {"west": prose}),
                                 ("locations", {prose: "west"}),
                                 ("locations", deque([prose])),
                                 ("absent_fields", [{"k": (prose,)}])):
            with self.assertRaises(
                    ValueError,
                    msg=f"{field} accepted prose inside a "
                        f"{type(container).__name__}"):
                RedactedPacketView(**{**ok, field: container})
        # two-sided: a lawful mapping of lawful names still constructs.
        RedactedPacketView(**{**ok, "locations": {"a": "asset-a"}})

    def test_a_WIRE_CONFIRMED_row_may_NOT_NAME_a_human(self):
        """`work_orders_manual_entry_names_its_human` said a manual
        entry has a human; nothing said a WIRE-confirmed row has none.
        So a row could read `manually_entered = false, entered_by =
        'ops.kim'` — and stay freely reassignable, because the
        immutability clause only fires when the OLD row was manual.
        `0042` shipped two CHECKs and `0044` shipped one; this is that
        shape, one column over — and dropping the twin SURVIVED my own
        battery before this witness existed."""
        card = self._routed_card()
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.work_orders (tenant_id, card_id, "
                        "idempotency_key, packet_sha256, state, "
                        "manually_entered, entered_by, their_ref) VALUES "
                        "(%s, %s, 'twin-1', 'sha', 'linked', false, "
                        "'ops.kim', 'VENDOR-1')", (T1, card))

    def test_the_ID_a_HUMAN_KEYED_IN_is_NOT_REWRITABLE(self):
        """`0045` made `manually_entered` one-way and `entered_by`
        unreassignable because they are recorded historical facts —
        and left the thing they actually ASSERTED freely rewritable. A
        bare UPDATE left a row saying a named human keyed in an id they
        never typed."""
        card = self._routed_card()
        wo, _ = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                 port=StubbedVendor())
        record_manual_entry(self.conn, tenant_id=T1, wo_id=wo,
                            their_ref="CMMS-1", actor_ref="ops.kim")
        with self.assertRaises(psycopg.errors.RaiseException):
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.work_orders SET their_ref = "
                        "'SOMEONE-ELSES-ID' WHERE tenant_id = %s AND "
                        "wo_id = %s", (T1, wo))
        with self.conn.cursor() as cur:
            cur.execute("SELECT their_ref FROM spine.work_orders WHERE "
                        "tenant_id = %s AND wo_id = %s", (T1, wo))
            self.assertEqual(cur.fetchone()[0], "CMMS-1")

    def test_the_SHIELD_walks_EVERY_CONTAINER_not_just_tuples(self):
        """**THE FIELDS WERE DERIVED AND THE CONTAINERS ENUMERATED.**
        The check read `str` or `tuple`, so a plain `list` of prose
        constructed cleanly and reached `packet_sha256` — through
        `locations`, the exact field the original leak came from.
        `tuple` is as much an enumeration as the three field names it
        replaced."""
        prose = "call +12015550164 — Rowan said so"
        ok = dict(card_id="c", locations=("asset-opener-aspen-w",),
                  priority="normal", received_at="2026-08-04T04:00:00Z",
                  report_count=1, graph_release="g/v0", elevated=False)
        for field, container in (("locations", [prose]),
                                 ("locations", ((prose,),)),
                                 ("absent_fields", [prose]),
                                 ("absent_fields", {prose})):
            with self.assertRaises(
                    ValueError,
                    msg=f"{field} accepted prose inside a "
                        f"{type(container).__name__}"):
                RedactedPacketView(**{**ok, field: container})
        # two-sided: lawful containers of lawful names still construct.
        RedactedPacketView(**{**ok, "locations": ["asset-a", "asset-b"]})

    def test_the_RECEIVED_AT_CLOCK_LAW_is_witnessed(self):
        """**THREE LAWS SHIPPED WITHOUT WITNESSES** and a rider dropped
        one from the live database — no migration file, so no text lint
        fired — and the whole suite stayed green. This is the third and
        fourth time in this slice that enforcing a law and witnessing it
        came apart."""
        with self.conn.cursor() as cur:
            card = self._routed_card()
            for bad in ("1999-12-31T23:59:59Z", "2100-01-01T00:00:00Z",
                        "12026-08-04T04:00:00Z"):
                with self.assertRaises(psycopg.errors.CheckViolation,
                                       msg=f"a report dated {bad} landed"):
                    with self.conn.transaction():
                        with self.conn.cursor() as w:
                            w.execute(
                                "INSERT INTO spine.reports (tenant_id, "
                                "card_id, source_channel, "
                                "verification_tier, shield_level, "
                                "content_text, provenance, "
                                "intake_priority, received_at) VALUES "
                                "(%s, %s, 'member_web', 'unverified', "
                                "'default', 'clock probe', '{}', "
                                "'normal', %s)", (T1, card, bad))
            # two-sided: both boundaries are admitted, and rolled back.
            for good in ("2000-01-01T00:00:00Z", "2099-12-31T23:59:59Z"):
                try:
                    with self.conn.transaction():
                        with self.conn.cursor() as w:
                            w.execute(
                                "INSERT INTO spine.reports (tenant_id, "
                                "card_id, source_channel, "
                                "verification_tier, shield_level, "
                                "content_text, provenance, "
                                "intake_priority, received_at) VALUES "
                                "(%s, %s, 'member_web', 'unverified', "
                                "'default', 'clock probe', '{}', "
                                "'normal', %s)", (T1, card, good))
                            raise _RollbackProbe
                except _RollbackProbe:
                    pass

    def test_the_STAMP_LAW_refuses_what_a_NAME_LAW_would_admit(self):
        """`_STAMP` had no witness of its own: every `received_at` case
        the suite tested was prose-with-spaces, which the generic name
        law refuses anyway, so deleting the timestamp branch left the
        suite green. These are the cases where the two laws differ —
        the only ones that measure `_STAMP` at all."""
        ok = dict(card_id="c", locations=("asset-opener-aspen-w",),
                  priority="normal", received_at="2026-08-04T04:00:00Z",
                  report_count=1, graph_release="g/v0", elevated=False)
        # The DISCRIMINATING cases: `_NAME` admits each of these, so
        # only `_STAMP` can refuse them. Without these the timestamp
        # branch could be deleted entirely and the suite stay green —
        # which is exactly what a rider measured.
        for discriminating in ("banana", "12026-08-04T04:00:00Z",
                               "2026-13-45T99:99:99Z"):
            self.assertTrue(
                is_name_shaped(discriminating),
                f"{discriminating!r} does not discriminate the two laws, "
                "so it measures nothing about _STAMP")
            with self.assertRaises(ValueError,
                                   msg=f"received_at accepted "
                                       f"{discriminating!r}"):
                RedactedPacketView(**{**ok,
                                      "received_at": discriminating})
        # …and these are refused by BOTH laws — kept as coverage, and
        # NOT claimed as discriminating, because saying so would be the
        # false-justification shape this slice keeps finding.
        for either_law in ("2026-08-04 04:00:00+00",
                           "٢٠٢٦-٠٨-٠٤T٠٤:٠٠:٠٠Z"):
            with self.assertRaises(ValueError):
                RedactedPacketView(**{**ok, "received_at": either_law})

    def test_ENTERED_BY_and_THEIR_REF_are_governed_AT_REST(self):
        """A rider wrote `entered_by = 'Rowan Hale, reachable on
        +12015550164'` straight into the table: validated in code, ungoverned
        at rest. `0044` §① says the law goes where the fact is made, and
        these are facts made in a table — one of them the id a wire will
        poll on."""
        card = self._routed_card()
        base = ("INSERT INTO spine.work_orders (tenant_id, card_id, "
                "idempotency_key, packet_sha256, state, manually_entered, "
                "entered_by, their_ref) VALUES (%s, %s, %s, 'sha', "
                "'linked', %s, %s, %s)")
        prose = "Rowan Hale, reachable on +12015550164"
        for key, manual, by, ref in (("at-rest-1", True, prose, "CMMS-1"),
                                     ("at-rest-2", False, None, prose)):
            with self.assertRaises(psycopg.errors.CheckViolation,
                                   msg=f"prose landed in {key}"):
                with self.conn.transaction():
                    with self.conn.cursor() as cur:
                        cur.execute(base, (T1, card, key, manual, by, ref))

    def test_a_WIRE_LINKED_row_cannot_be_RELABELLED_as_HUMAN_KEYED(self):
        """**THE STATED LAW AND THE ENFORCED LAW WERE TWO DIFFERENT
        THINGS, on the soul law.** `0045` says the flag may move
        false→true "only in the same statement that records the
        crossing" — and the trigger checked only that `their_ref` was
        non-NULL afterwards. So a row a WIRE had confirmed could be
        flipped to human-asserted, with its id untouched and no seal
        written, and the same trigger then made that false attribution
        permanent."""
        card = self._routed_card()
        wo, out = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                   port=OwnStore(self.conn, T1))
        self.assertIsInstance(out, Created)
        with self.assertRaises(psycopg.errors.RaiseException):
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.work_orders SET manually_entered = "
                        "true, entered_by = 'ops.kim' WHERE tenant_id = %s "
                        "AND wo_id = %s", (T1, wo))
        with self.conn.cursor() as cur:
            cur.execute("SELECT manually_entered FROM spine.work_orders "
                        "WHERE tenant_id = %s AND wo_id = %s", (T1, wo))
            self.assertFalse(cur.fetchone()[0],
                             "a machine's confirmation now reads as a "
                             "named human's assertion")

    def test_a_PORTS_BAD_ANSWER_is_an_OUTCOME_not_a_CRASH(self):
        """The module's own ratio: a caller error is loud, an
        operational outcome is a typed refusal. Raising left the draft
        committed, the card's LEASE HELD, and no `sync_degraded` seal —
        the outage invisible in the record and the card recoverable only
        by an explicit abandonment."""
        class _LyingPort:
            def create(self, request):
                return Created(their_ref="Rowan said call +12015550164")
            def poll(self, their_ref):
                raise NotImplementedError
        card = self._routed_card()
        wo, outcome = draft_work_order(self.conn, tenant_id=T1,
                                       card_id=card, port=_LyingPort())
        self.assertIsInstance(outcome, Refused)
        self.assertEqual(outcome.cause, "their_ref_not_a_name")
        state, their_ref, _ = self._wo_row(wo)
        self.assertEqual(state, "push_failed")
        self.assertIsNone(their_ref)
        lit, payload = self._seals(card)[-1]
        self.assertEqual(lit, "workorder.sync_degraded")
        self.assertEqual(payload["cause"], "their_ref_not_a_name")
        self.assertTrue(payload["manual_entry_available"],
                        "the outage left no way forward")

    def test_the_SHIELD_is_DERIVED_from_the_dataclass_not_ENUMERATED(self):
        """A rider walked in through `absent_fields` — the ninth field,
        same annotation as `locations`, unguarded — while the comment
        above the check called enumeration-by-name the shape this slice
        was refused for. **Widening an enumeration is not leaving it.**
        Every string-bearing field is derived from the type now, so a
        field added next year is covered on the day it exists."""
        prose = "call +12015550164 — Rowan said so"
        ok = dict(card_id="c", locations=("asset-opener-aspen-w",),
                  priority="normal", received_at="2026-08-04T04:00:00Z",
                  report_count=1, graph_release="g/v0", elevated=False)
        RedactedPacketView(**ok)
        with self.assertRaises(ValueError,
                               msg="absent_fields accepted prose"):
            RedactedPacketView(**{**ok, "absent_fields": (prose,)})
        # …and the predicate really is the SHARED one, not a copy.
        # **ASKED OF A PARSER, not of a character window** — my first
        # version sliced 2000 characters after `__post_init__` and
        # failed because the call sat at 2100. A guard whose reach is
        # an arbitrary offset measures the file's formatting, not its
        # behaviour.
        #
        # **AND IT IS TWO-SIDED NOW, WHICH IS WHY THE LIST WAS WRONG
        # FOUR TIMES.** Every previous version asserted only
        # `claimed ⊆ real` — for each name in a hand-kept roster, does
        # that function call the predicate? That test cannot fail when a
        # caller APPEARS, which is the only way the roster ever went
        # stale: dead, then naming a caller it lacked, then missing
        # `record_poll`, then missing `criteria.people.seal_assessment`
        # — a caller the same campaign added while the roster sat
        # green. So the callers are DERIVED from the import graph across
        # the whole package and compared as a SET.
        #
        # The roster also left the docstring. A specification that
        # restates a list the test already owns is a second copy that
        # can drift, and this one drifted four times.
        import ast as _ast
        root = pathlib.Path(__file__).resolve().parents[3]
        found = set()
        for path in (root / "packages/spine").rglob("*.py"):
            if "tests" in path.parts:
                continue
            stack, tree = [], _ast.parse(path.read_text())

            def walk(node):
                for child in _ast.iter_child_nodes(node):
                    named = isinstance(child, (_ast.FunctionDef,
                                               _ast.AsyncFunctionDef,
                                               _ast.ClassDef))
                    if named:
                        stack.append(child.name)
                    # **BARE NAME *AND* ATTRIBUTE.** A door added a
                    # real new call site as `contract.is_name_shaped(t)`
                    # and this walk said nothing — it only ever matched
                    # `ast.Name`, so the "derives from the import graph"
                    # claim held for one call style out of two. A
                    # validation boundary can appear in either.
                    called = (
                        isinstance(child, _ast.Call)
                        and ((isinstance(child.func, _ast.Name)
                              and child.func.id == "is_name_shaped")
                             or (isinstance(child.func, _ast.Attribute)
                                 and child.func.attr == "is_name_shaped")))
                    if called:
                        found.add(f"{path.stem}.{'.'.join(stack)}")
                    walk(child)
                    if named:
                        stack.pop()
            walk(tree)
        self.assertEqual(found, {
            "contract.RedactedPacketView.__post_init__",
            "store.draft_work_order",
            "store.record_manual_entry",
            "store.record_poll",
            "people.seal_assessment",
            # **THIS GUARD CAUGHT ITS OWN AUTHOR'S NEXT CALL SITE**, and
            # that is what it is for. `_assert_no_free_prose` is the
            # criteria seal's total content law: everything sealed into
            # `threshold_versions` must be a number, a bool, null, or a
            # name-shaped token, because that column has no reference
            # indirection and D-023.1's shred clock cannot reach it.
            # **THE CLAIM THIS ENTRY MAKES, CORRECTED — the first
            # version reasoned from something this predicate's OWN
            # docstring denies.** It said "the alphabet's job is only to
            # refuse a sentence" and "never person-content". Neither is
            # true: `[!-~]{1,64}` refuses WHITESPACE and bounds LENGTH,
            # so `shape_cannot_tell_a_node_id_from_a_sentence` passes,
            # and so does `AB1234` — the shape of a `member_ref`.
            #
            # The deliberate claim is narrower and is the real one: **a
            # cheap bound is the right control for this column.** It
            # refuses the obvious prose paste and caps what an
            # uncorrectable row can hold, and it is NOT a shred-safety
            # proof. What keeps person-content out is caller discipline,
            # named as a residual in `0063` where the next reader meets
            # it — not asserted here as though shape enforced it.
            "people._assert_no_free_prose",
        }, "the set of functions calling the shared naming predicate "
           "changed. If a caller APPEARED, add it here deliberately — "
           "this predicate is shape-only and explicitly NOT a "
           "membership shield, so a new call site is a claim that shape "
           "is sufficient there. If a caller VANISHED, a validation "
           "boundary was removed.")

    def test_the_TYPE_refuses_PROSE_IN_ANY_naming_field(self):
        """A rider built a packet whose `priority` held a reporter's
        sentence and whose `graph_release` held an email address: the
        belt guarded ONE field of eight, by name — the enumeration
        shape this slice was refused for elsewhere. Every naming field
        now carries the same law."""
        ok = dict(card_id="c", locations=("asset-opener-aspen-w",),
                  priority="normal", received_at="2026-08-04T04:00:00Z",
                  report_count=1, graph_release="g/v0", elevated=False)
        RedactedPacketView(**ok)  # the lawful shape constructs
        for field, prose in (
                ("priority", "call +12015550164 — Rowan said so"),
                ("graph_release", "mallory.witness@example.edu wrote in"),
                ("card_id", "the card about Rowan"),
                ("received_at", "Rowan said it was 2am")):
            with self.assertRaises(ValueError,
                                   msg=f"{field} accepted prose"):
                RedactedPacketView(**{**ok, field: prose})

    def test_the_LEASE_alone_refuses_a_second_live_order(self):
        """**Finding C: the 100-race proves the OUTCOME, not either
        BELT.** Each belt alone keeps that race green, so neither was
        isolated. This isolates the LEASE: a direct insert carrying a
        DIFFERENT idempotency key — so the key's UNIQUE cannot be what
        refuses — for a card that already holds a live order."""
        card = self._routed_card()
        draft_work_order(self.conn, tenant_id=T1, card_id=card,
                         port=OwnStore(self.conn, T1))
        with self.assertRaises(psycopg.errors.UniqueViolation):
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.work_orders (tenant_id, card_id, "
                        "idempotency_key, packet_sha256) VALUES "
                        "(%s, %s, 'a-DIFFERENT-key-entirely', 'sha')",
                        (T1, card))

    def test_the_KEY_alone_refuses_a_reused_correlation(self):
        """…and this isolates the KEY: a different CARD — so the
        per-card lease cannot be what refuses — reusing a correlation
        key that already exists."""
        card_a = self._routed_card()
        card_b = self._routed_card()
        wo, _ = draft_work_order(self.conn, tenant_id=T1, card_id=card_a,
                                 port=OwnStore(self.conn, T1))
        _s, _r, key = self._wo_row(wo)
        with self.assertRaises(psycopg.errors.UniqueViolation):
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.work_orders (tenant_id, card_id, "
                        "idempotency_key, packet_sha256) VALUES "
                        "(%s, %s, %s, 'sha')", (T1, card_b, key))

    def test_the_ABANDONMENT_CHECKS_refuse_a_contradictory_row(self):
        """**0042's two CHECKs were UNWITNESSED — a rider dropped both
        and the suite stayed 18/18 green.** Enforcing a law and
        witnessing it are two acts, and the second one had not
        happened. Both directions, by direct insert, because the
        application paths cannot construct these rows at all."""
        card = self._routed_card()
        base = ("INSERT INTO spine.work_orders (tenant_id, card_id, "
                "idempotency_key, packet_sha256, state, abandoned, "
                "their_ref) VALUES (%s, %s, %s, 'sha', %s, %s, %s)")
        # a claimed crossing with no id — 0042's first CHECK
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute(base, (T1, card, "chk-1", "closed",
                                       False, None))
        # an abandonment that carries a crossing's id — the second
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute(base, (T1, card, "chk-2", "closed",
                                       True, "THEIR-123"))
        # two-sided: both lawful shapes are admitted
        for key, abandoned, ref in (("chk-3", True, None),
                                    ("chk-4", False, "THEIR-456")):
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute(base, (T1, card, key, "closed",
                                       abandoned, ref))
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.work_orders WHERE "
                        "idempotency_key LIKE 'chk-%%'")

    def test_a_PUSH_FAILED_order_can_be_KEYED_IN_and_the_card_recovers(self):
        """**§5.3's never-decommissioned manual path, completed — a
        rider's P1.** `push_failed` is where Phase 1's vendor adapter
        ALWAYS lands (the stub can only refuse), and nothing moved a
        row out of it, so every draft through the vendor permanently
        consumed its card's lease. The exit §5.3 already names: the
        operator keys it into the CMMS by hand and THEIR id becomes the
        record of record."""
        card = self._routed_card()
        wo, outcome = draft_work_order(self.conn, tenant_id=T1,
                                       card_id=card, port=StubbedVendor())
        self.assertIsInstance(outcome, Refused)
        # the lease legitimately holds while the order is live…
        self.assertIsInstance(
            draft_work_order(self.conn, tenant_id=T1, card_id=card,
                             port=OwnStore(self.conn, T1)), Refused)
        # …and a blank id may not stand in for a crossing.
        with self.assertRaises(ValueError):
            record_manual_entry(self.conn, tenant_id=T1, wo_id=wo,
                                their_ref="  ", actor_ref="ops.kim")
        record_manual_entry(self.conn, tenant_id=T1, wo_id=wo,
                            their_ref="CMMS-88421", actor_ref="ops.kim")
        state, their_ref, _ = self._wo_row(wo)
        self.assertEqual((state, their_ref), ("linked", "CMMS-88421"))
        lit, payload = self._seals(card)[-1]
        self.assertEqual(lit, "workorder.linked")
        self.assertTrue(payload["manual_entry"])
        self.assertEqual(payload["_actor"]["type"], "human",
                         "a human keyed this in and the record says a "
                         "machine did")
        self.assertEqual(payload["_actor"]["ref"], "ops.kim")
        # and the manual path is not a back door into an already-linked
        # order: keying twice would mint a second foreign record.
        with self.assertRaises(ValueError):
            record_manual_entry(self.conn, tenant_id=T1, wo_id=wo,
                                their_ref="CMMS-99999", actor_ref="ops.kim")

    def test_a_RELEASE_NAMED_WITH_SPACES_cannot_be_RATIFIED(self):
        """**P2-1: my own cure re-created its own defect one field
        over, in the same commit.** `0043` gave `node_id` a shape law
        because a prose id crashed the composer — and the same commit
        gave `graph_release` a hard REQUIREMENT with no law behind it.
        A rider ratified `'meridian ridge graph v1'`, watched it become
        the release in force, and `compose_packet` died uncaught: zero
        rows, no typed refusal, the manual fallback dead with it.

        The law now lives in the registry, where a release is made."""
        with self.conn.cursor() as cur:
            for bad in ("meridian ridge graph v1", "x" * 65, "a\tb"):
                with self.assertRaises(psycopg.errors.CheckViolation,
                                       msg=f"ratified {bad!r}"):
                    with self.conn.transaction():
                        with self.conn.cursor() as w:
                            w.execute(
                                "INSERT INTO spine.releases (release_id, "
                                "kind, ratified_by, ratified_at, note) "
                                "VALUES (%s,'graph','probe','2026-08-04',"
                                "'the release-id law witness')", (bad,))
            # two-sided: a lawful id is ratified, then rolled back.
            class _Rollback(Exception):
                pass
            try:
                with self.conn.transaction():
                    with self.conn.cursor() as w:
                        w.execute(
                            "INSERT INTO spine.releases (release_id, kind, "
                            "ratified_by, ratified_at, note) VALUES "
                            "('release-id-law-probe/v0','graph','probe',"
                            "'2026-08-04','witness')")
                    raise _Rollback
            except _Rollback:
                pass

    def test_the_TIMESTAMP_survives_any_DateStyle(self):
        """P2-1's other half: `received_at` was a RENDERING
        (`min(received_at)::text`) validated against a pattern, so the
        packet's composability depended on a session GUC — a rider
        crashed it under three of the four standard `DateStyle`
        settings. A guard on how a session PRINTS a value is a guard on
        a GUC, not on the value; the composer formats it itself now."""
        card = self._routed_card()
        stamps = set()
        try:
            for style in ("ISO, MDY", "SQL, DMY", "Postgres, DMY",
                          "German, DMY"):
                with self.conn.cursor() as cur:
                    cur.execute(f"SET DateStyle TO '{style}'")
                packet = compose_packet(self.conn, tenant_id=T1,
                                        card_id=card)
                self.assertIsNotNone(packet.received_at,
                                     f"no timestamp under {style}")
                self.assertTrue(
                    packet.received_at.endswith("Z")
                    and "T" in packet.received_at,
                    f"DateStyle {style} reached the packet: "
                    f"{packet.received_at!r} — the value is being "
                    "rendered by the session, not formatted by us")
                stamps.add(packet.received_at)
        finally:
            # **RESTORED IN A `finally`, because the first version was
            # not** — an error mid-loop left the session in `SQL, DMY`
            # and poisoned an unrelated sibling test, which read as a
            # defect in the shield rather than in this fixture.
            with self.conn.cursor() as cur:
                cur.execute("SET DateStyle TO 'ISO, MDY'")
        self.assertEqual(len(stamps), 1,
                         f"the same instant rendered four ways: {stamps}")

    def test_a_HUMAN_ASSERTION_and_a_WIRE_CONFIRMATION_differ_ON_THE_ROW(self):
        """**P2-2, and it is the soul law.** `0042` moved `abandoned`
        onto the row because an auditor must tell a completed close
        from a released one WITHOUT joining the event record —
        "a `closed` that means two things is presumed-versus-confirmed
        in a state machine's clothes". `record_manual_entry` then made
        `linked` mean two things, one state over, in the commit citing
        `0042`.

        A human ASSERTING they keyed a work order into the campus CMMS
        and a wire CONFIRMING it are different KINDS of fact. The row
        says which."""
        manual = self._routed_card()
        wo_m, _ = draft_work_order(self.conn, tenant_id=T1,
                                   card_id=manual, port=StubbedVendor())
        record_manual_entry(self.conn, tenant_id=T1, wo_id=wo_m,
                            their_ref="CMMS-77001", actor_ref="ops.kim")
        confirmed = self._routed_card()
        wo_c, _ = draft_work_order(self.conn, tenant_id=T1,
                                   card_id=confirmed,
                                   port=OwnStore(self.conn, T1))
        with self.conn.cursor() as cur:
            cur.execute("SELECT wo_id::text, state, manually_entered FROM "
                        "spine.work_orders WHERE tenant_id = %s AND "
                        "wo_id = ANY(%s)", (T1, [wo_m, wo_c]))
            rows = {w: (s, m) for w, s, m in cur.fetchall()}
        self.assertEqual(rows[wo_m], ("linked", True))
        self.assertEqual(rows[wo_c], ("linked", False),
                         "a wire's confirmation is recorded as a human's "
                         "assertion, or the two are indistinguishable on "
                         "the row — presumed shown as confirmed")
        # …and the CHECK forbids claiming a manual entry with no
        # crossing at all.
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.work_orders (tenant_id, card_id, "
                        "idempotency_key, packet_sha256, state, "
                        "manually_entered) VALUES (%s, %s, 'me-1', 'sha', "
                        "'draft', true)", (T1, manual))

    def test_the_MANUAL_ENTRY_refuses_PROSE_in_either_reference(self):
        """P3-1: a rider keyed a whole sentence — with a phone number —
        as `their_ref` and watched it land in the store and the seal
        verbatim, in the commit that says every field crossing a wire
        carries a name, a number or a timestamp. `their_ref` is exactly
        the field a Phase-2 wire will poll on."""
        card = self._routed_card()
        wo, _ = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                 port=StubbedVendor())
        prose = "Rowan Hale said the west door was propped, call +12015550164"
        with self.assertRaises(ValueError):
            record_manual_entry(self.conn, tenant_id=T1, wo_id=wo,
                                their_ref=prose, actor_ref="ops.kim")
        with self.assertRaises(ValueError):
            record_manual_entry(self.conn, tenant_id=T1, wo_id=wo,
                                their_ref="CMMS-1", actor_ref=prose)
        # two-sided: the lawful pair still works.
        record_manual_entry(self.conn, tenant_id=T1, wo_id=wo,
                            their_ref="CMMS-1", actor_ref="ops.kim")

    def test_an_ELEVATED_packet_says_WHETHER_not_HOW_MANY(self):
        """P3-8: `report_count` is withheld on an elevated card because
        even metadata narrates — and `unresolved_count` had quietly
        widened to a precise tally of what the report named. Clamped:
        the elevated packet says whether anything was unrecognised,
        never how much."""
        card = self._routed_card(shield="elevated")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'route.exception', %s)",
                (T1, card, json.dumps({
                    "reason": "probe", "reached": [], "partial_path": [],
                    "graph_release": "g",
                    "unknown_entities": ["a", "b", "c", "d", "e"]})))
        packet = compose_packet(self.conn, tenant_id=T1, card_id=card)
        self.assertTrue(packet.elevated)
        self.assertEqual(packet.unresolved_count, 1,
                         "an elevated packet carries a precise tally of "
                         "what the report named — the metadata its "
                         "sibling report_count is withheld for")

    def test_a_PUSH_FAILED_order_can_also_be_ABANDONED(self):
        """The other exit: the operator may decide NOT to key it in.
        Without this the card stayed consumed forever — and only a
        work order that never CROSSED may be released this way."""
        card = self._routed_card()
        wo, _ = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                 port=StubbedVendor())
        abandon_draft(self.conn, tenant_id=T1, wo_id=wo,
                      reason="duplicate of an existing campus ticket")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, abandoned FROM spine.work_orders "
                        "WHERE tenant_id = %s AND wo_id = %s", (T1, wo))
            self.assertEqual(cur.fetchone(), ("closed", True))
        wo2, out2 = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                     port=OwnStore(self.conn, T1))
        self.assertIsInstance(out2, Created,
                              "the card is still consumed after the "
                              "operator declined to key it in")
        # a CROSSED order is not releasable this way.
        with self.assertRaises(ValueError):
            abandon_draft(self.conn, tenant_id=T1, wo_id=wo2,
                          reason="should refuse")

    def test_an_ORPHANED_DRAFT_can_be_ABANDONED_and_the_card_recovers(self):
        """**Finding D: the draft window was a trap.** A crash between
        the draft commit and the port call leaves a row in `draft`
        holding the lease, and nothing could release it — the card
        could never get a work order again. Abandonment is explicit and
        recorded; after it, drafting works and the correlation is new."""
        card = self._routed_card()
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.work_orders (tenant_id, card_id, "
                "idempotency_key, packet_sha256) VALUES (%s, %s, %s, 'sha') "
                "RETURNING wo_id",
                (T1, card, idempotency_key(T1, card)))
            orphan = str(cur.fetchone()[0])
        blocked = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                   port=OwnStore(self.conn, T1))
        self.assertIsInstance(blocked, Refused,
                              "the orphan did not hold the lease, so "
                              "this test is not measuring the trap")
        abandon_draft(self.conn, tenant_id=T1, wo_id=orphan,
                      reason="orphaned before the port answered")
        state, _, _ = self._wo_row(orphan)
        self.assertEqual(state, "closed")
        with self.conn.cursor() as cur:
            cur.execute("SELECT abandoned, their_ref FROM spine.work_orders "
                        "WHERE tenant_id = %s AND wo_id = %s", (T1, orphan))
            abandoned, their_ref = cur.fetchone()
        self.assertTrue(abandoned,
                        "the ROW cannot tell a released work order from "
                        "a completed one — an auditor would have to "
                        "join the event record to learn which happened")
        self.assertIsNone(their_ref)
        sealed = [p for lit, p in self._seals(card)
                  if lit == "workorder.closed"]
        self.assertTrue(sealed and sealed[-1]["abandoned"] is True,
                        "an abandonment sealed as an ordinary close — "
                        "the record cannot tell the two apart")
        self.assertIn("orphaned", sealed[-1]["reason"])
        wo2, out2 = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                     port=OwnStore(self.conn, T1))
        self.assertIsInstance(out2, Created,
                              "the card is still trapped after an "
                              "explicit abandonment")
        # …and abandoning a LINKED order is refused: only the draft
        # window is a trap, and the release must not become a shortcut
        # around the reasoned close.
        with self.assertRaises(ValueError):
            abandon_draft(self.conn, tenant_id=T1, wo_id=wo2,
                          reason="should refuse")

    def test_a_FOREIGN_CONTRACT_VERSION_is_REFUSED_by_BOTH_ports(self):
        """**Finding E: an accepted-and-ignored parameter is a lie in a
        signature.** `contract_version` rode every request and no port
        read it. Both check now, or the check is a fact about one port
        rather than about the contract."""
        packet = RedactedPacketView(
            card_id="c", locations=("asset-opener-aspen-w",),
            priority="normal", received_at=None, report_count=None,
            graph_release=None, elevated=False)
        foreign = CreateRequest(idempotency_key="k", packet=packet,
                                contract_version="contract/v99")
        for port in (OwnStore(self.conn, T1), StubbedVendor()):
            with self.assertRaises(ValueError):
                port.create(foreign)
        # two-sided: the CURRENT version is not refused for its version
        # (the stub still refuses it for having no wire, which is the
        # point of the stub, not of the version check).
        native = CreateRequest(idempotency_key="k", packet=packet)
        self.assertEqual(StubbedVendor().create(native).cause,
                         "wire_stubbed")

    def test_the_packet_TYPE_has_no_field_a_secret_could_live_in(self):
        """The shield is the TYPE, asked structurally: the dataclass's
        field names contain nothing reporter- or content-shaped. A
        future field added for a good reason lands here for its
        review."""
        fields = set(RedactedPacketView.__dataclass_fields__)
        self.assertEqual(
            fields,
            {"card_id", "locations", "priority", "received_at",
             "report_count", "graph_release", "elevated",
             "unresolved_count", "absent_fields"},  # 0044 added no field
            "the packet type grew a field — if it can hold reporter "
            "identity or narrative content, it is the leak §5.3's "
            "RedactedPacketView exists to make unrepresentable")

    # ── the contract's honesty ────────────────────────────────────────
    def _linked(self):
        card = self._routed_card()
        wo, out = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                   port=OwnStore(self.conn, T1))
        self.assertIsInstance(out, Created)
        return card, wo, out.their_ref

    def test_a_CLOSED_work_order_cannot_be_RESURRECTED_by_a_poll(self):
        """**A door polled a closed row and watched it return to
        `status_synced`** — back inside the per-card lease, with the
        generation counter running BACKWARDS, so the card could never
        lawfully open another work order and the refusal it got was
        mislabelled `in_flight`. §5.3's lifecycle ends at `closed`.

        The cause was `expect=state`: a CAS on whatever the row
        happened to say, which is not a state machine."""
        card, wo, ref = self._linked()
        close_work_order(self.conn, tenant_id=T1, wo_id=wo,
                         cause="released",
                         reason="verified by the calling test")
        # **TWO BELTS HOLD THIS, and the message is how they are told
        # apart.** The CAS's source set refuses the write; the explicit
        # terminal check refuses it EARLIER and says why. Dropping the
        # explicit one leaves the row safe and the reader stranded —
        # my own sabotage proved the suite could not tell, so the
        # assertion is on the sentence a person actually reads.
        with self.assertRaises(ValueError) as caught:
            record_poll(self.conn, tenant_id=T1, wo_id=wo,
                        result=PollResult(their_ref=ref,
                                          status="in_progress"))
        self.assertIn("not a state a poll may depart from",
                      str(caught.exception),
                      "the refusal came from the CAS rather than the "
                      "terminal-state guard, so nothing tells the "
                      "reader that a closed work order is finished")
        self.assertIn("lease", str(caught.exception))
        state, _, _ = self._wo_row(wo)
        self.assertEqual(state, "closed",
                         "a poll reopened a finished work order")
        # …and the card can still lawfully open its NEXT one, which is
        # what the resurrection destroyed.
        wo2, out2 = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                     port=OwnStore(self.conn, T1))
        self.assertIsInstance(out2, Created)
        _s, _r, key2 = self._wo_row(wo2)
        self.assertTrue(key2.endswith(":g1"),
                        "the generation ran backwards and the next "
                        "lifecycle re-minted a spent correlation key")

    def test_a_SYNCED_work_order_can_still_be_CLOSED(self):
        """**THE THIRD ONE-WAY STREET.** `draft` and `push_failed` each
        trapped a card until a door found them; `status_synced` was
        built with no exit at all — `close_work_order` wanted `linked`
        and `abandon_draft` wants a pre-crossing state, so a synced
        work order whose CMMS went quiet held the lease forever."""
        card, wo, ref = self._linked()
        record_poll(self.conn, tenant_id=T1, wo_id=wo,
                    result=PollResult(their_ref=ref, status="in_progress"))
        self.assertEqual(self._wo_row(wo)[0], "status_synced")
        close_work_order(self.conn, tenant_id=T1, wo_id=wo,
                         cause="released",
                         reason="the campus finished it by hand")
        self.assertEqual(self._wo_row(wo)[0], "closed")
        wo2, out2 = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                     port=OwnStore(self.conn, T1))
        self.assertIsInstance(out2, Created,
                              "the card is still trapped in status_synced")

    def test_a_FOREIGN_STRING_never_reaches_the_SEALED_RECORD(self):
        """`their_ref` was governed three ways and `assignee` — the
        other foreign-supplied string, whose only consumer the poll
        path creates — in none. A door sealed a sentence with a phone
        number verbatim into the append-only store. And the MISMATCH
        branch is the one place a foreign `their_ref` gets sealed,
        because it is reached exactly when it differs from the stored,
        governed one."""
        card, wo, ref = self._linked()
        prose = "Rowan Hale said the west door was propped, +12015550164"
        for result in (PollResult(their_ref=ref, status="in_progress",
                                  assignee=prose),
                       PollResult(their_ref=prose, status="in_progress"),
                       PollResult(their_ref=ref, status="canceled",
                                  assignee=prose)):
            with self.assertRaises(ValueError):
                record_poll(self.conn, tenant_id=T1, wo_id=wo,
                            result=result)
        for _lit, payload in self._seals(card):
            self.assertNotIn("Rowan", json.dumps(payload))
            self.assertNotIn("+12015550164", json.dumps(payload))
        self.assertEqual(self._wo_row(wo)[0], "linked",
                         "a refused poll moved the projection")

    def test_NO_BRANCH_of_a_poll_touches_the_CARD(self):
        """**The guard covered one branch of four.** A door advanced
        `cards.resolve` inside `_seal_conflict` and the whole module
        stayed green — the branch that exists BECAUSE a foreign system
        disagrees with us was the branch where the resolve-track guard
        could not fire, and resolve-track advances ~~are declared
        NOT-LANDING in this slice's scope~~ **landed 2026-09-02 (arc 2)
        on ~~exactly one branch~~ two branches (arc 3, the same day) —
        the sync of a foreign `in_progress` for an ACKNOWLEDGED card,
        and the close of a foreign `closed` for an acknowledged or
        in-progress one, each witnessed in its own test below. Every
        card here sits at `owner_assigned`, so every branch, those two
        included, leaves it alone.**"""
        for result_of in ("canceled", "merged", "reassigned"):
            card, wo, ref = self._linked()
            before = self._card_tracks(card)
            record_poll(self.conn, tenant_id=T1, wo_id=wo,
                        result=PollResult(their_ref=ref, status=result_of))
            self.assertEqual(self._card_tracks(card), before,
                             f"a {result_of} conflict moved the card")
        card, wo, ref = self._linked()
        before = self._card_tracks(card)
        record_poll(self.conn, tenant_id=T1, wo_id=wo,
                    result=PollResult(their_ref="OTHER", status="in_progress"))
        self.assertEqual(self._card_tracks(card), before,
                         "an id-mismatch conflict moved the card")
        with self.assertRaises(ValueError):
            record_poll(self.conn, tenant_id=T1, wo_id=wo,
                        result=PollResult(their_ref=ref, status="nope"))
        self.assertEqual(self._card_tracks(card), before,
                         "a refused poll moved the card")
        # **THE TWO BRANCHES THE SAME COMMIT ADDED.** A rider measured
        # this guard covering five of nine exits — and the two it
        # missed were the two its own cure created. `unchanged` is the
        # branch §5.3 calls the NORMAL case; the terminal refusal is
        # the one a Phase-2 poller will hit on every closed row.
        card2, wo2, ref2 = self._linked()
        answer = PollResult(their_ref=ref2, status="in_progress")
        record_poll(self.conn, tenant_id=T1, wo_id=wo2, result=answer)
        tracks = self._card_tracks(card2)
        self.assertEqual(record_poll(self.conn, tenant_id=T1, wo_id=wo2,
                                     result=answer), "unchanged")
        self.assertEqual(self._card_tracks(card2), tracks,
                         "the UNCHANGED branch moved the card")
        close_work_order(self.conn, tenant_id=T1, wo_id=wo2,
                         cause="released",
                         reason="closed by the calling test")
        tracks = self._card_tracks(card2)
        with self.assertRaises(ValueError):
            record_poll(self.conn, tenant_id=T1, wo_id=wo2, result=answer)
        self.assertEqual(self._card_tracks(card2), tracks,
                         "the TERMINAL refusal moved the card")
        # …and the two pre-poll refusals, which return before any read.
        card3 = self._routed_card()
        wo3, _ = draft_work_order(self.conn, tenant_id=T1, card_id=card3,
                                  port=StubbedVendor())
        tracks = self._card_tracks(card3)
        for bad in (PollResult(their_ref="x", status="nope"),
                    PollResult(their_ref="a b", status="in_progress"),
                    PollResult(their_ref="X", status="in_progress")):
            with self.assertRaises(ValueError):
                record_poll(self.conn, tenant_id=T1, wo_id=wo3, result=bad)
            self.assertEqual(self._card_tracks(card3), tracks,
                             f"a refusal on {bad.status!r} moved the card")

    def test_the_OWN_STORE_speaks_the_TRANSLATED_vocabulary(self):
        """**"Each adapter translates" was false of BOTH adapters.**
        `OwnStore.poll` answered with OUR row state, so feeding it to
        `record_poll` raised — and §5.3 says a no-CMMS campus uses this
        store through the *same projection interface, so proof never
        forks*. It forked: a CMMS campus could reach `status_synced`
        and a no-CMMS campus could not."""
        card, wo, ref = self._linked()
        result = OwnStore(self.conn, T1).poll(wo)
        self.assertIn(result.status, FOREIGN_STATUS,
                      f"the own store answered {result.status!r}, which "
                      "no adapter-facing path can read")
        self.assertEqual(result.their_ref, ref)
        self.assertEqual(
            record_poll(self.conn, tenant_id=T1, wo_id=wo, result=result),
            "status_synced")

    def test_an_UNCHANGED_ANSWER_seals_NOTHING(self):
        """§5.3 polls "on per-campus cadence", so an unchanged answer is
        the NORMAL case — and sealing `status_changed` for it would
        write one false change event per interval, forever, into a
        store that forbids repair."""
        card, wo, ref = self._linked()
        answer = PollResult(their_ref=ref, status="in_progress",
                            assignee="seat-doors-access")
        self.assertEqual(record_poll(self.conn, tenant_id=T1, wo_id=wo,
                                     result=answer), "status_synced")
        before = len(self._seals(card))
        for _ in range(3):
            self.assertEqual(record_poll(self.conn, tenant_id=T1, wo_id=wo,
                                         result=answer), "unchanged")
        self.assertEqual(len(self._seals(card)), before,
                         "a cadence sealed a change that did not happen")
        # …and a REAL change still seals.
        self.assertEqual(
            record_poll(self.conn, tenant_id=T1, wo_id=wo,
                        result=PollResult(their_ref=ref,
                                          status="in_progress",
                                          assignee="seat-grounds-night")),
            "status_synced")
        self.assertEqual(len(self._seals(card)), before + 1)

    def test_the_FIVE_POLL_LAWS_NOTHING_HELD(self):
        """**FIVE CURES SHIPPED WITHOUT WITNESSES** and a rider's
        mutants walked through all of them. Each behaved correctly the
        day it landed; none was held. Enforcing a law and witnessing it
        are two acts — this slice has now owed the second one five
        times, and this is the sweep rather than the fifth instance."""
        card, wo, ref = self._linked()
        # ① the foreign status is not echoed into the message a log
        #    will carry, while `pii-lint` is an unwired GATE_CHECK.
        with self.assertRaises(ValueError) as caught:
            record_poll(self.conn, tenant_id=T1, wo_id=wo,
                        result=PollResult(
                            their_ref=ref,
                            status="Rowan said +12015550164 closed it"))
        self.assertNotIn("Rowan", str(caught.exception))
        self.assertNotIn("+12015550164", str(caught.exception))
        self.assertIn("characters", str(caught.exception),
                      "the refusal no longer reports the length, so an "
                      "adapter author has nothing to debug with")
        # ② `_already_recorded` compares the WORK ORDER, not just the
        #    answer. **THE FIXTURE HAS TO MAKE THAT LOAD-BEARING** — my
        #    first version closed the old order by hand, whose seal
        #    carries no `their_status`, so dropping the `wo_id`
        #    comparison changed nothing and the mutant survived. The
        #    old order is closed BY POLL here, so its last seal says
        #    `their_status = 'closed'` and the new order's identical
        #    first answer collides with it.
        record_poll(self.conn, tenant_id=T1, wo_id=wo,
                    result=PollResult(their_ref=ref, status="closed"))
        lit, payload = self._seals(card)[-1]
        self.assertEqual((lit, payload["their_status"]),
                         ("workorder.closed", "closed"))
        # ③ …and that poll-close carries its reason, like every other
        #    close: a close with no reason is a silent vanish.
        self.assertIn("reason", payload)
        wo2, out2 = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                     port=OwnStore(self.conn, T1))
        self.assertIsInstance(out2, Created)
        before = len(self._seals(card))
        self.assertEqual(
            record_poll(self.conn, tenant_id=T1, wo_id=wo2,
                        result=PollResult(their_ref=out2.their_ref,
                                          status="closed")),
            "closed",
            "a NEW work order's first answer was suppressed because "
            "the PREVIOUS one had said the same thing")
        self.assertEqual(len(self._seals(card)), before + 1)
        self.assertEqual(self._wo_row(wo2)[0], "closed")
        # ④ the own store refuses to answer about a row that never
        #    crossed, rather than inventing a foreign record.
        card3 = self._routed_card()
        wo3, _ = draft_work_order(self.conn, tenant_id=T1, card_id=card3,
                                  port=StubbedVendor())
        with self.assertRaises(ValueError):
            OwnStore(self.conn, T1).poll(wo3)
        # ⑤ the uncrossed refusal says WHICH belt fired — the same
        #    two-belt problem cured for the terminal guard and not
        #    swept to its sibling.
        with self.assertRaises(ValueError) as caught:
            record_poll(self.conn, tenant_id=T1, wo_id=wo3,
                        result=PollResult(their_ref="CMMS-1",
                                          status="in_progress"))
        self.assertIn("has not crossed", str(caught.exception))

    def test_TWO_CONCURRENT_POLLS_SEAL_ONE_CHANGE(self):
        """**THE WITNESS WHOSE ABSENCE LET ME WRITE A FALSE PROOF.**

        I claimed `expect=state` and `expect=POLLABLE_STATES` were
        equivalent, because a mutant swapping them survived — and put
        "proved EQUIVALENT" into the permanent ledger. A rider ran the
        race I had only reasoned about: with the source-set form both
        writers succeed, sealing TWO `workorder.status_changed` events
        for ONE change, in a store that forbids repair. **The mutant
        survived because nothing here exercised concurrency, not
        because the forms agree** — and a sabotage that survives is
        evidence about the WITNESS before it is evidence about the code.

        `_move`'s docstring has always promised that "a concurrent
        mover makes this fail loudly rather than write over whatever it
        was doing". This is that promise, measured."""
        card, wo, ref = self._linked()
        answer = PollResult(their_ref=ref, status="in_progress")
        gate = threading.Barrier(2)
        outcomes = []

        def poll():
            with psycopg.connect(db_util.DSN, autocommit=True) as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, "
                                "false)", (T1,))
                gate.wait(timeout=20)
                try:
                    outcomes.append(record_poll(conn, tenant_id=T1,
                                                wo_id=wo, result=answer))
                except ValueError:
                    outcomes.append("refused")

        threads = [threading.Thread(target=poll) for _ in range(2)]
        for th in threads:
            th.start()
        for th in threads:
            th.join(timeout=30)
        sealed = [lit for lit, _ in self._seals(card)
                  if lit == "workorder.status_changed"]
        self.assertEqual(
            len(sealed), 1,
            f"two concurrent polls sealed {len(sealed)} change events "
            "for ONE change — in a store that forbids repair. This is "
            "the harm the cadence suppression cures, arriving by the "
            "other door.")
        # EXACTLY ONE poll effected the change; the loser did NOT write a
        # second time. The loser is honest by EITHER road, and which road
        # is a race the OS scheduler runs, not a property of the code: a
        # true CAS collision refuses LOUDLY ("refused"); a loser the
        # scheduler lets arrive AFTER the winner committed sees the row
        # already carrying its own answer and returns the idempotent
        # "unchanged" — no second seal, the same fact. The old assertion
        # demanded "refused" specifically and so depended on an
        # interleaving nothing guarantees; under the sharded gate's CPU
        # contention the stagger is common and it flaked. The load-bearing
        # invariant is the one above (sealed == 1, no double-write in a
        # store that forbids repair) plus this: never TWO winners — which
        # is the exact mutation this witness exists to catch (a widened CAS
        # letting both write would read ['status_synced','status_synced']
        # here AND sealed == 2 above). This is the bounce-race door's own
        # lesson: pin the fact the record must keep, not the timing.
        self.assertEqual(
            outcomes.count("status_synced"), 1,
            f"outcomes were {outcomes}: exactly one poll must win the "
            "change — two winners is the widened-CAS harm (it would read "
            "['status_synced','status_synced'] here AND seal twice above) "
            "— and the loser is honest whether refused (a true collision) "
            "or unchanged (it arrived after the winner and re-read its "
            "own answer)")

    def test_BOTH_POLL_PATHS_NAME_THE_SAME_ACTOR_and_the_ABSENT_TRACKER(self):
        """**A rider found this cured at one call site of two**, and my
        re-sweep cured the second and still wrote no witness — the
        fifth time in this slice that enforcing a law and witnessing it
        came apart. Both paths now say a system job RECORDED a
        caller-supplied result, and both name the tracker as absent,
        because nothing in this phase polls anything."""
        card, wo, ref = self._linked()
        record_poll(self.conn, tenant_id=T1, wo_id=wo,
                    result=PollResult(their_ref=ref, status="in_progress"))
        card2, wo2, ref2 = self._linked()
        record_poll(self.conn, tenant_id=T1, wo_id=wo2,
                    result=PollResult(their_ref=ref2, status="canceled"))
        seen = []
        for c in (card, card2):
            lit, payload = self._seals(c)[-1]
            seen.append(lit)
            self.assertEqual(payload["_actor"]["ref"],
                             "workorder.record_poll",
                             f"{lit} claims a poll happened; nothing in "
                             "this phase polls anything")
            self.assertIn("absent", payload["tracker"])
        self.assertEqual(seen, ["workorder.status_changed",
                                "workorder.conflict_detected"],
                         "this witness is not covering both paths")

    def test_EVERY_PRE_CROSSING_STATE_CAN_BE_ABANDONED(self):
        """**`pushed` WAS A FOURTH ONE-WAY STREET** — the window
        between `draft_work_order`'s two transactions, which is the
        very crash window `abandon_draft` exists for. Every exit
        refused a row parked there and the lease was held forever.

        The set is checked against migration `0040`'s own
        `work_orders_linked_carries_their_ref` CHECK, which names the
        pre-crossing states: a phrase like "both" was true when it was
        written and false one commit later, so this asks the catalog."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
                "WHERE conname = "
                "'work_orders_a_claimed_crossing_carries_its_id'")
            definition = cur.fetchone()[0]
        for state in ("draft", "pushed", "push_failed"):
            self.assertIn(f"'{state}'", definition,
                          f"{state} is not a pre-crossing state in 0040's "
                          "CHECK, so this test's set has drifted from the "
                          "schema's")
            card = self._routed_card()
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.work_orders (tenant_id, card_id, "
                    "idempotency_key, packet_sha256, state) VALUES "
                    "(%s, %s, %s, 'sha', %s) RETURNING wo_id",
                    (T1, card, f"abandon-{state}", state))
                wo = str(cur.fetchone()[0])
            self.assertIsInstance(
                draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                 port=OwnStore(self.conn, T1)), Refused,
                f"a {state} row did not hold the lease, so this test is "
                "not measuring the trap")
            abandon_draft(self.conn, tenant_id=T1, wo_id=wo,
                          reason=f"parked in {state}")
            self.assertEqual(self._wo_row(wo)[0], "closed")
            _wo2, out2 = draft_work_order(self.conn, tenant_id=T1,
                                          card_id=card,
                                          port=OwnStore(self.conn, T1))
            self.assertIsInstance(out2, Created,
                                  f"a card is still trapped in {state}")

    def test_the_POLL_VOCABULARIES_are_PINNED(self):
        """`FOREIGN_STATUS` could grow silently, and the return values
        were an undeclared fourth vocabulary. Both pinned: a word added
        to either is a reviewed act."""
        self.assertEqual(set(FOREIGN_STATUS),
                         {"in_progress", "closed", "canceled", "merged",
                          "reassigned"})
        self.assertEqual(set(POLL_OUTCOMES),
                         {"status_synced", "closed", "conflict_detected",
                          "unchanged"})
        self.assertEqual(set(POLLABLE_STATES), {"linked", "status_synced"})
        self.assertNotIn("closed", POLLABLE_STATES,
                         "closed is terminal — §5.3 names no arc out")

    def test_a_POLL_syncs_the_PROJECTION_not_an_UNACKNOWLEDGED_card(self):
        """§5.3's poll-to-track, as far as Phase 1 honestly reaches:
        their record wins WORK-ORDER fields, the card owns its own
        tracks. A foreign status moves the projection and ~~must not
        touch `spine.cards`~~ **moves the card's resolve axis by exactly
        one edge, `acknowledged → in_progress` (arc 2, 2026-09-02, the
        test below) — so a card nobody has acknowledged, which is what
        `_routed_card` lands, has no edge to take and stays where it
        is: this is that twin**. §5.4 lets a CMMS `closed` advance the
        resolve track to `work_done` ONLY, and ~~that edge still has no
        caller: a foreign close moves the projection and not the
        card~~ **that edge, too, has no `owner_assigned` source (arc 3,
        2026-09-02): a foreign close over a card nobody acknowledged
        moves the projection and not the card — the twin of the two
        closed witnesses below**."""
        card, wo, ref = self._linked()
        before = self._card_tracks(card)
        self.assertEqual(
            record_poll(self.conn, tenant_id=T1, wo_id=wo,
                        result=PollResult(their_ref=ref,
                                          status="in_progress",
                                          assignee="seat-doors-access")),
            "status_synced")
        state, _, _ = self._wo_row(wo)
        self.assertEqual(state, "status_synced")
        lit, payload = self._seals(card)[-1]
        self.assertEqual(lit, "workorder.status_changed")
        self.assertEqual(payload["their_status"], "in_progress")
        self.assertEqual(self._card_tracks(card), before,
                         "a foreign status moved an UNACKNOWLEDGED card "
                         "— the only edge a status may take is "
                         "acknowledged → in_progress")
        # …and a foreign close closes the PROJECTION, still not THIS card.
        self.assertEqual(
            record_poll(self.conn, tenant_id=T1, wo_id=wo,
                        result=PollResult(their_ref=ref, status="closed")),
            "closed")
        self.assertEqual(self._seals(card)[-1][0], "workorder.closed")
        self.assertEqual(self._card_tracks(card), before)

    def _acknowledged(self, card, seat="seat-locksmith-day"):
        """The owner's own ack through the REAL path (arc 1): the seat
        must exist (validate-at-assign), a dispatcher assigns, the
        assignee acknowledges — `resolve_ack` rides that."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s, %s, %s, "
                "crypt('meridian-sandbox', gen_salt('bf'))) "
                "ON CONFLICT DO NOTHING", (T1, seat, seat))
        aid = assign_card(self.conn, tenant_id=T1, card_id=card,
                          assignee_ref=seat, assigned_by="dispatch.rivera",
                          ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        acknowledge(self.conn, tenant_id=T1, card_id=card,
                    assignment_id=aid,
                    now=NOW + timedelta(minutes=4))

    def test_a_FOREIGN_in_progress_STARTS_the_resolve_track_in_EITHER_ORDER(
            self):
        """§5.9's SECOND resolve transition, `resolve_start`
        (`acknowledged → in_progress`), driven end to end through both
        of its production callers (arc 2 of the back half). Their
        `in_progress`, recorded for an acknowledged card, IS the card's
        `in_progress` — §5.4's `closed → work_done` mechanism, one edge
        earlier. Both orderings, because a work order can be polled
        before the owner acknowledges and the status will not re-fire:

          * ack, THEN status — `record_poll` fires the edge in the same
            transaction as its `workorder.status_changed` seal and
            mints no second literal (`resolve_start` is INTERNAL);
          * status, THEN ack — the poll leaves the unacknowledged card
            alone (the twin), and the owner's ack then carries BOTH
            edges under one lock, sealing only `assign.acknowledged`.

        A merely `linked` work order (crossed, never polled) starts
        nothing on ack: no status was recorded, and inferring one would
        mint a foreign fact."""
        # ── ack, then status ──────────────────────────────────────────
        card, wo, ref = self._linked()
        self._acknowledged(card)
        self.assertEqual(self._card_tracks(card),
                         ("active", "acknowledged", "impact_assessing"),
                         "a crossed-but-unpolled work order must not "
                         "start the track on ack")
        before = [lit for lit, _ in self._seals(card)]
        self.assertEqual(
            record_poll(self.conn, tenant_id=T1, wo_id=wo,
                        result=PollResult(their_ref=ref,
                                          status="in_progress")),
            "status_synced")
        self.assertEqual(self._card_tracks(card),
                         ("active", "in_progress", "impact_assessing"),
                         "their in_progress was recorded for an "
                         "acknowledged card and the resolve axis did not "
                         "follow — §5.9's acknowledged → in_progress is "
                         "the edge this status IS")
        self.assertEqual([lit for lit, _ in self._seals(card)],
                         before + ["workorder.status_changed"],
                         "the axis move must ride the projection's own "
                         "seal, never mint a word beside it")
        # ── status, then ack ──────────────────────────────────────────
        card, wo, ref = self._linked()
        self.assertEqual(
            record_poll(self.conn, tenant_id=T1, wo_id=wo,
                        result=PollResult(their_ref=ref,
                                          status="in_progress")),
            "status_synced")
        self.assertEqual(self._card_tracks(card),
                         ("active", "owner_assigned", "impact_assessing"),
                         "a card nobody has acknowledged has no "
                         "acknowledged → in_progress edge to take")
        self._acknowledged(card)
        self.assertEqual(self._card_tracks(card),
                         ("active", "in_progress", "impact_assessing"),
                         "the status came first and the ack did not "
                         "carry the second edge — the card would sit at "
                         "acknowledged while the work is in hand")
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s AND literal LIKE "
                        "'assign.%%' ORDER BY created_at, staging_seq",
                        (T1, card))
            self.assertEqual([r[0] for r in cur.fetchall()],
                             ["assign.assigned", "assign.acknowledged"],
                             "the ack's second edge must ride the ack's "
                             "own seal, never mint a word beside it")

    def test_a_FOREIGN_closed_FINISHES_the_resolve_track_from_in_progress(
            self):
        """§5.4's named edge, `resolve_work_done` (`in_progress →
        work_done`), driven through its production caller (arc 3 of the
        back half): their `closed`, recorded for a card whose work is in
        hand, IS the card's `work_done` — and nothing past it. The move
        rides the `workorder.closed` seal (INTERNAL: no second literal),
        the projection closes, and the lease releases."""
        card, wo, ref = self._linked()
        self._acknowledged(card)
        record_poll(self.conn, tenant_id=T1, wo_id=wo,
                    result=PollResult(their_ref=ref, status="in_progress"))
        self.assertEqual(self._card_tracks(card),
                         ("active", "in_progress", "impact_assessing"))
        before = [lit for lit, _ in self._seals(card)]
        self.assertEqual(
            record_poll(self.conn, tenant_id=T1, wo_id=wo,
                        result=PollResult(their_ref=ref, status="closed")),
            "closed")
        self.assertEqual(self._card_tracks(card),
                         ("active", "work_done", "impact_assessing"),
                         "their closed was recorded for a card in progress "
                         "and the resolve axis did not follow — §5.4's "
                         "closed → work_done is the edge this status IS")
        self.assertEqual([lit for lit, _ in self._seals(card)],
                         before + ["workorder.closed"],
                         "the axis move must ride the projection's own "
                         "seal, never mint a word beside it")
        self.assertEqual(self._wo_row(wo)[0], "closed")
        wo2, out2 = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                     port=OwnStore(self.conn, T1))
        self.assertIsInstance(out2, Created, "the lease did not release")
        self.assertTrue(self._wo_row(wo2)[2].endswith(":g1"))

    def test_a_FOREIGN_closed_at_acknowledged_WALKS_THROUGH_in_progress(
            self):
        """A fast job: the owner acknowledged, the work order closed
        before any poll saw it start, so no `in_progress` was ever
        recorded and the card still reads `acknowledged`. The close
        walks the track's own edges in sequence — `resolve_start`, then
        `resolve_work_done` — in the one transaction the seal lands in.
        Leaving the card at `acknowledged` under a closed projection
        would be a promise the code does not keep."""
        card, wo, ref = self._linked()
        self._acknowledged(card)
        self.assertEqual(self._card_tracks(card),
                         ("active", "acknowledged", "impact_assessing"))
        before = [lit for lit, _ in self._seals(card)]
        self.assertEqual(
            record_poll(self.conn, tenant_id=T1, wo_id=wo,
                        result=PollResult(their_ref=ref, status="closed")),
            "closed")
        self.assertEqual(self._card_tracks(card),
                         ("active", "work_done", "impact_assessing"),
                         "their closed was recorded for an acknowledged "
                         "card and the track did not walk through "
                         "in_progress to work_done")
        self.assertEqual([lit for lit, _ in self._seals(card)],
                         before + ["workorder.closed"],
                         "two INTERNAL edges must still mint no word: the "
                         "projection's seal and its clock are the record")
        self.assertEqual(self._wo_row(wo)[0], "closed")

    def test_a_FOREIGN_closed_over_an_UNACKNOWLEDGED_card_closes_the_PROJECTION_only(
            self):
        """The twin: nobody acknowledged, so there is no edge to take —
        the projection closes, `workorder.closed` seals, the lease
        releases, and the tuple stays exactly where routing left it."""
        card, wo, ref = self._linked()
        before = self._card_tracks(card)
        self.assertEqual(before[1], "owner_assigned")
        seals_before = [lit for lit, _ in self._seals(card)]
        self.assertEqual(
            record_poll(self.conn, tenant_id=T1, wo_id=wo,
                        result=PollResult(their_ref=ref, status="closed")),
            "closed")
        self.assertEqual(self._card_tracks(card), before,
                         "a foreign close moved a card nobody acknowledged")
        self.assertEqual([lit for lit, _ in self._seals(card)],
                         seals_before + ["workorder.closed"])
        self.assertEqual(self._wo_row(wo)[0], "closed")
        wo2, out2 = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                     port=OwnStore(self.conn, T1))
        self.assertIsInstance(out2, Created, "the lease did not release")
        self.assertTrue(self._wo_row(wo2)[2].endswith(":g1"))

    def _literals(self, card):
        """EVERY seal on the card, in the fold's own order — `_seals`'s
        `workorder.%` filter would hide a word minted in another
        namespace, and the ack path's law is that it mints none."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s "
                        "ORDER BY created_at, staging_seq", (T1, card))
            return [r[0] for r in cur.fetchall()]

    def _wo_close_row(self, wo):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, abandoned FROM spine.work_orders "
                        "WHERE tenant_id = %s AND wo_id = %s", (T1, wo))
            return cur.fetchone()

    def test_THEIR_close_BEFORE_the_ack_is_WALKED_by_the_ack(self):
        """Arc 3's residue (its door, 2026-09-02), cured — arc 3b. Their
        `closed` recorded BEFORE the owner acknowledges leaves the
        unacknowledged card alone (the twin above, rightly), and a
        closed projection refuses every later poll — so nothing would
        ever re-fire, and HEAD left the card at `('active',
        'acknowledged')` under a closed projection forever. The owner's
        ack now carries the walk `record_poll` could not: `resolve_ack`,
        then `resolve_start`, then `resolve_work_done`, one transaction,
        one lock, and the ack's own two seals are the whole record."""
        card, wo, ref = self._linked()
        self.assertEqual(
            record_poll(self.conn, tenant_id=T1, wo_id=wo,
                        result=PollResult(their_ref=ref, status="closed")),
            "closed")
        self.assertEqual(self._card_tracks(card),
                         ("active", "owner_assigned", "impact_assessing"))
        self.assertEqual(self._wo_close_row(wo), ("closed", False))
        before = self._literals(card)
        self._acknowledged(card)
        self.assertEqual(self._card_tracks(card),
                         ("active", "work_done", "impact_assessing"),
                         "their close was recorded before the ack and the "
                         "ack did not walk the track — the card sits at "
                         "acknowledged under a closed projection, and no "
                         "later event re-fires")
        self.assertEqual(self._literals(card),
                         before + ["assign.assigned", "assign.acknowledged"],
                         "two INTERNAL edges rode the ack: nothing but the "
                         "ack's own seals may land")

    def test_OUR_OWN_close_BEFORE_the_ack_walks_NOTHING_the_F008_guard(self):
        """The twin that guards the fork. `close_work_order` — our own
        untyped `system_job` lease release — leaves a row that reads
        EXACTLY as the foreign twin's, `('closed', false)` (0042's
        `abandoned` marks only a never-crossed release); only the
        seal's actor tells them apart, `workorder.close` against
        `workorder.record_poll`. A walk keyed on the row would take
        F-008's option (A) silently, without the typed cause the
        founder has not ruled on. So the ack fires `resolve_ack` and
        stops: the tuple stays `acknowledged`, the fork stays his.

        **AMENDED 2026-09-24 — HE RULED IT, F-008 (A) (2026-09-02).** The
        close is typed now, and this twin's is `released` — *"a plain
        lease release still walks nothing"*, the ruling's own words — so
        the guard stands, read off the seal's CAUSE beside its actor. The
        `done` twin below is the one that walks."""
        card, wo, _ref = self._linked()
        close_work_order(self.conn, tenant_id=T1, wo_id=wo,
                         cause="released",
                         reason="the campus CMMS went quiet")
        self.assertEqual(self._wo_close_row(wo), ("closed", False),
                         "the row must read exactly as the foreign twin's, "
                         "or this witness guards nothing")
        before = self._literals(card)
        self._acknowledged(card)
        self.assertEqual(self._card_tracks(card),
                         ("active", "acknowledged", "impact_assessing"),
                         "our own RELEASED close walked the track — F-008 "
                         "(A) says a lease release walks nothing")
        self.assertEqual(self._literals(card),
                         before + ["assign.assigned", "assign.acknowledged"])

    def test_OUR_OWN_DONE_close_BEFORE_the_ack_is_WALKED_by_the_ack(self):
        """F-008 (A)'s half of arc 3b — *"exactly as their record's close
        does"* includes the close that lands before anybody said "I have
        it". A `done` close at `owner_assigned` closes the projection and
        leaves the tuple alone (nobody acknowledged: the foreign twin's
        rule); the owner's ack then walks `resolve_ack`, `resolve_start`,
        `resolve_work_done`, and the ack's own two seals are the whole
        record. Without this, the card sits at `acknowledged` under a
        closed projection forever — arc 3b's defect, one cause over."""
        card, wo, _ref = self._linked()
        close_work_order(self.conn, tenant_id=T1, wo_id=wo, cause="done")
        self.assertEqual(self._card_tracks(card)[:2],
                         ("active", "owner_assigned"),
                         "a done close moved a card nobody acknowledged")
        self.assertEqual(self._wo_close_row(wo), ("closed", False))
        before = self._literals(card)
        self._acknowledged(card)
        self.assertEqual(self._card_tracks(card)[:2], ("active", "work_done"),
                         "our done close came before the ack and the ack "
                         "did not walk the track — no later event re-fires")
        self.assertEqual(self._literals(card),
                         before + ["assign.assigned", "assign.acknowledged"],
                         "the INTERNAL edges rode the ack: nothing but the "
                         "ack's own seals may land")

    def test_an_OWN_close_with_a_DONE_cause_walks_resolve_work_done_and_a_RELEASE_walks_nothing(
            self):
        """F-008 (A), ruled 2026-09-02: *"our own close finishes the work,
        with a typed cause"*. A `done` close on an acknowledged card walks
        the track's own edges — `resolve_start`, then `resolve_work_done` —
        in the transaction its `workorder.closed {cause}` seal lands in,
        the one walk their close takes too (`_walk_to_work_done`). Both
        edges are INTERNAL, so that seal is the whole record, and no
        `verification.*` word lands (witness 3's law: `work_done` is where a
        close stops). `released` and `cancelled` close the projection and
        leave the tuple exactly where it stood. A machine close keeps the
        store's own actor; a cause outside the set moves nothing."""
        # ── done, on an acknowledged card: the walk-through ──────────
        card, wo, _ref = self._linked()
        self._acknowledged(card)
        self.assertEqual(self._card_tracks(card)[:2],
                         ("active", "acknowledged"))
        before = self._literals(card)
        close_work_order(self.conn, tenant_id=T1, wo_id=wo, cause="done",
                         reason="the opener cycles on power and by hand")
        self.assertEqual(self._card_tracks(card)[:2], ("active", "work_done"),
                         "a done close on an acknowledged card did not walk "
                         "the track — option (B) built under an (A) ruling")
        self.assertEqual(self._literals(card), before + ["workorder.closed"],
                         "the walk must ride the close's own seal and mint "
                         "no word beside it")
        self.assertEqual(
            [lit for lit in self._literals(card)
             if lit.startswith("verification.")], [],
            "a close sealed a verification word — paperwork minted what "
            "only a class may")
        lit, payload = self._seals(card)[-1]
        self.assertEqual(
            (lit, payload["cause"], payload["_actor"]),
            ("workorder.closed", "done",
             {"type": "system_job", "ref": "workorder.close"}),
            "the seal does not carry its cause, or the machine close lost "
            "the store's own actor")
        self.assertEqual(self._wo_close_row(wo), ("closed", False))
        # ── released and cancelled: the projection closes, the track stands
        for cause in ("released", "cancelled"):
            card, wo, _ref = self._linked()
            self._acknowledged(card)
            tracks = self._card_tracks(card)
            before = self._literals(card)
            close_work_order(self.conn, tenant_id=T1, wo_id=wo, cause=cause,
                             reason="the campus CMMS went quiet")
            self.assertEqual(self._card_tracks(card), tracks,
                             f"a {cause} close walked the track")
            self.assertEqual(self._literals(card),
                             before + ["workorder.closed"])
            self.assertEqual(self._seals(card)[-1][1]["cause"], cause)
            self.assertEqual(self._wo_close_row(wo), ("closed", False))
        # ── a cause outside the set: refused, and nothing moves ──────
        card, wo, _ref = self._linked()
        before = self._literals(card)
        for bad in ("finished", "Done", "", None):
            with self.assertRaises(ValueError) as caught:
                close_work_order(self.conn, tenant_id=T1, wo_id=wo,
                                 cause=bad)
            self.assertIn("typed causes", str(caught.exception))
        self.assertEqual(self._wo_row(wo)[0], "linked",
                         "a refused cause moved the projection")
        self.assertEqual(self._literals(card), before,
                         "a refused cause sealed something")

    def test_a_MACHINE_DONE_seals_system_job_and_the_VERIFIED_PROOF_says_NO_HUMAN_asserted_it(
            self):
        """**RULING 115 (2026-09-25), "MACHINE-`done` STAYS":** *"A
        `system_job` may assert `work_done` with itself named as the actor;
        the proof records that no human asserted it."* Its two clauses,
        witnessed as one unit, on a campus of its own: the export carries
        the tenant's WHOLE chain, so the campus holds only this witness's
        three cards, each anchored.

        The ways it can fail, written before the code:
          F1. the machine's `done` seals a human, or no actor at all (the
              fold would then name `unattributed`): clause one, read back
              from the SEALED row by SQL, not from staging;
          F2. the proof is silent: the bundle's close carries an actor type
              a reader must interpret, and no statement that no human
              asserted the completion. Clause two, read from the bundle a
              stranger verifies GREEN with the published CLI in its own
              process, the CA and the head pinned;
          F3. the statement rides a HUMAN's close too, so the proof says
              "no human" over a named human's `done`. Witnessed on the
              console's own close (`test_console_dispatch`'s CLOSE route
              test), whose seal still names the session's human, and here
              as F5's second reading;
          F4. the machine's `done` moves nothing, so "asserts `work_done`"
              is a word with no act behind it: the card's tuple;
          F5. (door 4610's A3) the key's meaning is written nowhere a
              stranger reads, and its ABSENCE has two meanings: a human's
              close, and THEIR close relayed by `record_poll` (a
              `system_job` that also walks the card to `work_done`). The
              published spec (`verifier/EXPORT_FORMAT.md`, *Reading a
              completion*) carries the three readings as a table, and
              each close in the verified bundle (the machine's, a human's,
              a relayed one) must read exactly as its row says.

        **THE ENTRY IS THE STORE, and that is the ceiling.** No production
        caller closes without an `actor_ref` today (the console always
        passes its session's human), so this drives
        `close_work_order` itself; the day an organ asserts a machine
        `done`, the witness moves to that organ's entry."""
        tenant, seat = MACHINE_DONE_TENANT, "seat-locksmith-day"
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'machine-done', 'Machine Done "
                "College', true)", (tenant,))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s, %s, %s, "
                "crypt('meridian-sandbox', gen_salt('bf')))",
                (tenant, seat, seat))

        def acknowledged():
            """A card its owner has acknowledged, with a `linked` work order
            in our own store: the tuple every close below departs from."""
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base, resolve, "
                    "protect) VALUES (%s, 'active', 'owner_assigned', "
                    "'impact_assessing') RETURNING card_id", (tenant,))
                card = str(cur.fetchone()[0])
            wo, out = draft_work_order(conn, tenant_id=tenant, card_id=card,
                                       port=OwnStore(conn, tenant))
            self.assertIsInstance(out, Created)
            aid = assign_card(conn, tenant_id=tenant, card_id=card,
                              assignee_ref=seat, assigned_by="dispatch.rivera",
                              ack_deadline=NOW + timedelta(minutes=30),
                              now=NOW)
            acknowledge(conn, tenant_id=tenant, card_id=card,
                        assignment_id=aid,
                        now=NOW + timedelta(minutes=4))
            return card, wo, out.their_ref

        # ── the machine's done: the store's own close, no actor_ref ──
        card, wo, _ = acknowledged()
        close_work_order(conn, tenant_id=tenant, wo_id=wo, cause="done")
        # ── F5's two absences: a human's close, and THEIR close relayed ──
        human_card, wo, _ = acknowledged()
        close_work_order(conn, tenant_id=tenant, wo_id=wo, cause="done",
                         actor_ref=seat)
        relayed_card, wo, ref = acknowledged()
        record_poll(conn, tenant_id=tenant, wo_id=wo,
                    result=PollResult(their_ref=ref, status="closed"))
        fold_staging(conn, tenant_id=tenant)
        with conn.cursor() as cur:
            cur.execute("SELECT base, resolve FROM spine.cards WHERE "
                        "tenant_id = %s AND card_id = %s", (tenant, card))
            self.assertEqual(cur.fetchone(), ("active", "work_done"),
                             "F4: the machine's done did not walk the card "
                             "to work_done")
            # ── clause one: the SEALED row names the machine, no human ──
            cur.execute(
                "SELECT actor_type, actor_ref, payload->>'cause' "
                "FROM spine.events WHERE tenant_id = %s AND card_id = %s "
                "AND literal = 'workorder.closed'", (tenant, card))
            self.assertEqual(
                cur.fetchall(), [("system_job", "workorder.close", "done")],
                "F1: the machine's done is not sealed with the machine "
                "named as its actor (ruling 115, clause one)")
            cur.execute("SELECT head_seq, head_hash FROM spine.chain_state "
                        "WHERE tenant_id = %s", (tenant,))
            head_seq, head_hash = cur.fetchone()
        # ── clause two: the proof a stranger verifies says no human ──
        d = tempfile.mkdtemp(prefix="libration-machine-done-")
        self.addCleanup(shutil.rmtree, d, True)
        _generate_local_tsa(d)
        for anchored in (card, human_card, relayed_card):
            checkpoint_card(conn, tenant_id=tenant, card_id=anchored,
                            sign=local_tsa_signer(d))
        path = os.path.join(d, "proof.json")
        write_export(path, export_card(conn, tenant_id=tenant, card_id=card))
        stranger = subprocess.run(
            [sys.executable, VERIFIER, path, "--ca",
             os.path.join(d, "ca.crt"),
             "--head", f"{head_seq}:{bytes(head_hash).hex()}"],
            capture_output=True, text=True, timeout=600)
        self.assertEqual(stranger.returncode, 0,
                         stranger.stdout + stranger.stderr)
        self.assertTrue(stranger.stdout.startswith("GREEN:"), stranger.stdout)
        self.assertIn("head pinned and reached", stranger.stdout)
        with open(path, encoding="utf-8") as f:
            events = json.load(f)["events"]
        closes = {c: [(e["actor_type"], e["actor_ref"],
                       e["payload"].get("cause"),
                       e["payload"].get("human_asserted", "absent"))
                      for e in events
                      if e["card_id"] == c
                      and e["literal"] == "workorder.closed"]
                  for c in (card, human_card, relayed_card)}
        self.assertEqual(
            closes[card], [("system_job", "workorder.close", "done", False)],
            "F2: the verified proof does not record that no human asserted "
            "the completion (ruling 115, clause two)")
        # ── F5: the spec a stranger reads, row by row, against the bundle ─
        spec = (pathlib.Path(VERIFIER).parent / "EXPORT_FORMAT.md").read_text(
            encoding="utf-8")
        section = spec.partition(
            "\n## Added 2026-09-26 — Reading a completion")[2].split(
                "\n## ", 1)[0]
        readings = [tuple(cell.strip()
                          for cell in line.strip("| ").split("|")[:3])
                    for line in section.splitlines()
                    if line.startswith("| `")][1:]
        self.assertEqual(len(readings), 3,
                         "F5: the published spec does not carry ruling "
                         "115's three readings of a close")

        def read(c):
            (actor_type, actor_ref, _cause, key), = closes[c]
            return (f"`{actor_type}`",
                    ("the person's handle" if actor_type == "human"
                     else f"`{actor_ref}`"),
                    "`false`" if key is False else key)
        self.assertEqual(read(card), readings[0],
                         "F5: the machine's close does not read as the spec "
                         "says a machine's done reads")
        self.assertEqual(read(human_card), readings[1],
                         "F5: a human's close does not read as the spec "
                         "says a named person's done reads")
        self.assertEqual(read(relayed_card), readings[2],
                         "F5: THEIR close, relayed, does not read as the "
                         "spec says a relayed close reads")

    def test_an_ABANDONED_release_BEFORE_the_ack_walks_NOTHING(self):
        """The third twin: a release that never crossed (0042,
        `abandoned = true`) is nobody's record of finished work. The
        ack fires `resolve_ack` and stops."""
        card = self._routed_card()
        wo, _ = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                                 port=StubbedVendor())
        abandon_draft(self.conn, tenant_id=T1, wo_id=wo,
                      reason="duplicate of an existing campus ticket")
        self.assertEqual(self._wo_close_row(wo), ("closed", True))
        before = self._literals(card)
        self._acknowledged(card)
        self.assertEqual(self._card_tracks(card),
                         ("active", "acknowledged", "impact_assessing"),
                         "an abandoned release walked the track")
        self.assertEqual(self._literals(card),
                         before + ["assign.assigned", "assign.acknowledged"])

    def test_DIVERGENCE_seals_a_conflict_and_syncs_NOTHING(self):
        """§5.3: canceled/merged/reassigned "raises an operator task,
        sealed as `workorder.conflict_detected`". Divergence is not a
        status to adopt — "their record wins" is a rule about FIELDS,
        not a licence for a foreign system to decide that a card nobody
        is working on is finished. All three named cases, and the
        projection stands where it was in each."""
        # **THE LITERAL THREE, NOT THE CONSTANT.** My first version
        # looped `DIVERGENT_STATUS` — so emptying that tuple made the
        # loop body never run and the whole witness passed vacuously,
        # which my own sabotage proved. A test that iterates the very
        # constant it guards measures nothing about it. These are
        # §5.3's own words; the constant is checked against them
        # separately.
        for status in ("canceled", "merged", "reassigned"):
            card, wo, ref = self._linked()
            self.assertEqual(
                record_poll(self.conn, tenant_id=T1, wo_id=wo,
                            result=PollResult(their_ref=ref,
                                              status=status)),
                "conflict_detected", f"{status} was adopted as a status")
            state, _, _ = self._wo_row(wo)
            self.assertEqual(state, "linked",
                             f"the projection SYNCED on {status}")
            lit, payload = self._seals(card)[-1]
            self.assertEqual(lit, "workorder.conflict_detected")
            self.assertIn(status, payload["reason"])
            self.assertEqual(payload["operator_task_surface"],
                             "absent (AC-7)",
                             "the conflict is sealed and the record "
                             "does not say the operator cannot see it")

    def test_a_POLL_ANSWERING_FOR_ANOTHER_ID_is_a_CONFLICT(self):
        """The sharpest divergence: the join object and the record of
        record disagree about WHICH foreign row this is. Adopting that
        status would attach a card to someone else's work order."""
        card, wo, _ref = self._linked()
        self.assertEqual(
            record_poll(self.conn, tenant_id=T1, wo_id=wo,
                        result=PollResult(their_ref="SOMEONE-ELSES",
                                          status="in_progress")),
            "conflict_detected")
        lit, payload = self._seals(card)[-1]
        self.assertEqual(lit, "workorder.conflict_detected")
        self.assertIn("different work-order id", payload["reason"])
        self.assertEqual(self._wo_row(wo)[0], "linked",
                         "the projection SYNCED on an id mismatch")

    def test_a_POLL_REFUSES_an_UNTRANSLATED_STATUS_and_an_UNCROSSED_ROW(self):
        """Two-sided honesty. The status vocabulary is OURS and each
        adapter translates its vendor's words into it — so a word we
        cannot read is one we must not act on. And a row that never
        crossed has no foreign record to poll; treating one as polled
        would invent a crossing."""
        card, wo, ref = self._linked()
        with self.assertRaises(ValueError):
            record_poll(self.conn, tenant_id=T1, wo_id=wo,
                        result=PollResult(their_ref=ref,
                                          status="Werk Afgerond"))
        uncrossed = self._routed_card()
        wo2, _ = draft_work_order(self.conn, tenant_id=T1,
                                  card_id=uncrossed, port=StubbedVendor())
        with self.assertRaises(ValueError):
            record_poll(self.conn, tenant_id=T1, wo_id=wo2,
                        result=PollResult(their_ref="X",
                                          status="in_progress"))
        self.assertEqual(len(self._seals(card)), 3,
                         "a refused poll sealed something")
        # …and the OTHER refusal, whose guard sits AFTER a DB read —
        # the half a door found unproven.
        self.assertEqual(
            [lit for lit, _ in self._seals(uncrossed)],
            ["workorder.drafted", "workorder.sync_degraded"],
            "the uncrossed-row refusal sealed something")

    def test_EVERY_DIVERGENT_STATUS_is_IN_the_translated_vocabulary(self):
        """A divergence the vocabulary cannot express is a divergence
        the poll path refuses before it can seal a conflict — so the
        two sets must agree. **The first assertion is a hand-typed
        literal ON PURPOSE** — §5.3 names these three words, and a
        constant checked against itself checks nothing; the sentence
        used to claim it was derived, which was false in its own
        direction."""
        self.assertEqual(
            set(DIVERGENT_STATUS), {"canceled", "merged", "reassigned"},
            "the divergent set is not §5.3's three named cases — "
            "'canceled/merged/reassigned WOs' is the sentence, and "
            "emptying this tuple is how a divergence becomes a silent "
            "sync")
        self.assertTrue(set(DIVERGENT_STATUS) <= set(FOREIGN_STATUS))
        self.assertEqual(len(set(FOREIGN_STATUS)), len(FOREIGN_STATUS))

    def test_the_conflict_matrix_says_THEIRS_for_WO_fields_and_CARD_for_ours(self):
        """§5.3's ownership law as data, both directions — and the
        card's three tracks must never be theirs, because a CMMS
        `closed` may advance resolve to `work_done` ONLY (§5.4), never
        to verified."""
        for wo_field in ("status", "assignee", "close", "cancel"):
            self.assertEqual(CONFLICT_MATRIX[wo_field], "theirs")
        for card_field in ("impact", "notification", "verification"):
            self.assertEqual(CONFLICT_MATRIX[card_field], "card")

    def test_the_stub_has_NOTHING_to_poll(self):
        """Polling a stub that fabricated statuses would be sync
        theatre — the refusal is loud."""
        with self.assertRaises(ValueError):
            StubbedVendor().poll("any-ref")

    def test_the_idempotency_key_is_content_free(self):
        """Derived from (tenant, card, contract version) and nothing
        else: recomposing the packet — even a DIFFERENT packet — must
        not mint a second correlation key."""
        a = idempotency_key(T1, "11111111-0000-4000-8000-000000000001")
        b = idempotency_key(T1, "11111111-0000-4000-8000-000000000001")
        self.assertEqual(a, b)
        # A real timestamp: 0043's law says `received_at` is a
        # timestamp, and this fixture used to say "t".
        stamp = "2026-08-04T04:00:00Z"
        p1 = RedactedPacketView(card_id="c", locations=("x",),
                                priority="normal", received_at=stamp,
                                report_count=1, graph_release="g",
                                elevated=False)
        p2 = RedactedPacketView(card_id="c", locations=("x", "y"),
                                priority="normal", received_at=stamp,
                                report_count=2, graph_release="g",
                                elevated=False)
        self.assertNotEqual(packet_sha256(p1), packet_sha256(p2))
        self.assertNotIn(packet_sha256(p1), a,
                         "packet bytes leaked into the correlation key")

    # ═══ THE SECOND VACUOUS-WITNESS SWEEP (2026-08-14) ════════════════════
    # 32 hunts against this family, 30 RED. The two that came back GREEN are
    # both LENGTH: the belt's `{1,64}` and the stamp law's `len(value) != 20
    # or not value.endswith("Z")`. Every witness here drove the CHARACTER
    # axis of both laws and neither drove the axis the number is on.

    def test_the_TWO_HALVES_OF_THE_LAW_AGREE_ON_ITS_LENGTH_BOUND(self):
        """**`{1,64}` had no witness.** `test_the_TWO_HALVES_OF_THE_LAW_
        ADMIT_THE_SAME_CHARACTERS` refereed every copy of this law on the
        CHARACTER axis — it even reads the patterns out of the catalog so
        no copy is unrefereed — and its catalog query greps for the
        literal `{1,64}`, so widening the PYTHON half to `{1,640}` left it
        finding the same four SQL copies and comparing the same
        three-character candidates. The sweep widened the bound and the
        whole module stayed GREEN.

        WHAT IT COSTS is the defect that sibling exists to prevent, on the
        axis it does not cover: the Python belt would admit a 65-character
        "identifier" that `spine.releases`, `spine.graph_nodes` and the
        two other CHECKs REFUSE — so `compose_packet` builds a packet, the
        port accepts it, and the act dies at the seal boundary on a
        constraint violation instead of at the door with the law's own
        sentence. A 640-character token in an identifier position is
        prose, which is precisely what the belt is for.

        RED-first (2026-08-14): with `{1,64}` widened to `{1,640}` the
        65-character candidate below is admitted by Python and refused by
        the registry, and this fails on the disagreement.
        """
        at_bound = "a" * 64
        over_bound = "a" * 65
        self.assertTrue(is_name_shaped(at_bound),
                        "the belt refuses a name AT the bound — a floor "
                        "that excludes its own boundary is not the law "
                        "0045 states")
        self.assertFalse(is_name_shaped(over_bound),
                         "the belt admits a 65-character identifier: the "
                         "Python half no longer states the same law as "
                         "the four SQL CHECKs")
        # AND THE REGISTRY'S OWN ANSWER, by attempting the act — the
        # sibling's discipline, on the length axis. `spine.releases` is
        # INSERT-only at rest, so what it admits it keeps.
        for candidate, expected in ((at_bound, True), (over_bound, False)):
            postgres_admits = True
            try:
                with self.conn.transaction():
                    with self.conn.cursor() as cur:
                        cur.execute(
                            "INSERT INTO spine.releases (release_id, kind, "
                            "ratified_by, ratified_at, note) VALUES "
                            "(%s,'graph','probe','2026-08-04',"
                            "'length-axis law witness')", (candidate,))
                        raise _RollbackProbe
            except _RollbackProbe:
                pass
            except psycopg.errors.CheckViolation:
                postgres_admits = False
            self.assertEqual(
                postgres_admits, expected,
                f"the registry disagrees with the law at length "
                f"{len(candidate)} — the fixture, not the belt, is what "
                "this witness would be measuring")
            self.assertEqual(
                is_name_shaped(candidate), postgres_admits,
                f"the two halves disagree at length {len(candidate)}: "
                f"python={is_name_shaped(candidate)}, "
                f"registry={postgres_admits}. One law stated six times "
                "must be stated identically six times — including its "
                "number.")

    def test_the_STAMP_LAW_refuses_a_LOWERCASE_z(self):
        """**`len(value) != 20 or not value.endswith("Z")` had no
        witness**, and the two legs are not equal: the sweep measured
        which of them the parse below already covers.

        `datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")` compiles its
        literals CASE-INSENSITIVELY, so `2026-08-06T14:00:00z` parses
        cleanly — measured, not assumed. It is refused by
        `value.endswith("Z")` and by nothing else in this function. The
        LENGTH half is a different matter and is stated honestly in the
        annotation on `test_the_STAMP_LAW_refuses_what_a_NAME_LAW_would_
        ADMIT` below: with that format string every value the parse
        accepts is exactly twenty characters, so `len(value) != 20` is
        subsumed by the parse and no input can distinguish them. It is
        kept — it is the cheap reject in front of an exception — but it
        is a comment about cost, not a law, and this witness does not
        pretend otherwise.

        WHAT THE `Z` LEG COSTS: `_is_stamp`'s own docstring says the shape
        is *"the exact shape the composer emits"*. `store.compose_packet`
        emits `to_char(... 'YYYY-MM-DD"T"HH24:MI:SS"Z"')` — an uppercase
        Z, always. A packet crossing a vendor wire with a rendering the
        composer cannot produce is a packet the contract does not
        describe, on the one field a Phase-2 tracker parses as a clock.

        RED-first (2026-08-14): with the line replaced by `if False:` the
        lowercase-z assertion below fails while every other case in this
        module stays green.
        """
        ok = dict(card_id="c", locations=("asset-opener-aspen-w",),
                  priority="normal", received_at="2026-08-04T04:00:00Z",
                  report_count=1, graph_release="g/v0", elevated=False)
        # THE DISCRIMINATING CASE, in this module's own sense: the name
        # law admits it AND the parse admits it, so only the `Z` leg can
        # refuse it. Both halves are asserted rather than assumed.
        lower_z = "2026-08-04T04:00:00z"
        self.assertTrue(is_name_shaped(lower_z),
                        "the name law already refuses it, so it "
                        "discriminates nothing about the stamp law")
        self.assertEqual(
            datetime.strptime(lower_z, "%Y-%m-%dT%H:%M:%SZ"),
            datetime(2026, 8, 4, 4, 0, 0),
            "the parse refuses it too, so this witness would pass on the "
            "parse and prove nothing about the `Z` leg")
        with self.assertRaises(ValueError) as caught:
            RedactedPacketView(**{**ok, "received_at": lower_z})
        self.assertIn("received_at", str(caught.exception),
                      "a rendering the composer cannot produce crossed "
                      "the wire as a clock")
        # POSITIVE CONTROL: the uppercase form — the one `compose_packet`
        # emits — is admitted, so the refusal above is about the case and
        # not a predicate that refuses everything.
        self.assertEqual(RedactedPacketView(**ok).received_at,
                         "2026-08-04T04:00:00Z",
                         "the composer's own rendering is refused")

    # ── ORGAN 9 (2026-09-24): the beat drafts; ruling 75 withholds ──────
    def _organ(self):
        from packages.spine.worker import _draft_work_orders
        return _draft_work_orders(self.conn, tenant_id=T1)

    def test_the_BEAT_WITHHOLDS_an_ELEVATED_card_a_human_placed(self):
        """**Founder ruling 75 (2026-09-24): the work-order organ withholds
        every elevated card and counts it.** On the machine path an
        elevated card never reaches `active` (`route_card` refuses it into
        `routing_exception`); a named human's override places it at
        `(active, owner_assigned)`, and there the organ drafts NOTHING —
        no cadence value and no shield-officer seat exist for §5.0(iii)'s
        timing rule — and says so in the beat's record, every beat."""
        card = self._routed_card(shield="elevated",
                                 content="my supervisor at +12015550177 did it")
        self.assertEqual(self._card_tracks(card)[0], "routing_exception")
        override(self.conn, tenant_id=T1, card_id=card,
                 owner_ref="seat-locksmith-day", actor_ref="dispatch.rivera",
                 reason="placed by the shield officer's own hand")
        self.assertEqual(self._card_tracks(card)[:2],
                         ("active", "owner_assigned"))
        out = self._organ()
        self.assertEqual(out["elevated_withheld"], 1, out)
        self.assertEqual(out["failures"], [])
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.work_orders WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            self.assertEqual(cur.fetchone()[0], 0,
                             "the organ drafted for an elevated card")
        self.assertEqual(self._seals(card), [],
                         "a workorder.* seal for a withheld card")
        # withheld on EVERY beat, never eventually drafted — the count is
        # not a queue the card can fall out of
        self.assertEqual(self._organ()["elevated_withheld"], 1)

    def test_a_STRANDED_pre_crossing_row_is_COUNTED_and_never_REDRAFTED(self):
        """A crash between the store's own transactions leaves a row at
        `draft` holding 0040's lease. The organ's pre-filter mirrors the
        lease (`state <> 'closed'`), so the next beat neither re-drafts nor
        errors; it COUNTS the row as `stranded` so the beat log shows it,
        and the exit stays `abandon_draft` by a named human."""
        card = self._routed_card()

        class _Dies:
            def create(self, request):
                raise RuntimeError("the process died between transactions")

        with self.assertRaises(RuntimeError):
            draft_work_order(self.conn, tenant_id=T1, card_id=card,
                             port=_Dies())
        out = self._organ()
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.work_orders WHERE "
                        "tenant_id = %s AND state IN ('draft', 'pushed')",
                        (T1,))
            self.assertEqual(out["stranded"], cur.fetchone()[0],
                             "the count is not the pre-crossing rows")
        self.assertGreaterEqual(out["stranded"], 1)
        self.assertNotIn(card, [f["card_id"] for f in out["failures"]],
                         f"the organ ERRORED on a stranded card: {out}")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.work_orders WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            self.assertEqual(cur.fetchall(), [("draft",)],
                             "the stranded row was re-drafted or moved")
        self.assertEqual([lit for lit, _ in self._seals(card)],
                         ["workorder.drafted"])

    # ── DOOR 4426 (2026-09-24): the organ's WINDOW, driven, not read ────
    @contextlib.contextmanager
    def _rolled_back(self):
        """Each witness below moves cards to the HEAD of the shared campus's
        line, and `T1` is the whole class's — so it runs inside one
        transaction the `_RollbackProbe` abandons, and no other test
        inherits a card, a report, a work order or a seal from it."""
        try:
            with self.conn.transaction():
                yield
                raise _RollbackProbe
        except _RollbackProbe:
            pass

    def _first_in_line(self, cards):
        """Make `cards` the campus's OLDEST, in the order given: the organ's
        window is oldest-first over ALL of `T1`, so a witness about the
        window must stand at its head. (Inside one transaction `now()` is
        one instant, so the column's DEFAULT would tie every card.)"""
        with self.conn.cursor() as cur:
            cur.execute("SELECT min(created_at) FROM spine.cards WHERE "
                        "tenant_id = %s", (T1,))
            head = cur.fetchone()[0]
            for back, card in enumerate(reversed(cards), start=1):
                cur.execute("UPDATE spine.cards SET created_at = %s WHERE "
                            "tenant_id = %s AND card_id = %s",
                            (head - timedelta(minutes=back), T1, card))

    def _wo_states(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.work_orders WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            return [s for (s,) in cur.fetchall()]

    def test_ELEVEN_WITHHELD_cards_never_STARVE_a_younger_PLAIN_one(self):
        """A4(b), the set-read exclusion's own reason. One more elevated
        card than the window holds, every one OLDER than one plain card:
        judged per card alone (the belt), the ten oldest would hold all ten
        slots on every beat and the plain card would never be reached.
        Excluded in the SQL, it is drafted on the SAME call — and the count
        covers all eleven, though the window holds ten."""
        from packages.spine.worker import CARDS_PER_BEAT
        with self._rolled_back():
            before = self._organ()["elevated_withheld"]
            withheld = []
            for _ in range(CARDS_PER_BEAT + 1):
                card = self._routed_card(shield="elevated")
                override(self.conn, tenant_id=T1, card_id=card,
                         owner_ref="seat-locksmith-day",
                         actor_ref="dispatch.rivera",
                         reason="placed by the shield officer's own hand")
                withheld.append(card)
            plain = self._routed_card()
            self._first_in_line(withheld + [plain])
            out = self._organ()
            self.assertEqual(self._wo_states(plain), ["linked"],
                             f"the plain card was STARVED by withheld "
                             f"cards older than it: {out}")
            self.assertEqual(out["elevated_withheld"],
                             before + CARDS_PER_BEAT + 1, out)
            self.assertEqual([self._wo_states(c) for c in withheld],
                             [[]] * len(withheld),
                             "the organ drafted for an elevated card")

    def test_ONE_ELEVATED_report_among_SEVERAL_withholds_the_card(self):
        """A4(c): a card's shield is `bool_or` over ALL its reports (0016's
        mixed-scope law), so ONE elevated report, inserted between two
        plain ones, withholds the card. Routed while its one report was
        plain, it stands at `(active, owner_assigned)` at the head of the
        window when the organ runs."""
        with self._rolled_back():
            before = self._organ()["elevated_withheld"]
            card = self._routed_card()
            with self.conn.cursor() as cur:
                for shield in ("elevated", "default"):
                    cur.execute(
                        "INSERT INTO spine.reports (tenant_id, card_id, "
                        "source_channel, reporter_ref, verification_tier, "
                        "shield_level, content_text, provenance, "
                        "intake_priority) VALUES (%s, %s, 'member_web', "
                        "'rowan.second@example.edu', 'unverified', %s, "
                        "'the west door is propped again', '{}', 'normal')",
                        (T1, card, shield))
            self._first_in_line([card])
            out = self._organ()
            self.assertEqual(out["elevated_withheld"], before + 1, out)
            self.assertEqual(self._wo_states(card), [],
                             "the organ drafted for a card one of whose "
                             "reports is elevated")
            self.assertEqual(self._seals(card), [])

    def test_the_PRE_FILTER_not_the_LEASE_keeps_a_LIVE_order_out(self):
        """A4(d): a card that holds a live work order never reaches
        `draft_work_order` at all — the set read's NOT EXISTS mirrors 0040's
        lease predicate, so the lease's `Refused(in_flight)` is a racing
        writer's answer and never a healthy beat's. The card stands at the
        head of the window, where nothing but the pre-filter keeps it out:
        without it, the lease would refuse it here and count `in_flight`."""
        from packages.spine import worker
        with self._rolled_back():
            card = self._routed_card()
            draft_work_order(self.conn, tenant_id=T1, card_id=card,
                             port=OwnStore(self.conn, T1))
            self._first_in_line([card])
            with mock.patch.object(worker, "draft_work_order",
                                   wraps=draft_work_order) as spy:
                out = self._organ()
            self.assertNotIn(card, [c.kwargs["card_id"]
                                    for c in spy.call_args_list],
                             "a card holding a LIVE work order was offered "
                             "to the lease — the pre-filter did not hold it")
            self.assertEqual(out["in_flight"], 0, out)

    def test_a_FAILING_card_is_named_by_ID_and_TYPE_never_its_MESSAGE(self):
        """A5, design §3.1: a per-card failure lands in `failures` as the
        card id and the exception's TYPE — C3-4's ids and counts. The
        message is a sentence the organ does not own, so it never rides
        the beat's record."""
        from packages.spine import worker
        with self._rolled_back():
            card = self._routed_card()
            self._first_in_line([card])

            def dies(conn, *, tenant_id, card_id, port):
                if card_id == card:
                    raise RuntimeError("call rowan at +12015550199 about it")
                return draft_work_order(conn, tenant_id=tenant_id,
                                        card_id=card_id, port=port)

            with mock.patch.object(worker, "draft_work_order", dies):
                out = self._organ()
            self.assertIn({"card_id": card, "error": "RuntimeError"},
                          out["failures"], out)
            self.assertNotIn("+12015550199", repr(out))

    def test_a_HUMAN_seat_named_like_the_POLL_cannot_walk_the_card_with_a_RELEASE(
            self):
        """Door 4449 A1 (U11f). Since F-008 (A) the console close seals the
        SESSION's human in `_actor.ref` — the same field the ack reads to
        recognise THEIR close (`workorder.record_poll`, a `system_job`). A
        seat whose handle IS `workorder.record_poll` releasing the lease
        must not read as their record closing: the ack now asks the actor's
        TYPE too, so a human close walks only on `done`. Before, this
        released close walked the card to `work_done`."""
        seat = "workorder.record_poll"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s, %s, %s, "
                "crypt('meridian-sandbox', gen_salt('bf'))) "
                "ON CONFLICT DO NOTHING", (T1, seat, "Poll-Named Seat"))
        card, wo, _ref = self._linked()
        close_work_order(self.conn, tenant_id=T1, wo_id=wo, cause="released",
                         reason="the campus CMMS went quiet", actor_ref=seat)
        lit, payload = self._seals(card)[-1]
        self.assertEqual(
            (lit, payload["cause"], payload["_actor"]),
            ("workorder.closed", "released",
             {"type": "human", "ref": "workorder.record_poll"}),
            "the fixture is not a HUMAN release under the poll's name, so "
            "this witness guards nothing")
        before = self._literals(card)
        self._acknowledged(card)
        self.assertEqual(self._card_tracks(card),
                         ("active", "acknowledged", "impact_assessing"),
                         "a HUMAN's released close, under a handle spelled "
                         "like the poll's, walked the card as if THEIR "
                         "record had closed it")
        self.assertEqual(self._literals(card),
                         before + ["assign.assigned", "assign.acknowledged"])


if __name__ == "__main__":
    unittest.main()
