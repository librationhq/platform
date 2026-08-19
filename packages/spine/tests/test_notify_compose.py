"""§5.6 composition + lock 2 — the canonical rendering artifact.

*"the hash of the evidence view as approved — which is a canonical
rendering artifact: the exact summary document the console displayed
(content, audience count and sample, criteria trace), stored with the
approval"*, shred-compatible per B-11 as *"a count + criteria trace +
a k-thresholded sample by person-reference … never inline names in one
hash-bound blob"*.
"""
import hashlib
import inspect
import sys
import pathlib
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from datetime import datetime, timedelta, timezone  # noqa: E402

from packages.spine.criteria.people import (  # noqa: E402
    Audience, NO_DOUBT_EXPANSION_CEILING, NO_MAGNITUDE_SEEDS, Recipient,
    dedupe, seal_assessment)
from packages.spine.notify import compose as compose_mod  # noqa: E402
from packages.spine.notify.token import snapshot_commitment  # noqa: E402
from packages.spine.notify.compose import (  # noqa: E402
    K_THRESHOLD, compose_notice, record_approval, rendering_artifact)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "meridian-ridge-graph/v0"
APPROVER = "dean-rivera"
#: 0032's Aspen Hall — a NAMEABLE building of the graph release in
#: force, so `compose_notice`'s template fill (0103, D-086 piece 1) can
#: resolve the `{place}` slot the ordinary templates declare. The
#: CONFESSION calls below pass `entities=[]` instead: their templates
#: declare `{campus}` alone, because `notify/confession.py` mints its
#: audience from a human naming the harmed and holds no entity at all.
PLACE = "bldg-aspen"
_NOW = datetime(2026, 8, 5, 4, 0, tzinfo=timezone.utc)


