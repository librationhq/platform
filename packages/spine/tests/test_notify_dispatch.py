"""§5.7's AUTHORIZATION EPOCH — lock 3's one buildable leg.

*"every outbox claim pins the **authorization epoch** at claim time —
approval row + version, kill-switch/send-freeze state version,
policy-cap version, graph release — and the provider call is lawful
only while that epoch is CURRENT: any revocation, freeze, cap change,
or release change bumps the epoch, and a stale-epoch claimant **fails
closed back to re-validation before the wire** (compare-and-proceed
inside the claim, not check-then-hope before it)."*
"""
import hashlib
import json
import sys
import pathlib
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.criteria.people import (  # noqa: E402
    Audience, NO_DOUBT_EXPANSION_CEILING, NO_MAGNITUDE_SEEDS, Recipient,
    dedupe, seal_assessment)
from packages.spine.notify.compose import (  # noqa: E402
    compose_notice, record_approval)
from packages.spine.notify.dispatch import (  # noqa: E402
    EPOCH_COMPONENTS, EpochStale, claim_for_send, current_epoch,
    proceed_to_wire)
from packages.spine.notify.token import issue_token  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "meridian-ridge-graph/v0"
APPROVER = "dean-rivera"
_NOW = datetime(2026, 8, 5, 4, 0, tzinfo=timezone.utc)


class AuthorizationEpoch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _approved_notice(self, *, people=8, prefix="member"):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,0)", (T1, card))
        recipients = tuple(
            Recipient(member_ref=f"{prefix}-{i:02d}",
                      entity_ref=f"space-{i % 3}",
                      entity_path=((f"space-{i % 3}", "contains",
                                    f"space-{i % 3}"),),
                      relation="residence", source="sis.housing",
                      as_of=_NOW - timedelta(hours=1),
                      membership_ref=hashlib.blake2b(
                          f"{prefix}/{i}".encode(),
                          digest_size=8).hexdigest())
            for i in range(people))
        seal_assessment(self.conn, audience=dedupe(Audience(
            recipients=recipients, tenant_id=T1, card_id=card,
            release_id=RELEASE,
            ontology_release="synthetic-campus-ontology/v0",
            freshness_threshold_seconds=172800,
            thresholds={"depth_bound": 3,
                        "doubt_expansion": {"doubt": False,
                                            "relations": None}})),
            criteria_version="criteria/v1",
            registry_thresholds={
                "magnitude_seeds": NO_MAGNITUDE_SEEDS,
                "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING})
        notice = compose_notice(self.conn, tenant_id=T1, card_id=card,
                                audience_idx=0, owner_ref="ops-lead",
                                # 0032's Aspen Hall — the `{place}` an
                                # ordinary template declares (0103).
                                entities=["bldg-aspen"])
        approval = record_approval(self.conn, tenant_id=T1,
                                   notice_id=notice, approver_ref=APPROVER,
                                   reason="the floor below is affected")
        token = issue_token(self.conn, tenant_id=T1, approval_id=approval,
                            kind="case")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": notice})))
            outbox = str(cur.fetchone()[0])
        return card, notice, approval, token, outbox

    # ── the epoch names what it cannot carry ─────────────────────────
    def test_THE_EPOCH_CARRIES_EVERY_COMPONENT_SECTION_5_7_NAMES(self):
        """§5.7 names FOUR: *"approval row + version, kill-switch/
        send-freeze state version, policy-cap version, graph release"*.
        **All four are STORED and READ since 0067 (Q-22)** — this test
        asserted their DECLARED ABSENCE while no storage existed (an
        epoch silently omitting them would compare-and-proceed blind to
        a freeze or a cap change); the mechanism landed, so it now
        asserts the stored truth: real flags, real versions, and the
        founder-ratified cap of 150."""
        card, notice, approval, token, outbox = self._approved_notice()
        epoch = current_epoch(self.conn, tenant_id=T1, notice_id=notice)
        for name in EPOCH_COMPONENTS:
            self.assertIn(name, epoch,
                          f"§5.7 names {name} and the epoch has no such "
                          f"key — a stale-epoch claimant could not be "
                          f"detected on that axis")
        self.assertTrue(epoch["freeze_state"]["stored"])
        self.assertFalse(epoch["freeze_state"]["global"]["frozen"],
                         "the global freeze is seeded UNFROZEN — throwing "
                         "it is the founder's POLICY (Q-22)")
        self.assertIsInstance(epoch["freeze_state"]["global"]["version"], int)
        self.assertIn("frozen", epoch["freeze_state"]["tenant"])
        self.assertTrue(epoch["policy_cap"]["stored"])
        self.assertEqual(epoch["policy_cap"]["cap"], 150,
                         "the founder-ratified cap is 150 (3_Engineering.md, section 7)")
        self.assertIsInstance(epoch["policy_cap"]["version"], int)
        self.assertTrue(epoch["approval"])
        self.assertEqual(epoch["graph_release"], RELEASE)

    # ── the fence itself ─────────────────────────────────────────────
    def test_A_REVOKED_AUTHORIZATION_BETWEEN_CLAIM_AND_WIRE_FAILS_CLOSED(self):
        """§5.7's own reason for existing: *"a worker paused after its
        final preflight check, its approval revoked or the freeze
        engaged, resumes and still calls the provider — checks without a
        fence are a race, not a lock."*"""
        card, notice, approval, token, outbox = self._approved_notice()
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="worker-one", lease_seconds=60)
        with self.conn.cursor() as cur:      # the revocation lands
            cur.execute("UPDATE spine.approval_tokens SET revoked_at = now() "
                        "WHERE token_id = %s", (token,))
        with self.assertRaises(EpochStale) as caught:
            proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                            claimant="worker-one")
        self.assertIn("approval", str(caught.exception))
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, claimant FROM spine.outbox WHERE "
                        "outbox_id = %s", (outbox,))
            state, claimant = cur.fetchone()
        self.assertEqual(state, "pending",
                         "a stale-epoch claimant did not fail CLOSED back "
                         "to re-validation — §5.7's words")
        self.assertIsNone(claimant)

    def test_AN_UNCHANGED_EPOCH_PROCEEDS(self):
        """The fence must not refuse the lawful case, or it is the
        defect it guards against."""
        card, notice, approval, token, outbox = self._approved_notice()
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="worker-one", lease_seconds=60)
        proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                        claimant="worker-one")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s",
                        (outbox,))
            self.assertEqual(cur.fetchone()[0], "executed")

    def test_THE_COMPARE_IS_INSIDE_THE_CLAIM_NOT_BEFORE_IT(self):
        """*"compare-and-proceed inside the claim, not check-then-hope
        before it."* The transition to `executed` carries the epoch in
        its own WHERE clause, so a revocation landing between the
        comparison and the write cannot slip through: the UPDATE
        matches nothing and the claimant fails closed."""
        card, notice, approval, token, outbox = self._approved_notice()
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="worker-one", lease_seconds=60)
        other = psycopg.connect(db_util.DSN, autocommit=True)
        import packages.spine.notify.dispatch as dispatch_mod
        real = dispatch_mod.current_epoch

        def race(conn, **kw):
            epoch = real(conn, **kw)          # the worker's comparison…
            with other.cursor() as cur:       # …then the revocation lands
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
                cur.execute("UPDATE spine.approval_tokens SET "
                            "revoked_at = now() WHERE token_id = %s", (token,))
            return epoch

        dispatch_mod.current_epoch = race
        try:
            with self.assertRaises(EpochStale):
                proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                                claimant="worker-one")
        finally:
            dispatch_mod.current_epoch = real
            other.close()
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s",
                        (outbox,))
            self.assertEqual(
                cur.fetchone()[0], "pending",
                "the wire was reached with an authorization revoked "
                "after the comparison — that is check-then-hope")

    def _race(self, outbox, mutate):
        """Land `mutate` in ANOTHER connection at the seam between the
        worker's recomputation and its write — the interleaving §5.7
        exists for. Returns the outbox state afterwards."""
        other = psycopg.connect(db_util.DSN, autocommit=True)
        import packages.spine.notify.dispatch as dispatch_mod
        real = dispatch_mod.current_epoch

        def race(conn, **kw):
            epoch = real(conn, **kw)
            with other.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
                mutate(cur)
            return epoch

        dispatch_mod.current_epoch = race
        try:
            with self.assertRaises(EpochStale):
                proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                                claimant="worker-one")
        finally:
            dispatch_mod.current_epoch = real
            other.close()
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s",
                        (outbox,))
            return cur.fetchone()[0]

    def test_A_NOTICE_WITHDRAWN_AFTER_THE_COMPARISON_NEVER_REACHES_THE_WIRE(self):
        """**THE FENCE'S OWN NOTICE LEG, witnessed where only the fence
        can catch it.** The sibling test withdraws the notice BEFORE the
        recomputation, so `current_epoch` refuses first and the fence's
        `n.state = 'approved'` clause is never exercised — a sabotage of
        it survived. This lands the withdrawal at the seam."""
        card, notice, approval, token, outbox = self._approved_notice()
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="worker-one", lease_seconds=60)
        state = self._race(outbox, lambda cur: cur.execute(
            "UPDATE spine.notices SET state = 'withdrawn' "
            "WHERE notice_id = %s", (notice,)))
        self.assertEqual(state, "pending",
                         "a notice withdrawn after the comparison still "
                         "authorized a send")

    def test_A_RELEASE_CHANGED_AFTER_THE_COMPARISON_NEVER_REACHES_THE_WIRE(self):
        """§5.7: *"any revocation, freeze, cap change, or **release
        change** bumps the epoch."* Nothing witnessed the release leg,
        and a sabotage removing it from the fence survived."""
        card, notice, approval, token, outbox = self._approved_notice()
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="worker-one", lease_seconds=60)
        # a NEWER assessment on the same card, under a different release
        def reassess(cur):
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count) VALUES "
                "(%s,%s,'criteria/v1','issue-taxonomy/v0',%s,'{}',1)",
                (T1, card, bytes(range(32))))
        self.assertEqual(self._race(outbox, reassess), "pending",
                         "the graph release moved after the comparison "
                         "and the send was still authorized")

    def test_AN_EPOCH_MISSING_A_COMPONENT_IS_REFUSED(self):
        """The referee over §5.7's list, which nothing exercised: a
        sabotage deleting it survived because `current_epoch` always
        produces all four. **An epoch short a component would compare
        equal on an axis it never looked at.**"""
        card, notice, approval, token, outbox = self._approved_notice()
        full = current_epoch(self.conn, tenant_id=T1, notice_id=notice)
        for missing in EPOCH_COMPONENTS:
            short = {k: v for k, v in full.items() if k != missing}
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.outbox SET state = 'claimed', "
                            "claimant = 'worker-one', claimed_at = now(), "
                            "lease_expires_at = now() + interval '60 s', "
                            "claimed_epoch = %s WHERE outbox_id = %s",
                            (json.dumps(short), outbox))
            with self.assertRaises(EpochStale) as caught:
                proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                                claimant="worker-one")
            self.assertIn(missing, str(caught.exception))

    def test_A_NEW_AUDIENCE_UNDER_THE_SAME_RELEASE_NEVER_REACHES_THE_WIRE(self):
        """**THE EPOCH WAS SELF-REFERENTIAL AND A DOOR PROVED IT.** It
        pinned the card's newest snapshot at CLAIM time and compared
        claim to wire — never comparing either to what the APPROVER
        SIGNED. So a fresh assessment under the SAME release, replacing
        8 people with 4000, executed while the sealed and live digests
        disagreed. **§5.6's crown-jewel negative AC defeated, on
        §5.6.3's FIRST check — the one this module claims to build.**

        My release witness moved the RELEASE, so it stopped at exactly
        the boundary of its own demonstration. This moves the AUDIENCE
        and leaves the release alone."""
        card, notice, approval, token, outbox = self._approved_notice()
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="worker-one", lease_seconds=60)
        with self.conn.cursor() as cur:   # same release, different people
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count) VALUES "
                "(%s,%s,'criteria/v1',%s,%s,'{}',4000)",
                (T1, card, RELEASE, bytes(range(31, -1, -1))))
        with self.assertRaises(EpochStale):
            proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                            claimant="worker-one")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s",
                        (outbox,))
            self.assertEqual(cur.fetchone()[0], "pending",
                             "a send was authorized over an audience the "
                             "approver never saw")

    def test_AN_EXPIRED_CLAIM_NEVER_REACHES_THE_WIRE(self):
        """§5.7: claims are *"single-claimant leases **with expiry**"*.
        Nothing read `lease_expires_at` — a door claimed with a negative
        lease, confirmed it had expired, and reached the wire. **The
        lease was decorative.**"""
        card, notice, approval, token, outbox = self._approved_notice()
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="worker-one", lease_seconds=-3600)
        with self.conn.cursor() as cur:
            cur.execute("SELECT lease_expires_at < now() FROM spine.outbox "
                        "WHERE outbox_id = %s", (outbox,))
            self.assertTrue(cur.fetchone()[0], "the lease has not expired, "
                                               "so this witness sees nothing")
        with self.assertRaises(EpochStale):
            proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                            claimant="worker-one")

    def test_A_COMMITTED_SEND_IS_NEVER_UN_EXECUTED(self):
        """**A door rewrote a COMMITTED send back to `pending`.** Two
        `proceed_to_wire` calls under one claimant: the winner commits
        `executed`, the loser's fence matches nothing, falls into
        `_release`, and — with no state predicate — destroys the record
        that the side effect happened AND queues it to send again.
        §5.7's recovery is `claimed → executed → acknowledged`."""
        card, notice, approval, token, outbox = self._approved_notice()
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="worker-one", lease_seconds=60)
        # **BOTH CALLS MUST BE IN FLIGHT — the first version of this
        # witness called them in SEQUENCE, so the courtesy check saw
        # `executed` and refused before `_release` was ever reached, and
        # a sabotage of the state predicate survived.** The door's
        # scenario is two workers that BOTH read `claimed`, one winning
        # the fence and the other falling through to release.
        other = psycopg.connect(db_util.DSN, autocommit=True)
        import packages.spine.notify.dispatch as dispatch_mod
        real = dispatch_mod.current_epoch

        def win_first(conn, **kw):
            epoch = real(conn, **kw)
            with other.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
            # the OTHER worker completes the send while this one is
            # between its read and its write
            if not getattr(win_first, "done", False):
                win_first.done = True
                proceed_to_wire(other, tenant_id=T1, outbox_id=outbox,
                                claimant="worker-one")
            return epoch

        dispatch_mod.current_epoch = win_first
        try:
            with self.assertRaises(EpochStale):   # the losing duplicate
                proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                                claimant="worker-one")
        finally:
            dispatch_mod.current_epoch = real
            other.close()
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, attempt_count FROM spine.outbox "
                        "WHERE outbox_id = %s", (outbox,))
            state, attempts = cur.fetchone()
        self.assertEqual(state, "executed",
                         "a committed send was un-executed and re-queued")
        self.assertEqual(attempts, 0)

    def test_THE_CONTRACT_REFUSES_AN_OPEN_TRANSACTION_NOT_JUST_A_MODE(self):
        """**MY FIRST CONTRACT CHECKED `conn.autocommit` — THE MODE, NOT
        WHETHER A TRANSACTION IS OPEN.** Measured: inside
        `with conn.transaction()` the flag stays `True` while
        `transaction_status` moves IDLE → INTRANS, so the check PASSED
        inside a caller's transaction and F4's failure came back
        **through the check written to prevent it**: the `EpochStale`
        rolls back with the caller's block and the fail-closed release
        is erased, leaving a claim no reaper will return. A door also
        showed the other direction — a provider call raising after a
        successful `proceed_to_wire` rolls the `executed` transition
        back and the send re-queues.

        **And `conn.transaction()` is this repo's dominant idiom**, so
        this was never a contrived caller."""
        card, notice, approval, token, outbox = self._approved_notice()
        # ① the mode is right and a transaction is OPEN — the case the
        #    first version admitted
        self.assertTrue(self.conn.autocommit)
        with self.conn.transaction():
            with self.assertRaises(ValueError) as caught:
                current_epoch(self.conn, tenant_id=T1, notice_id=notice)
            self.assertIn("no transaction open", str(caught.exception).lower())
        # ② a non-autocommit connection. **The comment that used to sit
        #    here gave a FALSE reason** — "INTRANS as soon as it is used
        #    at all" — when such a connection sits at IDLE until used,
        #    and the contract runs BEFORE it is used. The witness passed
        #    for a different reason than the one written beside it, in
        #    the module that treats a comment as a specification. What
        #    refuses it is the MODE half of the predicate.
        held = psycopg.connect(db_util.DSN)
        try:
            with held.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
            with self.assertRaises(ValueError):
                current_epoch(held, tenant_id=T1, notice_id=notice)
            # ②b **THE DOOR'S H1 CONSTRUCTION — non-autocommit AT IDLE.**
            #    A statement then COMMIT returns the status to IDLE while
            #    the mode stays non-autocommit and the session GUC
            #    survives. The status half of the predicate ADMITS this
            #    connection; only the MODE half refuses it — so a
            #    sabotage dropping `not conn.autocommit` survived until
            #    this case existed. Protection by call order is not
            #    protection by predicate.
            held.commit()
            self.assertFalse(held.autocommit)
            self.assertEqual(held.info.transaction_status,
                             psycopg.pq.TransactionStatus.IDLE)
            with self.assertRaises(ValueError):
                current_epoch(held, tenant_id=T1, notice_id=notice)
        finally:
            held.close()
        # ③ and the isolation level, which a snapshot would make the
        #    re-derivation faithfully re-derive STALE rows
        rr = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            with rr.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
                cur.execute("SET default_transaction_isolation = "
                            "'repeatable read'")
            with self.assertRaises(ValueError) as caught:
                current_epoch(rr, tenant_id=T1, notice_id=notice)
            self.assertIn("READ COMMITTED", str(caught.exception))
        finally:
            rr.close()

    def test_EVERY_MALFORMED_RAIL_PAYLOAD_IS_REFUSED_NOT_CRASHED(self):
        """§5.7 makes the outbox the rail for ALL external side effects,
        and this module's whole contract is failing closed with a TYPED
        exception — so an untyped crash escapes every caller's
        `except EpochStale`. With no dead-letter (declared), a poison
        payload becomes an unbounded crash loop; §5.7 wants it to
        *"quarantine and page rather than retrying forever"*.

        **THIS ENUMERATES THE CLASS, NOT THE SHAPE A DOOR SHOWED ME.**
        The first version fed exactly the payload the door fed
        (`{"wo_id": ...}`) and every sibling shape went untested — a
        wrong TYPE under the right key crashed in psycopg four
        different ways. **That was the third time a witness of mine
        stopped at the exact shape demonstrated**, so this one is
        written over the space of things `payload_ref` can hold:
        `jsonb NOT NULL` with nothing validating it at enqueue."""
        shapes = [
            {"wo_id": "not-a-notice"},          # another rail's item
            {},                                  # empty object
            {"notice_id": None},                 # present, null
            {"notice_id": ""},                   # present, empty
            {"notice_id": 0},                    # present, falsy number
            {"notice_id": 12345},                # wrong type: number
            {"notice_id": True},                 # wrong type: bool
            {"notice_id": {"id": "nested"}},     # wrong type: object
            {"notice_id": ["a"]},                # wrong type: array
            {"notice_id": "not-a-uuid"},         # right type, not a uuid
            ["a", "list"],                       # payload is not an object
            "a string",                          # payload is a scalar
            42,
        ]
        for shape in shapes:
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                    "payload_ref) VALUES (%s,'workorder.push',%s) "
                    "RETURNING outbox_id", (T1, json.dumps(shape)))
                item = str(cur.fetchone()[0])
            with self.assertRaises(EpochStale, msg=f"payload {shape!r} "
                                   f"escaped as an untyped crash"):
                claim_for_send(self.conn, tenant_id=T1, outbox_id=item,
                               claimant="worker-one", lease_seconds=60)
            with self.conn.cursor() as cur:
                cur.execute("SELECT state FROM spine.outbox WHERE "
                            "outbox_id = %s", (item,))
                self.assertEqual(cur.fetchone()[0], "pending",
                                 f"payload {shape!r} was claimed anyway")

    def test_A_FOREIGN_CLAIMANT_CANNOT_PROCEED(self):
        """Claims are single-claimant leases. A second worker holding
        no claim must not carry someone else's to the wire.

        **WHAT THIS ACTUALLY MEASURES, AFTER THE 2026-08-14 MUTATION SWEEP
        (kept, annotated, never weakened):** the COURTESY check
        (`state != "claimed" or holder != claimant`) refuses it, three
        statements before the fence. `dispatch.py` says the courtesy is
        "NOT THE LOCK — the FENCE below catches the same cases: its WHERE
        clause carries `o.claimant = %(c)s`" — and measured, the reverse
        also holds: deleting `o.claimant = %(c)s` from the fence left this
        test GREEN, so the LOCK the module names had no witness and only
        its courtesy did. The isolating witness is
        `test_the_FENCES_OWN_CLAIMANT_LEG_REFUSES_A_STOLEN_CLAIM` below.
        """
        card, notice, approval, token, outbox = self._approved_notice()
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="worker-one", lease_seconds=60)
        with self.assertRaises(EpochStale):
            proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                            claimant="worker-two")

    def test_the_FENCES_OWN_CLAIMANT_LEG_REFUSES_A_STOLEN_CLAIM(self):
        """**THE LOCK, NOT THE COURTESY — the leg `dispatch.py` calls "what
        makes them unnecessary" and nothing exercised.**

        The courtesy check reads `state`/`claimant` ONCE and then the fence
        re-derives everything inside its own UPDATE. Every case the
        courtesy can see, it refuses first — so the fence's claimant leg is
        reachable only in the window the courtesy cannot see: the claim
        moving to another worker BETWEEN the read and the write. That is
        the whole reason §5.7 says compare-and-proceed must live inside the
        claim, and it is exactly the shape a lease exists to stop: two
        workers, one outbox row, one provider call.

        The window is made DETERMINISTIC the way this repo already makes
        the freeze race deterministic (`test_send_policy.py`'s
        `test_the_FENCE_ITSELF_refuses_a_throw_the_recompute_missed`): the
        recompute is where the interleaving is spliced in. So the courtesy
        passes on a truthful read, the claim is then stolen, and the ONLY
        thing left that can refuse is `o.claimant = %(c)s` in the fence.

        RED-first (2026-08-14): with that leg dropped from the UPDATE the
        row goes to `executed` under a claimant that no longer holds it,
        and the `assertRaises` fails.
        """
        import packages.spine.notify.dispatch as dispatch_mod
        card, notice, approval, token, outbox = self._approved_notice(
            prefix="stolen")
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="worker-one", lease_seconds=60)
        real_epoch = dispatch_mod.current_epoch

        def _steal_mid_recompute(conn, *, tenant_id, notice_id):
            # a truthful epoch — nothing about the AUTHORIZATION moves, so
            # the canonical compare still matches and the only defect left
            # in the world is who holds the lease.
            epoch = real_epoch(conn, tenant_id=tenant_id,
                               notice_id=notice_id)
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.outbox SET claimant = 'worker-two' "
                            "WHERE tenant_id = %s AND outbox_id = %s "
                            "AND claimant = 'worker-one'", (T1, outbox))
                assert cur.rowcount == 1, "the steal did not land"
            return epoch

        with mock.patch.object(dispatch_mod, "current_epoch",
                               side_effect=_steal_mid_recompute):
            with self.assertRaises(
                    EpochStale,
                    msg="the fence authorized the wire for a worker whose "
                        "lease had been taken between the courtesy read and "
                        "the UPDATE — `o.claimant = %(c)s` is not in the "
                        "WHERE, so the lease decides nothing and two workers "
                        "can drive one send"):
                proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                                claimant="worker-one")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, claimant FROM spine.outbox WHERE "
                        "tenant_id = %s AND outbox_id = %s", (T1, outbox))
            state, holder = cur.fetchone()
        self.assertNotEqual(
            state, "executed",
            "the fence authorized a wire for a worker whose lease had been "
            "taken — two workers, one row, and the lease decided nothing")
        self.assertEqual(holder, "worker-two",
                         "the loser's fail-closed release rewrote the "
                         "winner's claim")

    def test_THE_WORKER_REREADS_THE_APPROVAL_RATHER_THAN_TRUSTING_THE_CLAIM(self):
        """Lock 3 is an INDEPENDENT re-verification. A notice whose
        approval is missing at the wire must not send because the claim
        once said it was fine.

        **WHAT THIS ACTUALLY MEASURES, AFTER THE 2026-08-14 MUTATION SWEEP
        (kept, annotated, never weakened):** it measures that
        `proceed_to_wire` REFUSES a withdrawn notice — the SYSTEM-level
        property — and NOT that `current_epoch`'s own re-read is what
        refuses it. Deleting `current_epoch`'s
        `state != "approved" or approval_id is None` leg left this test
        GREEN, because the fence's own SQL carries
        `AND n.state = 'approved'` and catches the same case one layer
        down. That is the alg-pin shape: a leg covered by a sibling leg.
        The isolating witness for the leg this test's NAME claims is
        `test_the_REREAD_IS_current_epoch_S_OWN_LEG_NOT_THE_FENCE_S`
        below; this one stays because the system-level property is worth
        holding in its own right.
        """
        card, notice, approval, token, outbox = self._approved_notice()
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="worker-one", lease_seconds=60)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'withdrawn' "
                        "WHERE notice_id = %s", (notice,))
        with self.assertRaises(EpochStale):
            proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                            claimant="worker-one")

    def test_the_REREAD_IS_current_epoch_S_OWN_LEG_NOT_THE_FENCE_S(self):
        """**THE ISOLATING WITNESS FOR THE SIBLING ABOVE.** Its claim is
        that the WORKER RE-READS — an INDEPENDENT re-verification, the
        §5.6.3 obligation `current_epoch` exists to discharge — and the
        sibling proves only that SOMETHING refuses, because it drives the
        whole `proceed_to_wire` path, whose UPDATE re-derives
        `n.state = 'approved'` for itself. Measured 2026-08-14: with
        `current_epoch`'s state leg deleted, the sibling stayed GREEN.

        So this calls `current_epoch` DIRECTLY, with NOTHING behind it:
        the claim is never taken, no fence runs, and the ONLY defect in
        the world this builds is the notice's state. It fails for that
        reason and no other — which is the whole of the cure.

        **WHICH HALF OF THE DISJUNCT THIS ACTUALLY WITNESSES, corrected
        by the door (F1, 2026-08-14) rather than left standing.** The
        first version of this docstring claimed "both halves of the leg
        are exercised". That is FALSE: deleting only `or approval_id is
        None` leaves this module 17/17 OK, because probe (2) below builds
        `state='draft'`, so the `state != "approved"` disjunct fires
        first and the second is never reached. **The isolating shape —
        `state='approved'` WITH `approval_id IS NULL` — is forbidden by
        `0004`'s `approval_before_flight` CHECK**, which is lock 2 doing
        its job: the pair cannot exist in `spine.notices`. So the
        `approval_id is None` disjunct is DEFENCE IN DEPTH BEHIND THE
        SCHEMA and is unwitnessable while that CHECK stands; faking it
        against a stubbed row would witness the stub, not the system.
        What this test holds is the STATE half, twice over — and probe
        (2) is kept because a `draft` reaching the epoch read is a
        distinct world from a `withdrawn` one, not because it isolates
        anything.

        RED-first (2026-08-14): with the state disjunct neutered this
        raises nothing and both `assertRaises` blocks fail.
        """
        card, notice, approval, token, outbox = self._approved_notice()
        # (1) the STATE half — withdrawn, approval row untouched.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'withdrawn' "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice))
        with self.assertRaises(
                EpochStale,
                msg="current_epoch RE-READ a WITHDRAWN notice and returned "
                    "an epoch: the independent re-verification §5.6.3 "
                    "requires is not happening, and a claim would pin an "
                    "authorization the notice no longer carries") as caught:
            current_epoch(self.conn, tenant_id=T1, notice_id=notice)
        self.assertIn("no longer the notice's state", str(caught.exception),
                      "the re-read refused for some OTHER reason than the "
                      "notice's state — the witness is not isolating")

        # (2) a DRAFT with no approval attached — the shape `0004`'s CHECK
        #     DOES admit. It fires the same STATE disjunct (see the
        #     docstring's correction); it is not an isolation of the
        #     `approval_id` half, and it is not claimed to be. A fence
        #     cannot cover this one either — nothing has been claimed — so
        #     the re-read is the only thing that can refuse.
        _c2, notice2, _a2, _t2, _o2 = self._approved_notice(prefix="reread")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'draft', "
                        "approval_id = NULL "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice2))
        with self.assertRaises(
                EpochStale,
                msg="current_epoch returned an epoch for a DRAFT carrying "
                    "no approval — a machine's own draft would be claimable "
                    "as if a human had signed it") as caught2:
            current_epoch(self.conn, tenant_id=T1, notice_id=notice2)
        self.assertIn("no longer the notice's state", str(caught2.exception))

    def test_THE_TENANCY_GUARD_RUNS_ON_EVERY_ENTRY_POINT(self):
        card, notice, approval, token, outbox = self._approved_notice()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id','',false)")
        try:
            for call in (
                    lambda: current_epoch(self.conn, tenant_id=T1,
                                          notice_id=notice),
                    lambda: claim_for_send(self.conn, tenant_id=T1,
                                           outbox_id=outbox,
                                           claimant="w", lease_seconds=60),
                    lambda: proceed_to_wire(self.conn, tenant_id=T1,
                                            outbox_id=outbox, claimant="w")):
                with self.assertRaises(Exception) as caught:
                    call()
                self.assertIn("row-level security matches nothing",
                              str(caught.exception))
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))


if __name__ == "__main__":
    unittest.main()