class Composition(unittest.TestCase):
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

    def _card_with_snapshot_on(self, card, *, people, prefix):
        """Seal ANOTHER assessment onto an existing card — a ratified
        expansion, a membership delta, any re-run of the engine."""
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
        with self.conn.cursor() as cur:
            cur.execute("SELECT snapshot_id FROM spine.impact_snapshots "
                        "WHERE card_id = %s ORDER BY created_at DESC, "
                        "snapshot_id DESC LIMIT 1", (card,))
            return card, str(cur.fetchone()[0])

    def _card_with_snapshot(self, *, people=8, prefix="member",
                            harm_correction=False):
        """**THE REAL PRODUCER, NOT A HAND-BUILT DICT.**

        The first version of this fixture INSERTed `inclusion_traces`
        itself and invented a `member_ref` key — a field
        `seal_assessment` deliberately does not emit, and which a green
        sibling test asserts must never appear there. **Five witnesses
        then proved properties the system does not have**, and with real
        data every artifact sealed `below_k` over any audience.

        So this goes through `seal_assessment`. A fixture that
        manufactures its producer's output cannot see the producer.
        """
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
                      high_need=(i == 0),
                      # **OPAQUE, like the real thing.** Real
                      # membership refs are row UUIDs. The first
                      # fixture used `mref-{member}`, which SPELLS the
                      # person inside the ref — and the anti-locating
                      # assertion caught it, exactly as it caught
                      # `ref::{member}::{entity}` one module over.
                      membership_ref=hashlib.blake2b(
                          f"{prefix}/{i}".encode(),
                          digest_size=8).hexdigest())
            for i in range(people))
        audience = dedupe(Audience(
            recipients=recipients, tenant_id=T1, card_id=card,
            release_id=RELEASE,
            ontology_release="synthetic-campus-ontology/v0",
            freshness_threshold_seconds=172800,
            thresholds={"depth_bound": 3,
                        "doubt_expansion": {"doubt": False,
                                            "relations": None}}))
        seal_assessment(self.conn, audience=audience,
                        criteria_version="criteria/v1",
                        registry_thresholds={
                            "magnitude_seeds": NO_MAGNITUDE_SEEDS,
                            "doubt_expansion_ceiling":
                                NO_DOUBT_EXPANSION_CEILING},
                        harm_correction=harm_correction)
        with self.conn.cursor() as cur:
            cur.execute("SELECT snapshot_id FROM spine.impact_snapshots "
                        "WHERE card_id = %s ORDER BY created_at DESC "
                        "LIMIT 1", (card,))
            return card, str(cur.fetchone()[0])

    # ── the artifact §5.6 names ──────────────────────────────────────
    def test_THE_ARTIFACT_HOLDS_NO_PERSON_INLINE_BEYOND_THE_SAMPLE(self):
        """B-11: *"never inline names in one hash-bound blob"* — the
        artifact is a COUNT, a criteria TRACE, and a k-thresholded
        sample BY PERSON-REFERENCE. §5.5's anti-locating guard extends
        here: no person may appear beside a place."""
        card, snapshot = self._card_with_snapshot()
        art = rendering_artifact(self.conn, tenant_id=T1,
                                 snapshot_id=snapshot)
        self.assertEqual(art["recipient_count"], 8)
        self.assertIn("criteria_trace", art)
        import json
        blob = json.dumps(art)
        # **THE FIRST VERSION WAS NEAR-VACUOUS AND A DOOR SHOWED IT.**
        # It searched a 56-character prefix holding two scalars, then
        # blacklisted three key names the artifact never emits — so a
        # doctored artifact carrying a person BESIDE A PLACE passed it
        # verbatim, under a docstring claiming that cannot happen.
        # **The property is over VALUES, not key names**: no place
        # identifier may appear anywhere in the artifact, because a
        # person reference already does (the sample).
        for place in ("space-0", "space-1", "space-2"):
            self.assertNotIn(place, blob,
                             f"the artifact names the place {place!r}, and "
                             f"it already carries person references — "
                             f"that pair is the map §5.5 forbids")
        for key in ("entity_ref", "entity_path", "member_ref"):
            self.assertNotIn(f'"{key}"', blob,
                             f"the artifact carries {key} inline — B-11 "
                             f"says refs and structure, never names")

    def test_THE_SAMPLE_IS_K_THRESHOLDED_AND_DETERMINISTIC(self):
        """GROUNDWORK §7d row 21 ratifies **k = 5**. The sample carries
        at most k references, and NONE at all below k — a sample of 3
        from an audience of 3 is the audience. And it is deterministic,
        because `rendering_hash` binds it."""
        self.assertEqual(K_THRESHOLD, 5, "k is ratified at 5 (§7d row 21)")
        card, big = self._card_with_snapshot(people=8)
        art = rendering_artifact(self.conn, tenant_id=T1, snapshot_id=big)
        self.assertEqual(len(art["sample"]), K_THRESHOLD)
        # **ASSERT THE PROPERTY, NOT A PROXY.** The first version called
        # `rendering_artifact` twice and compared — and a sabotage
        # drawing the sample from a SET survived it, because set order
        # is stable within one process. Two agreeing calls prove nothing
        # about reproducibility across processes, which is what the
        # `rendering_hash` actually needs. The property is that the
        # sample is the SORTED refs, first k.
        # **THE REFS THE PRODUCER EMITS — `reason_refs`, membership row
        # ids — NOT `member_ref`.** B-11's "refs into the shreddable
        # content store": their person-content rides D-023.1's clock and
        # shreds on it, while a `member_ref` sampled into this
        # INSERT-only row could never be redacted.
        expected = sorted(hashlib.blake2b(f"member/{i}".encode(),
                                          digest_size=8).hexdigest()
                          for i in range(8))[:K_THRESHOLD]
        self.assertEqual(art["sample"], expected,
                         "the sample is not the sorted first k — a hash "
                         "over it would not reproduce in another process")
        for i in range(8):
            self.assertNotIn(f"member-{i:02d}", str(art["sample"]),
                             "the sample carries a PERSON reference into "
                             "a row that can never be redacted")
        card2, small = self._card_with_snapshot(people=K_THRESHOLD - 1)
        thin = rendering_artifact(self.conn, tenant_id=T1, snapshot_id=small)
        self.assertEqual(thin["sample"], [],
                         "an audience below k got a sample — which IS "
                         "the audience, not a k-thresholded view of it")
        self.assertEqual(thin["sample_suppressed"], "below_k")

    def test_A_NOTICE_CANNOT_BE_DRAFTED_AGAINST_AN_UNASSESSED_CARD(self):
        """**WHAT THE GUARD ACTUALLY BUYS, after its parameter went.**
        It used to take a `snapshot_id` and check the card matched — but
        once `record_approval` derived the snapshot itself, the
        compose-time value affected nothing, and a door measured exactly
        that. *A parameter that can no longer affect the proof is not a
        parameter.*

        What remains is smaller and real: a card with NO assessment
        cannot be drafted against, so no draft exists that could never
        lawfully be approved."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            unassessed = str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,0)", (T1, unassessed))
        with self.assertRaises(ValueError) as caught:
            compose_notice(self.conn, tenant_id=T1, card_id=unassessed,
                           audience_idx=0, owner_ref="ops-lead",
                           entities=[PLACE])
        self.assertIn("no sealed assessment", str(caught.exception))
        self.assertNotIn("snapshot_id",
                         inspect.signature(compose_notice).parameters,
                         "the draft still takes a snapshot it does not "
                         "bind — a caller would read it as binding")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.notices WHERE "
                        "card_id = %s", (unassessed,))
            self.assertEqual(cur.fetchone()[0], 0)

    def test_A_CONFESSION_ONLY_CARD_CANNOT_BE_DRAFTED_AGAINST_ORDINARILY(self):
        """The guard is LINEAGE-SCOPED since 0086, and nothing witnessed
        that half: dropping `AND harm_correction = %s` from the existence
        check left the whole suite green. "Could never lawfully be
        approved" is a PER-LINEAGE fact — `record_approval` binds the
        newest snapshot of the notice's OWN kind — so a card carrying only
        a confession's audience is exactly the unapprovable ordinary draft
        this check exists to refuse, and a card-wide `LIMIT 1` says it is
        fine. (`test_confession` pins the mirror image: the confession
        side of the same guard.)"""
        card, _snap = self._card_with_snapshot(prefix="harmed",
                                               harm_correction=True)
        with self.assertRaises(ValueError) as caught:
            compose_notice(self.conn, tenant_id=T1, card_id=card,
                           audience_idx=0, owner_ref="ops-lead",
                           entities=[PLACE])
        self.assertIn("ordinary", str(caught.exception),
                      "the refusal does not name the lineage that is "
                      "missing — a draft refused for the wrong reason "
                      "teaches the next reader the wrong law")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.notices WHERE "
                        "card_id = %s", (card,))
            self.assertEqual(cur.fetchone()[0], 0)
        # the same card DOES carry a lawful confession draft — the guard
        # refuses the lineage, never the card. (`urgency="urgent"` since
        # the cure-3 door: the harm_correction safety floor now rides this
        # constructor, and this line composed the exact below-floor shape
        # the floor exists to refuse — its own purpose here is the
        # LINEAGE-scoped existence check, which is unchanged.)
        self.assertTrue(compose_notice(
            self.conn, tenant_id=T1, card_id=card, audience_idx=0,
            owner_ref="dean-rivera", entities=[],
            urgency="urgent", harm_correction=True))

    def test_THE_HARM_CORRECTION_SAFETY_FLOOR_RIDES_THE_CONSTRUCTOR(self):
        """**THE FLOOR LIVED ON ONE FUNCTION, SO THE LINEAGE HAD AN OPEN
        DOOR.** `compose_and_approve_confession` refused a below-floor
        class before its transaction opened — but a caller that composes
        the lineage DIRECTLY (`compose_notice(harm_correction=True)` +
        `record_approval`) minted an APPROVED confession classed
        `routine`, below canon's safety line, which the dispatch fence
        executes. A door measured exactly that shape, and the witness one
        module over composed it by accident.

        The class is written HERE — this constructor is where it becomes
        the notice's permanent record — so the floor belongs here, where
        every path routes through it.

        **AND IT IS A READING OF ARCHITECTURE.md:636-641, DECLARED AS
        ONE** (`URGENCY_FLOOR`'s own note): canon names a FLOOR and never
        names the class that sits on it; `urgent` is read as the safety
        class and `critical` sits above it. A floor is not a ceiling."""
        card, _snap = self._card_with_snapshot(prefix="floor",
                                               harm_correction=True)
        for below in (None, "routine", "elevated"):
            with self.subTest(urgency=below):
                with self.assertRaises(ValueError) as caught:
                    compose_notice(self.conn, tenant_id=T1, card_id=card,
                                   audience_idx=0, owner_ref="dean-rivera",
                                   entities=[], urgency=below,
                                   harm_correction=True)
                self.assertIn("floor", str(caught.exception).lower(),
                              "the refusal does not name the floor it is "
                              "enforcing")
                self.assertIn("636", str(caught.exception),
                              "the refusal does not cite the canon lines it "
                              "reads — a guard that argues from nothing "
                              "teaches the next reader a law we have not got")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.notices WHERE "
                        "card_id = %s", (card,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "a below-floor confession draft persisted — the "
                             "class is permanent, so the refusal must land "
                             "before the INSERT")
        for lawful in ("urgent", "critical"):
            with self.subTest(urgency=lawful):
                self.assertTrue(
                    compose_notice(self.conn, tenant_id=T1, card_id=card,
                                   audience_idx=0, owner_ref="dean-rivera",
                                   entities=[], urgency=lawful,
                                   harm_correction=True),
                    "the floor became a ceiling — a confession about "
                    "something worse than urgent could not be drafted as "
                    "what it is")

    def test_AN_APPROVAL_CARRIES_A_RECORDED_REASON(self):
        """§5.6: the approval row carries *"the recorded reason"*. A
        signature with nothing above it is the ceremony this whole
        invariant exists to prevent."""
        card, snapshot = self._card_with_snapshot()
        notice = compose_notice(self.conn, tenant_id=T1, card_id=card,
                                audience_idx=0, owner_ref="ops-lead",
                                entities=[PLACE])
        for empty in ("", "   ", None):
            with self.assertRaises(ValueError) as caught:
                record_approval(self.conn, tenant_id=T1, notice_id=notice,
                                approver_ref=APPROVER, reason=empty)
            self.assertIn("RECORDED REASON", str(caught.exception))

    def test_A_NOTICE_IN_FLIGHT_CANNOT_BE_RE_APPROVED(self):
        """An approval is the act that MOVES a draft. Re-signing
        something already in flight would record a ceremony that did
        not happen — and would mint a second approval row for one
        notice, so which one the worker re-verifies becomes a race."""
        card, snapshot = self._card_with_snapshot()
        notice = compose_notice(self.conn, tenant_id=T1, card_id=card,
                                audience_idx=0, owner_ref="ops-lead",
                                entities=[PLACE])
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref=APPROVER, reason="the first signature")
        with self.assertRaises(ValueError) as caught:
            record_approval(self.conn, tenant_id=T1, notice_id=notice,
                            approver_ref="someone-else",
                            reason="a second signature")
        self.assertIn("did not happen", str(caught.exception))
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.approvals WHERE "
                        "card_id = %s", (card,))
            self.assertEqual(cur.fetchone()[0], 1,
                             "a second approval row exists for one notice")

    def test_THE_TENANCY_GUARD_RUNS_ON_EVERY_ENTRY_POINT(self):
        """An unset session tenant makes RLS match nothing, so every
        read returns EMPTY — which a composing caller would read as "no
        audience" and a sealing one as "nothing to bind". The guard's
        OWN SENTENCE is asserted, not the word "tenant": in the token
        module a witness asserting the word was satisfied by RLS's own
        silent zero."""
        card, snapshot = self._card_with_snapshot()
        notice = compose_notice(self.conn, tenant_id=T1, card_id=card,
                                audience_idx=0, owner_ref="ops-lead",
                                entities=[PLACE])
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id','',false)")
        try:
            for call in (
                    lambda: rendering_artifact(self.conn, tenant_id=T1,
                                               snapshot_id=snapshot),
                    lambda: compose_notice(self.conn, tenant_id=T1,
                                           card_id=card, audience_idx=0,
                                           owner_ref="o", entities=[PLACE]),
                    lambda: record_approval(self.conn, tenant_id=T1,
                                            notice_id=notice,
                                            approver_ref=APPROVER,
                                            reason="r")):
                with self.assertRaises(Exception) as caught:
                    call()
                self.assertIn("row-level security matches nothing",
                              str(caught.exception),
                              "something refused, but not the tenancy "
                              "guard — the guard may be gone")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))

    def test_THE_K_FLOOR_COUNTS_PEOPLE_NOT_REASONS(self):
        """`0057` makes `recipient_count` a count of PEOPLE. One person
        can carry several reasons, so a floor keyed on `len(refs)` would
        let an audience of TWO below-k people past a k of five — and
        seal a sample of an audience too small to be sampled."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        # TWO people, SIX reasons between them.
        recipients = tuple(
            Recipient(member_ref=f"few-{person}",
                      entity_ref=f"space-{r}",
                      entity_path=((f"space-{r}", "contains", f"space-{r}"),),
                      relation="residence", source="sis.housing",
                      as_of=_NOW - timedelta(hours=1),
                      membership_ref=hashlib.blake2b(
                          f"few/{person}/{r}".encode(),
                          digest_size=8).hexdigest())
            for person in range(2) for r in range(3))
        audience = dedupe(Audience(
            recipients=recipients, tenant_id=T1, card_id=card,
            release_id=RELEASE,
            ontology_release="synthetic-campus-ontology/v0",
            freshness_threshold_seconds=172800,
            thresholds={"depth_bound": 3,
                        "doubt_expansion": {"doubt": False,
                                            "relations": None}}))
        seal_assessment(self.conn, audience=audience,
                        criteria_version="criteria/v1",
                        registry_thresholds={
                            "magnitude_seeds": NO_MAGNITUDE_SEEDS,
                            "doubt_expansion_ceiling":
                                NO_DOUBT_EXPANSION_CEILING})
        with self.conn.cursor() as cur:
            cur.execute("SELECT snapshot_id FROM spine.impact_snapshots "
                        "WHERE card_id = %s", (card,))
            snapshot = str(cur.fetchone()[0])
        art = rendering_artifact(self.conn, tenant_id=T1,
                                 snapshot_id=snapshot)
        self.assertEqual(art["recipient_count"], 2)
        self.assertEqual(
            art["sample"], [],
            "two people with six reasons got a sample past a k of five "
            "— the floor is counting reasons, not people")

    def test_AN_APPROVAL_BINDS_THE_CURRENT_ASSESSMENT_NOT_A_STALE_ONE(self):
        """**THE GUARD STOPPED AT THE BOUNDARY OF THE DEMONSTRATION.**
        Round 1 bound card A's snapshot to card B's notice; I added a
        CARD check. A door then bound a STALE snapshot of the SAME card
        — 8 people — to a notice whose card had since been reassessed at
        400, and the guard's own sentence described exactly what still
        happened, one snapshot over. **P0-1's falsehood restored by
        another route: an artifact saying 8 over a send reaching 400.**

        `snapshot_id` is gone from `record_approval` — *a parameter that
        can only be used to break the proof is not a parameter*, which
        `token.py` already ruled one module over. The card's newest
        assessment is derived, and because the artifact is read from
        that same row, **what the approver is shown and what the
        approval binds cannot diverge.**"""
        card, first = self._card_with_snapshot(people=8, prefix="early")
        notice = compose_notice(self.conn, tenant_id=T1, card_id=card,
                                audience_idx=0, owner_ref="ops-lead",
                                entities=[PLACE])
        # the card is reassessed — a ratified expansion, a membership
        # delta, any re-run of the engine
        _, later = self._card_with_snapshot_on(card, people=12,
                                               prefix="later")
        approval = record_approval(self.conn, tenant_id=T1,
                                   notice_id=notice, approver_ref=APPROVER,
                                   reason="the floor below is affected")
        with self.conn.cursor() as cur:
            cur.execute("SELECT artifact, snapshot_digest FROM "
                        "spine.approvals WHERE approval_id = %s", (approval,))
            artifact, sealed = cur.fetchone()
        self.assertEqual(
            artifact["recipient_count"], 12,
            "the approval sealed the STALE count — the human authorized "
            "a smaller audience than the send will reach")
        self.assertEqual(
            bytes(sealed),
            snapshot_commitment(self.conn, tenant_id=T1, snapshot_id=later),
            "the digest binds a snapshot that is not the current one")
        self.assertNotIn("snapshot_id",
                         inspect.signature(record_approval).parameters,
                         "a caller can still hand in a snapshot, which is "
                         "the only thing that parameter could ever do")

    def test_AN_APPROVAL_NEEDS_AN_ASSESSMENT_TO_BIND(self):
        """No sealed assessment means no recipient set, and §5.6 binds
        the approval to the SET. A signature over nothing is the
        ceremony the invariant exists to prevent."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            bare = str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,0)", (T1, bare))
            cur.execute("INSERT INTO spine.notices (tenant_id, card_id, "
                        "audience_idx, state, owner_ref) VALUES "
                        "(%s,%s,0,'draft','ops-lead') RETURNING notice_id",
                        (T1, bare))
            orphan = str(cur.fetchone()[0])
        with self.assertRaises(ValueError) as caught:
            record_approval(self.conn, tenant_id=T1, notice_id=orphan,
                            approver_ref=APPROVER, reason="a reason")
        self.assertIn("no sealed assessment", str(caught.exception))

    def test_AN_APPROVAL_SIGNED_BY_NOBODY_IS_REFUSED(self):
        """§5.6 names *"the approver's identity ref (a named human in
        the tenant registry)"* FIRST. No tenant-registry table exists
        yet, so membership cannot be checked — but an approval by nobody
        is the ceremony this invariant exists to prevent, and the token
        module already enforces this class."""
        card, snapshot = self._card_with_snapshot()
        notice = compose_notice(self.conn, tenant_id=T1, card_id=card,
                                audience_idx=0, owner_ref="ops-lead",
                                entities=[PLACE])
        for nobody in ("", "   ", None):
            with self.assertRaises(ValueError) as caught:
                record_approval(self.conn, tenant_id=T1, notice_id=notice,
                                approver_ref=nobody, reason="a reason")
            self.assertIn("who was in the loop", str(caught.exception))

    def test_A_FAILED_CEREMONY_SEALS_NO_APPROVAL(self):
        """**MY CONCESSION WAS SMALLER THAN THE TRUTH.** I called the
        CAS defensive and unwitnessed — naming the WITNESS gap and
        concealing the PROPERTY gap. A door interleaved two workers and
        measured the LOSING one's approval COMMITTING: the INSERT
        precedes the CAS and these connections are autocommit, so a
        sealed, permanent, token-issuable record of a ceremony that did
        not happen — which `record_approval`'s own refusal names as the
        thing it prevents, and which `0006`'s trigger makes undeletable.

        The interleaving is forced deterministically here: the notice is
        moved out of draft by another connection at the seam between the
        state read and the write."""
        card, snapshot = self._card_with_snapshot()
        notice = compose_notice(self.conn, tenant_id=T1, card_id=card,
                                audience_idx=0, owner_ref="ops-lead",
                                entities=[PLACE])
        other = psycopg.connect(db_util.DSN, autocommit=True)
        real = compose_mod.rendering_artifact

        def steal(conn, **kw):
            art = real(conn, **kw)
            with other.cursor() as cur:      # the racing worker wins
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
                cur.execute("UPDATE spine.notices SET state = 'withdrawn' "
                            "WHERE notice_id = %s", (notice,))
            return art

        compose_mod.rendering_artifact = steal
        try:
            with self.assertRaises(ValueError) as caught:
                record_approval(self.conn, tenant_id=T1, notice_id=notice,
                                approver_ref=APPROVER, reason="a reason")
            self.assertIn("moved out of draft", str(caught.exception))
        finally:
            compose_mod.rendering_artifact = real
            other.close()
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.approvals WHERE "
                        "card_id = %s", (card,))
            self.assertEqual(
                cur.fetchone()[0], 0,
                "the refusal was raised AND an approval was sealed — a "
                "permanent, undeletable record of a ceremony that did "
                "not happen")

    def test_AN_AUDIENCE_OF_EXACTLY_K_IS_NOT_ENUMERATED(self):
        """**MY OWN JUSTIFICATION FAILED AT THE BOUNDARY.** I wrote that
        "a sample of 3 drawn from an audience of 3 IS the audience, and
        the restraint would be ceremony" — and then used `< k`, so at
        exactly 5 people the sample enumerated EVERY ref in the
        audience. A door measured it. The floor tests 4 and 8 and never
        the boundary between them; this is that boundary."""
        card, snapshot = self._card_with_snapshot(people=K_THRESHOLD,
                                                  prefix="exactly")
        art = rendering_artifact(self.conn, tenant_id=T1,
                                 snapshot_id=snapshot)
        self.assertEqual(art["recipient_count"], K_THRESHOLD)
        self.assertEqual(
            art["sample"], [],
            "an audience of exactly k was fully enumerated by reference "
            "— which is the audience, not a sample of it")
        self.assertEqual(art["sample_suppressed"], "below_k")
        # …and one MORE than k does sample, so the floor is not simply off.
        _, bigger = self._card_with_snapshot(people=K_THRESHOLD + 1,
                                             prefix="oneover")
        self.assertEqual(
            len(rendering_artifact(self.conn, tenant_id=T1,
                                   snapshot_id=bigger)["sample"]),
            K_THRESHOLD)

    def test_THE_SAMPLE_IS_BY_PERSON_NOT_BY_REASON(self):
        """§5.6 says *"a k-thresholded sample BY PERSON-REFERENCE"*. I
        moved the FLOOR onto people and left the SAMPLE on reasons, so a
        door built 8 people where one held six memberships and got a
        five-slot sample containing **ONE PERSON**. The bias is
        structural: a member with residence plus six courses contributes
        seven candidate refs, a single-membership member one."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        # person 0 holds SIX memberships; persons 1-7 hold one each.
        recipients = tuple(
            Recipient(member_ref=f"heavy-{person:02d}",
                      entity_ref=f"space-{r}",
                      entity_path=((f"space-{r}", "contains", f"space-{r}"),),
                      relation="residence", source="sis.housing",
                      as_of=_NOW - timedelta(hours=1),
                      membership_ref=hashlib.blake2b(
                          f"heavy/{person}/{r}".encode(),
                          digest_size=8).hexdigest())
            for person in range(8)
            for r in range(6 if person == 0 else 1))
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
        with self.conn.cursor() as cur:
            cur.execute("SELECT snapshot_id, inclusion_traces FROM "
                        "spine.impact_snapshots WHERE card_id = %s", (card,))
            snapshot, traces = cur.fetchone()
        art = rendering_artifact(self.conn, tenant_id=T1,
                                 snapshot_id=str(snapshot))
        self.assertEqual(art["recipient_count"], 8)
        # Map every sampled ref back to the person who owns it.
        owner = {r: t["reason_refs"][0] for t in traces
                 for r in t["reason_refs"]}
        people_in_sample = {owner[r] for r in art["sample"]}
        self.assertEqual(
            len(people_in_sample), K_THRESHOLD,
            f"the {K_THRESHOLD}-slot sample covers "
            f"{len(people_in_sample)} people — a sample BY REASON, "
            f"which one heavily-connected member can fill alone")

    # ── the binding, and F6's discharge ──────────────────────────────
    def test_COMPOSITION_BINDS_THE_SEALED_SNAPSHOT(self):
        """**F6's DISCHARGE.** `snapshot_commitment` had no caller and
        `approvals.snapshot_digest` was written by nothing, so the
        four-column composite existed and bound no approval. §5.6: the
        approval's hash includes the snapshot digest, *"from which the
        enumerated recipient set is byte-reproducible"*."""
        from packages.spine.notify.token import snapshot_commitment
        card, snapshot = self._card_with_snapshot()
        notice = compose_notice(self.conn, tenant_id=T1, card_id=card,
                                audience_idx=0, owner_ref="ops-lead",
                                entities=[PLACE])
        approval = record_approval(
            self.conn, tenant_id=T1, notice_id=notice,
            approver_ref=APPROVER, reason="the floor below is affected")
        with self.conn.cursor() as cur:
            cur.execute("SELECT snapshot_digest, rendering_hash, "
                        "approver_ref FROM spine.approvals WHERE "
                        "approval_id = %s", (approval,))
            sealed, rendering, approver = cur.fetchone()
        self.assertEqual(
            bytes(sealed),
            snapshot_commitment(self.conn, tenant_id=T1,
                                snapshot_id=snapshot),
            "the approval does not bind the snapshot it was shown")
        self.assertEqual(len(bytes(rendering)), 32)
        self.assertEqual(approver, APPROVER)

    def test_THE_NOTICE_CANNOT_FLY_WITHOUT_ITS_APPROVAL(self):
        """**LOCK 2, the SCHEMA lock.** `0004`'s `approval_before_flight`
        CHECK: `state NOT IN ('approved','dispatching','notice_active')
        OR approval_id IS NOT NULL`. Composition drafts; only an
        approval may move it."""
        card, snapshot = self._card_with_snapshot()
        notice = compose_notice(self.conn, tenant_id=T1, card_id=card,
                                audience_idx=0, owner_ref="ops-lead",
                                entities=[PLACE])
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, approval_id FROM spine.notices "
                        "WHERE notice_id = %s", (notice,))
            state, approval_id = cur.fetchone()
        self.assertEqual(state, "draft")
        self.assertIsNone(approval_id)
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.notices SET state = 'approved' "
                            "WHERE notice_id = %s", (notice,))
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref=APPROVER, reason="r")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, approval_id FROM spine.notices "
                        "WHERE notice_id = %s", (notice,))
            state, approval_id = cur.fetchone()
        self.assertEqual(state, "approved")
        self.assertIsNotNone(approval_id)


if __name__ == "__main__":
    unittest.main()
