"""harm_correction PIECE C1a — THE CONFESSION'S AUDIENCE, minted RED-first.

`mint_correction_audience` seals the harmed people into
`spine.impact_snapshots` — the INSERT-ONLY, ENABLE-ALWAYS-triggered table
whose own seal calls itself *"the only irreversible one — a wrong record
that cannot be corrected."* So every witness here guards a PERMANENT record:

  * the confession names EXACTLY the harmed (one person named twice is one
    recipient), resolved back through the send-worker's own shield walk
    (reason_ref → memberships → member_ref);
  * it is sealed against the EXACT graph release + criteria version + full
    threshold context the harmful guidance was signed under — the covenant
    point (`correction.py`: *"sealed against the exact guidance that
    harmed"*);
  * a harmed member with NO resolvable membership FAILS LOUD and seals
    NOTHING, rather than fabricating a reason_ref or silently dropping them
    (that person is C2/D-034 reach-ref territory, ruled-but-unbuilt);
  * a correction pointed at guidance no human ever signed is refused (you
    cannot confess against a release that was never chosen).

The audience is NAMED, not computed: the human named the harmed in the
correction, and that IS the authority — so no criteria graph walk runs, and
the Recipients are built from the harmed members' REAL membership rows so
`seal_assessment` derives a real digest and real traces from real evidence.
"""
import json
import pathlib
import sys
import threading
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import psycopg  # noqa: E402
from packages.spine import worker  # noqa: E402
from packages.spine.notify import confession as confession_mod  # noqa: E402
from packages.spine.notify.cascade import plan_channels  # noqa: E402
from packages.spine.notify.compose import (  # noqa: E402
    compose_notice, record_approval)
from packages.spine.notify.confession import (  # noqa: E402
    URGENCY_FLOOR, _bound_snapshot_id, authorize_confession_send,
    compose_and_approve_confession, confession_reach,
    mint_correction_audience)
from packages.spine.notify.correction import (  # noqa: E402
    HarmWithoutApprovedNotice, issue_correction)
from packages.spine.notify.dispatch import (  # noqa: E402
    EpochStale, claim_for_send, proceed_to_wire)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.notify.reassess import reassess_notice  # noqa: E402
from packages.spine.notify.restore_reach import (  # noqa: E402
    open_restore_reach_tasks)
from packages.spine.notify.send import run_send  # noqa: E402
from packages.spine.notify.token import issue_token  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T = db_util.TENANT
#: ~4 days behind the real wall clock. `spine.memberships` refuses an `as_of`
#: in the FUTURE (0051's belief trigger: a source cannot claim freshness from
#: the future), so the fixture's evidence must be stamped in the PAST. Fixed
#: rather than dynamic, mirroring the sibling `test_correction`; time only
#: carries this further into the past, never toward the refusal.
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
_NA1_AUTHORIZER = {"operator_id": "00000000-0000-4000-8000-0000000000a1",
                   "handle": "ops-lead"}
RELEASE = "confession-graph/v1"
#: A SECOND ratified world, seeded on demand by the witness that needs two.
#: Ratified strictly later than `RELEASE`, so `_release_in_force` moves to it
#: — which is what makes the two lineages able to disagree about the release.
SECOND_RELEASE = "confession-graph/v2"
#: The fixture campus's own clock — the quiet-hours window is evaluated in it
#: (Q-31), so the C1c wire witnesses set it exactly as `test_cascade_wire`
#: does rather than leaving it NULL.
TZ = "America/Los_Angeles"
#: **THE CALLER'S OWN EXPIRY, AND IT IS DELIBERATELY NOT SEVEN DAYS.** Canon
#: names §5.6's triad leg (`owner · approval · expiry/next-update`) and never
#: names a confession's duration, so C1c REQUIRES one and defaults nothing
#: (the D6 lesson). Two days is this witness's choice, not a law — its whole
#: job is to be distinguishable from `send.py`'s unratified 7-day seed, so a
#: witness can tell a chosen expiry from a defaulted one. Computed against
#: the REAL clock because the value must still be in the future when it is
#: written (`NOW` above is four days in the past by design).
EXPIRY = datetime.now(timezone.utc) + timedelta(days=2)


class SmsAdapter:
    """The wire seam `test_cascade_wire` drives with — no provider exists in
    this repo, so what a witness can see is the endpoint the worker handed
    over and the reference it recorded."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class EmailAdapter:
    """The FALLBACK seam (`notify/email.py`'s shape). Its returned id
    means the ESP ACCEPTED the message — §5.6a's `dispatched` rung, not
    the recipient MX's 250 — which is exactly what the tally must not
    read as reach."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append(endpoint)
        return f"SES-{client_ref[:8]}"


class Confession(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (C1a)',"
                "'2026-08-10','the confession campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (T, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"conf"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class,"
                " provenance) VALUES (%s,%s,%s,'space-corr-1','space',"
                "'Confession Hall','asserted_fact','{\"source_document\":"
                "\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                (T, RELEASE, cls.ontology))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    _n = 0

    def _seed_member(self, ref):
        """A real, non-superseded residence membership at Confession Hall —
        the evidence a confession Recipient is built from. `as_of` is in the
        past so 0051's belief trigger accepts the row."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at)"
                " VALUES (%s,%s,'space-corr-1','residence',%s,'sis.housing',"
                "%s,%s)",
                (T, ref, NOW - timedelta(days=30), NOW - timedelta(hours=1),
                 NOW))

    def _a_signed_notice(self, bystanders=0):
        """Walk a real card to an APPROVED notice — the guidance a confession
        corrects. Returns (card, notice_id, corrected_snapshot_id, harmed_ref)
        where `harmed_ref` really lives in the audience the notice reached.

        `bystanders` seeds EXTRA residents of the same building (refs
        `f"{harmed_ref}-b{i}"`), so the harming notice's audience is strictly
        LARGER than the harmed set. Without them "the confession reaches
        exactly the harmed" is a claim about a one-person world, where
        everyone is the harmed person and no narrowing can be observed."""
        type(self)._n += 1
        ref = f"corr-{self._n:03d}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T,))
            card = str(cur.fetchone()[0])
        self._seed_member(ref)
        for i in range(bystanders):
            self._seed_member(f"{ref}-b{i}")
        d = assess_and_draft(self.conn, tenant_id=T, card_id=card,
                             entities=["space-corr-1"], owner_ref="ops-lead",
                             now=NOW)
        record_approval(self.conn, tenant_id=T, notice_id=d["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Confession Hall")
        with self.conn.cursor() as cur:
            # the snapshot the human actually signed — the mint's borrow source
            cur.execute(
                "SELECT (a.artifact->>'snapshot_id') FROM spine.approvals a "
                "JOIN spine.notices n ON n.tenant_id=a.tenant_id "
                "  AND n.approval_id=a.approval_id "
                "WHERE n.notice_id=%s", (d["notice_id"],))
            corrected_snap = cur.fetchone()[0]
        return card, d["notice_id"], corrected_snap, ref

    def _ratify_second_release(self):
        """Ratify a SECOND graph release for this campus, carrying the same
        building. `_release_in_force` is `ORDER BY ratified_at DESC`, so a
        later ratification is what the next assessment walks."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (C1b cure)',"
                "'2026-08-11','the second confession world') "
                "ON CONFLICT DO NOTHING", (SECOND_RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (T, SECOND_RELEASE, self.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"conf2"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,'space-corr-1',"
                "'space','Confession Hall','asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                (T, SECOND_RELEASE, self.ontology))

    def _borrowed(self, snapshot_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT graph_release_ref, criteria_version, "
                        "threshold_versions FROM spine.impact_snapshots "
                        "WHERE snapshot_id=%s", (snapshot_id,))
            return cur.fetchone()

    # ── the WHO: exactly the harmed, resolved through the send shield ──
    def test_the_confession_names_exactly_the_harmed(self):
        card, notice, _snap, ref = self._a_signed_notice()
        sid = mint_correction_audience(
            self.conn, tenant_id=T, card_id=card, corrected_notice_id=notice,
            harmed_recipients=[ref, ref])  # named twice → still ONE person
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_count, inclusion_traces FROM "
                        "spine.impact_snapshots WHERE snapshot_id=%s", (sid,))
            count, traces = cur.fetchone()
        self.assertEqual(count, 1, "recipient_count is the DEDUPED harmed "
                         "count — one person named twice is one recipient")
        # THE SEND WORKER'S OWN SHIELD WALK (send.py:248-256): the sealed
        # traces carry NO person, only reason_refs — resolving them back
        # through the guarded mirror must land on EXACTLY the harmed people.
        refs = sorted({r for t in traces for r in t.get("reason_refs", ())})
        self.assertTrue(refs, "the sealed traces carry no membership refs — "
                        "there is nothing for the send worker to resolve")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT DISTINCT member_ref FROM spine.memberships WHERE "
                "tenant_id=%s AND membership_id = ANY(%s::uuid[]) UNION "
                "SELECT DISTINCT member_ref FROM spine.declared_dependencies "
                "WHERE tenant_id=%s AND dep_id = ANY(%s::uuid[])",
                (T, refs, T, refs))
            walked = {m for (m,) in cur.fetchall()}
        self.assertEqual(walked, {ref}, "the sealed traces resolve to "
                         "someone OTHER than exactly the harmed person")

    # ── the AGAINST-WHAT: the exact signed guidance (the covenant) ──
    def test_the_confession_borrows_the_harming_notices_release(self):
        card, notice, corrected_snap, ref = self._a_signed_notice()
        sid = mint_correction_audience(
            self.conn, tenant_id=T, card_id=card, corrected_notice_id=notice,
            harmed_recipients=[ref])
        c_release, c_version, c_thr = self._borrowed(sid)
        o_release, o_version, o_thr = self._borrowed(corrected_snap)
        self.assertEqual(c_release, o_release, "the confession was sealed "
                         "against a DIFFERENT graph release than the guidance "
                         "that harmed — the covenant is broken")
        self.assertEqual(c_version, o_version,
                         "a different criteria version than the harm's")
        self.assertEqual(c_thr, o_thr, "the confession invented its own "
                         "threshold context instead of borrowing the harm's "
                         "— a threshold retuned between the two would be "
                         "undetectable in the sealed row")

    # ── the FAIL-LOUD: no membership → refuse, and seal NOTHING ──
    def test_a_harmed_member_with_no_membership_FAILS_LOUD(self):
        card, notice, _snap, ref = self._a_signed_notice()
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.impact_snapshots WHERE "
                        "card_id=%s", (card,))
            before = cur.fetchone()[0]
        ghost = f"corr-ghost-{self._n:03d}"  # named harmed, but never a member
        with self.assertRaises(ValueError) as caught:
            mint_correction_audience(
                self.conn, tenant_id=T, card_id=card,
                corrected_notice_id=notice, harmed_recipients=[ref, ghost])
        # ~~self.assertIn(ghost, str(caught.exception),
        #               "the refusal does not name the unreachable harmed "
        #               "member — a silent drop is exactly what it forbids")~~
        # — RETIRED 2026-09-24 (U2i, door 4479 A1): no refusal names a ref;
        # the operator has their own input in front of them. It COUNTS the
        # unreachable instead, and names neither person.
        said = str(caught.exception)
        self.assertEqual([r for r in (ghost, ref) if r in said], [],
                         "the refusal names a ref")
        self.assertTrue(said.startswith("1 of the named harmed members "),
                        "the refusal does not count the unreachable harmed "
                        "member — a silent drop is exactly what it forbids")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.impact_snapshots WHERE "
                        "card_id=%s", (card,))
            self.assertEqual(cur.fetchone()[0], before,
                             "it refused but STILL sealed a confession — a "
                             "partial audience in an immutable row is the "
                             "silent drop wearing a refusal's clothes")

    # ── the UNSIGNED: no approved snapshot → refuse ──
    def test_confessing_against_unsigned_guidance_is_refused(self):
        type(self)._n += 1
        ref = f"corr-{self._n:03d}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T,))
            card = str(cur.fetchone()[0])
        self._seed_member(ref)
        d = assess_and_draft(self.conn, tenant_id=T, card_id=card,
                             entities=["space-corr-1"], owner_ref="ops-lead",
                             now=NOW)  # a DRAFT — never approved by a human
        with self.assertRaises(ValueError) as caught:
            mint_correction_audience(
                self.conn, tenant_id=T, card_id=card,
                corrected_notice_id=d["notice_id"], harmed_recipients=[ref])
        self.assertIn("approved", str(caught.exception).lower(),
                      "a confession against guidance no human signed must "
                      "refuse — there is no chosen release to seal against")

    # ── the IMMUTABLE row: the reason every refusal above exists ──
    def test_the_sealed_confession_cannot_be_corrected(self):
        card, notice, _snap, ref = self._a_signed_notice()
        sid = mint_correction_audience(
            self.conn, tenant_id=T, card_id=card, corrected_notice_id=notice,
            harmed_recipients=[ref])
        for sql in ("UPDATE spine.impact_snapshots SET recipient_count=99 "
                    "WHERE snapshot_id=%s",
                    "DELETE FROM spine.impact_snapshots WHERE snapshot_id=%s"):
            with self.subTest(op=sql.split()[0]):
                with self.conn.cursor() as cur:
                    with self.assertRaises(psycopg.errors.RaiseException):
                        cur.execute(sql, (sid,))

    # ═══ PIECE C1b — THE CORRECTION-AS-APPROVAL BINDING ═══════════════════
    # `compose_and_approve_confession` drafts the confession's re-notify on a
    # FRESH audience slot and lets the correction's human approve it, binding
    # the approval to EXACTLY the C1a snapshot — never the harming notice's,
    # never something newer that raced onto the card between C1a and now.

    def _confession_snapshot(self, card, notice, ref):
        """C1a: seal the harmed person into an immutable snapshot, borrowing
        the harming notice's signed release. This is what C1b must bind."""
        return mint_correction_audience(
            self.conn, tenant_id=T, card_id=card, corrected_notice_id=notice,
            harmed_recipients=[ref])

    def _bound_snapshot(self, notice_id):
        """The snapshot the notice's approval ACTUALLY bound — notice →
        approval → the artifact the approver signed (send.py's own join)."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT a.artifact->>'snapshot_id' FROM spine.notices n "
                "JOIN spine.approvals a ON a.tenant_id=n.tenant_id "
                "  AND a.approval_id=n.approval_id WHERE n.notice_id=%s",
                (notice_id,))
            row = cur.fetchone()
            return row[0] if row else None

    def _newest_snapshot(self, card):
        """The card's newest snapshot READ ACROSS BOTH LINEAGES — what a
        lineage-blind derive WOULD bind. Kept exactly as `record_approval`
        read it before 0086, because it is the precondition every witness
        below needs: 'the wrong answer was genuinely available here'."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT snapshot_id FROM spine.impact_snapshots "
                        "WHERE tenant_id=%s AND card_id=%s "
                        "ORDER BY created_at DESC, snapshot_id DESC LIMIT 1",
                        (T, card))
            return str(cur.fetchone()[0])

    def _newest_in_lineage(self, card, harm_correction):
        """`record_approval`'s EXACT derivation since 0086 — the newest
        snapshot of ONE lineage, which is the snapshot it will bind."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT snapshot_id FROM spine.impact_snapshots "
                        "WHERE tenant_id=%s AND card_id=%s "
                        "AND harm_correction=%s "
                        "ORDER BY created_at DESC, snapshot_id DESC LIMIT 1",
                        (T, card, harm_correction))
            return str(cur.fetchone()[0])

    def _ordinary_assessment(self, card):
        """An ORDINARY §5.5 assessment sealing on this card — a graph walk
        over the building, which is what a reassessment during a live
        incident is. Returns (snapshot_id, notice_id)."""
        d = assess_and_draft(self.conn, tenant_id=T, card_id=card,
                             entities=["space-corr-1"], owner_ref="ops-lead",
                             now=NOW)
        return d["snapshot_id"], d["notice_id"]

    def _count(self, snapshot_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_count FROM spine.impact_snapshots "
                        "WHERE snapshot_id=%s", (snapshot_id,))
            return cur.fetchone()[0]

    def _card_counts(self, card):
        """Every row class this act can create, counted DIRECTLY on the card
        — never through a notices join.

        **A STRANDED APPROVAL OR A STRANDED STAGING ROW MUST SCORE.** The
        rollback witness's whole promise is that a refused confession leaves
        NOTHING, and a count scoped through `spine.notices` cannot see a row
        whose notice was rolled away — it would report success for exactly
        the residue it exists to catch."""
        with self.conn.cursor() as cur:
            counts = []
            for table in ("notices", "audiences", "approvals",
                          "event_staging"):
                cur.execute(f"SELECT count(*) FROM spine.{table} "
                            "WHERE tenant_id=%s AND card_id=%s", (T, card))
                counts.append(cur.fetchone()[0])
        return tuple(counts)

    def _outbox_for(self, notice_id):
        """A real send authorization for an approved notice: its approval's
        `case` token (the fence pins the LIVE token list) plus a pending item
        on §5.7's outbox rail."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT approval_id FROM spine.notices WHERE "
                        "tenant_id=%s AND notice_id=%s", (T, notice_id))
            approval = str(cur.fetchone()[0])
        issue_token(self.conn, tenant_id=T, approval_id=approval, kind="case")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T, json.dumps({"notice_id": str(notice_id)})))
            return str(cur.fetchone()[0])

    def _drive(self, outbox, claimant):
        """Claim and run §5.7's compare-and-proceed fence; return the
        outbox state the authorization ended in."""
        claim_for_send(self.conn, tenant_id=T, outbox_id=outbox,
                       claimant=claimant, lease_seconds=60)
        proceed_to_wire(self.conn, tenant_id=T, outbox_id=outbox,
                        claimant=claimant)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id=%s",
                        (outbox,))
            return cur.fetchone()[0]

    # ═══ THE LINEAGE SPLIT — one card, two kinds of "newest" ═══════════════
    # C1a is the first thing in this system to seal a SECOND snapshot on one
    # card, and every "the card's NEWEST snapshot" read in the repo was
    # written when a card had exactly one lineage. Both consequences below
    # were proved at ZERO CONCURRENCY — no race, no interleaving, two
    # sequential acts in one process — so neither is cured by a lock.

    # ── P1-1: an ORDINARY approval must bind the ORDINARY audience ──
    def test_an_ordinary_approval_binds_ITS_OWN_lineage_not_the_confessions(self):
        """**THE FALSEHOOD THE SPLIT EXISTS TO STOP.** Draft an ordinary
        notice over a building, mint a confession naming the handful we
        harmed, then let a human approve the ORDINARY notice.
        `record_approval` derives the card's newest snapshot — which is now
        the CONFESSION — so the approver is shown the harmed handful while
        the notice's audience is the whole building. Nothing downstream can
        catch it: `send.py`'s count belt compares the signed snapshot to
        itself and balances, and the dispatch fence passes because newest
        still equals signed. Everyone the notice was for goes unreached, and
        a permanent, sealed record says a named human approved reaching
        them."""
        card, notice, _snap, ref = self._a_signed_notice()
        type(self)._n += 1
        self._seed_member(f"corr-{self._n:03d}")   # the building is bigger
        ordinary_snap, ordinary_notice = self._ordinary_assessment(card)
        conf = self._confession_snapshot(card, notice, ref)
        # The two preconditions that make this a REAL falsehood, asserted
        # rather than assumed: the confession IS the card's newest snapshot
        # (so a lineage-blind derive would genuinely bind it), and it names
        # strictly fewer people than the notice is for (so binding it hides
        # someone).
        self.assertEqual(self._newest_snapshot(card), conf,
                         "precondition: the confession must be newest")
        self.assertGreater(self._count(ordinary_snap), self._count(conf),
                           "precondition: the ordinary audience must be the "
                           "larger one, or nobody goes unreached")
        record_approval(self.conn, tenant_id=T, notice_id=ordinary_notice,
                        approver_ref="dean-rivera",
                        reason="the outage affects the whole hall")
        self.assertEqual(self._bound_snapshot(ordinary_notice), ordinary_snap,
                         "an ORDINARY approval bound the CONFESSION's "
                         "audience: the people this notice is for are never "
                         "reached, and the sealed record says a named human "
                         "approved reaching them")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT a.artifact->>'recipient_count' FROM spine.approvals a "
                "JOIN spine.notices n ON n.approval_id=a.approval_id "
                "  AND n.tenant_id=a.tenant_id WHERE n.notice_id=%s",
                (ordinary_notice,))
            shown = int(cur.fetchone()[0])
        self.assertEqual(shown, self._count(ordinary_snap),
                         "the approver was SHOWN the confession's count over "
                         "an ordinary send — what a human sees and what the "
                         "approval binds must be one audience")

    # ── P1-2: the lawful confession must not be stranded FOREVER ──
    def test_an_ordinary_reassessment_does_not_STRAND_the_approved_confession(self):
        """**THE SECOND CONSEQUENCE, AND IT IS PERMANENT.** A confession
        approved against its own snapshot is bound to it immutably
        (`spine.approvals` is INSERT-only). The dispatch fence re-derives
        the card's newest assessment and demands it still equals the signed
        one — so the moment ANY ordinary reassessment seals on that card,
        newest moves, signed cannot follow, and the one notice canon says
        must never wait (ARCHITECTURE.md:635-641) is undeliverable forever.

        No race: the ordinary seal lands BEFORE the claim, so claim and wire
        agree with each other and it is the fence's own leg that refuses."""
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        cnotice = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=conf,
            approver_ref="dean-rivera", reason="reaching the harmed now",
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        outbox = self._outbox_for(cnotice)
        ordinary, _ = self._ordinary_assessment(card)
        self.assertEqual(self._newest_snapshot(card), ordinary,
                         "precondition: the ordinary seal must be newest")
        self.assertEqual(self._drive(outbox, "worker-confession"), "executed",
                         "an ordinary reassessment stranded the confession "
                         "at the fence — the notice that must never wait is "
                         "now permanently undeliverable")

    def test_a_confession_sealing_does_not_STRAND_the_ordinary_notice(self):
        """The same leg the other way round: minting a confession must not
        brick the guidance it corrects. It did — the confession became the
        card's newest snapshot the instant C1a sealed, so every ordinary
        notice already signed on that card failed the fence's
        signed-snapshot leg from that moment on. A correction that silences
        the guidance it corrects is not a correction."""
        card, notice, _snap, ref = self._a_signed_notice()
        outbox = self._outbox_for(notice)
        conf = self._confession_snapshot(card, notice, ref)
        self.assertEqual(self._newest_snapshot(card), conf,
                         "precondition: the confession must be newest")
        self.assertEqual(self._drive(outbox, "worker-ordinary"), "executed",
                         "a confession sealing bricked the ordinary notice's "
                         "own send")

    # ═══ THE DISPATCH-TIME STRANDING — a sibling act is not an epoch ══════
    # The lineage split cured the CROSS-lineage reads; what it left standing
    # was the fence reading NEWEST-IN-LINEAGE for a confession, where the two
    # snapshots are not two versions of one audience but two INDEPENDENT
    # human acts. Both witnesses below run at zero concurrency.

    def test_a_SECOND_confession_does_not_STRAND_the_approved_FIRST_one(self):
        """**THE RETRY DOOR THE C1b DOCSTRING PRESCRIBES, WALKED — AND IT
        KILLED THE NOTICE THAT WAS ALREADY APPROVED.** C1b's own terminal-
        refusal note says the path forward after a refusal is *"to mint a
        fresh audience through C1a and call this again"*. So: approve one
        confession, then mint a second audience — a BARE C1a mint, nothing
        approved, no notice, no ceremony. The first confession's fence leg
        re-derived the newest snapshot of the confession lineage, found the
        new mint, and refused FOREVER: `approvals` and `impact_snapshots`
        are INSERT-only, so `signed_snapshot_id` can never follow, and
        dispatch has no dead-letter page to say so. The machine quietly
        vetoed a named human's approved confession — ARCHITECTURE.md:630
        (*"delay is never a quiet veto"*) and :680 (a held harm_correction
        pages)."""
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        cnotice = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=conf,
            approver_ref="dean-rivera", reason="reaching the harmed now",
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        outbox = self._outbox_for(cnotice)
        second = self._confession_snapshot(card, notice, ref)  # a BARE mint
        self.assertNotEqual(second, conf)
        self.assertEqual(self._newest_in_lineage(card, True), second,
                         "precondition: the second mint must be the newest "
                         "of the confession lineage, or the fence's leg was "
                         "never asked the question that strands")
        self.assertEqual(self._drive(outbox, "worker-confession"), "executed",
                         "minting a second confession audience STRANDED the "
                         "first one's approved re-notify — permanently, "
                         "silently, and the retry its own docstring "
                         "prescribes is what did it")

    def test_two_sibling_confessions_DISPATCH_INDEPENDENTLY(self):
        """Sibling confessions are two human acts, not two epochs of one:
        each was sealed against its own named harm and approved by a named
        human, and neither is the other's supersession. Both fly."""
        card, notice, _snap, ref = self._a_signed_notice()
        c1 = self._confession_snapshot(card, notice, ref)
        n1 = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=c1,
            approver_ref="dean-rivera", reason="the first harmed set",
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        box1 = self._outbox_for(n1)
        c2 = self._confession_snapshot(card, notice, ref)
        n2 = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=c2,
            approver_ref="dean-rivera", reason="a second harmed set, named",
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        box2 = self._outbox_for(n2)
        self.assertEqual(self._drive(box2, "worker-conf-2"), "executed",
                         "the NEWER confession could not dispatch")
        self.assertEqual(self._drive(box1, "worker-conf-1"), "executed",
                         "the EARLIER confession was vetoed by its sibling — "
                         "a second human act read as this one's staleness")

    def test_the_confession_dispatches_ANCHORED_TO_ITS_OWN_signed_world(self):
        """**TWO LINEAGES DISAGREEING ABOUT THE RELEASE, TODAY** — the case
        both release-leg comments called a future one. A confession BORROWS
        the corrected notice's signed release (the C1a covenant), so the
        moment a new graph release is ratified and the ordinary lineage
        moves on, a LATER confession minted against the new world carries a
        different release than the one this notice signed. The approved
        confession must still fly, anchored to its OWN signed world: its
        audience was sealed at mint and cannot drift, so there is nothing
        for a newest-read to guard here."""
        card, notice, _snap, ref = self._a_signed_notice()      # harmed under v1
        conf = self._confession_snapshot(card, notice, ref)     # borrows v1
        cnotice = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=conf,
            approver_ref="dean-rivera", reason="reaching the harmed now",
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        outbox = self._outbox_for(cnotice)
        self._ratify_second_release()
        # the ORDINARY lineage moves into the new world and is signed there
        ord_snap, ord_notice = self._ordinary_assessment(card)
        record_approval(self.conn, tenant_id=T, notice_id=ord_notice,
                        approver_ref="dean-rivera",
                        reason="the outage, reassessed under the new release")
        # …and a LATER confession, minted against THAT signed guidance,
        # borrows the NEW release — so the confession lineage's newest and
        # this notice's signed seal now disagree about the world.
        later = mint_correction_audience(
            self.conn, tenant_id=T, card_id=card,
            corrected_notice_id=ord_notice, harmed_recipients=[ref])
        self.assertEqual(self._borrowed(conf)[0], RELEASE)
        self.assertEqual(self._borrowed(later)[0], SECOND_RELEASE)
        self.assertEqual(self._borrowed(ord_snap)[0], SECOND_RELEASE,
                         "precondition: the ordinary lineage must have moved "
                         "to the new release, or the two lineages agree and "
                         "this witness proves nothing")
        self.assertEqual(self._newest_in_lineage(card, True), later,
                         "precondition: the newer confession must be newest "
                         "of its lineage")
        self.assertEqual(self._drive(outbox, "worker-two-worlds"), "executed",
                         "the confession was refused for holding the world "
                         "it was signed under — the release leg re-derived "
                         "someone else's world instead of anchoring to the "
                         "signed seal's own")

    # ── the FREEZE: canon's two-person ceremony is UNBUILT (:695) ──
    def test_a_confession_under_an_ACTIVE_SEND_FREEZE_is_REFUSED(self):
        """Canon (ARCHITECTURE.md:695-698): the kill switch blocks new
        campaigns and *"a correction of an active notice's content stays
        available"* — **BUT under an active send-freeze a correction
        requires TWO-PERSON approval (product ruling 184), because the freeze exists
        precisely for the compromised-approver / channel-hijack case the
        single-approver carve-out would otherwise re-open.**

        This piece approves on ONE human's authority, and the two-person
        ceremony does not exist in this repo. Under a live freeze the only
        honest act is to refuse and NAME what is missing — the pilot
        posture: refuse now, build the ceremony after. Sending on one
        signature is exactly what the freeze was thrown to stop."""
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        before = self._card_counts(card)
        set_freeze(self.conn, actor_ref="dean-rivera",
                   reason="a channel hijack is suspected", frozen=True,
                   tenant_id=T)
        try:
            with self.assertRaises(ValueError) as caught:
                compose_and_approve_confession(
                    self.conn, tenant_id=T, card_id=card,
                    confession_snapshot_id=conf, approver_ref="dean-rivera",
                    reason="this must not fly on one signature",
                    authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
            said = str(caught.exception)
            self.assertIn("two-person", said.lower(),
                          "the refusal does not name the ceremony that is "
                          "missing — a refusal nobody can act on is a dead "
                          "end wearing a guard's clothes")
            self.assertIn("695", said,
                          "the refusal does not cite the canon line it obeys")
        finally:
            set_freeze(self.conn, actor_ref="dean-rivera",
                       reason="the investigation closed", frozen=False,
                       tenant_id=T)
        self.assertEqual(self._card_counts(card), before,
                         "the refused confession left rows behind — a guard "
                         "that persists half an act is worse than none")

    def test_a_freeze_thrown_MID_ACT_refuses_and_rolls_the_WHOLE_act_back(self):
        """**THE FREEZE READ WAS CHECK-THEN-ACT, AND §5.7 ALREADY NAMED
        THAT CLASS: *"checks without a fence are a race, not a lock."***
        The switches are read ONCE at the top of the transaction; a freeze
        committing after that read let a SINGLE-APPROVER confession COMMIT
        under a live freeze. The wire refuses it — but the forbidden
        artifact EXISTS: approved, permanent (`approvals` is INSERT-only),
        and ready to fly the moment the freeze lifts, on exactly the one
        signature the freeze was thrown to distrust.

        **WHICH GUARD THIS NOW MEASURES (door 4, honestly re-scoped):**
        since cure 3 the freeze thrown HERE — after compose, before the
        approval — is caught by `record_approval`'s approval-side read,
        which PREEMPTS C1b's pre-COMMIT re-check on this timing. The
        pre-COMMIT re-check has its own witness (the freeze thrown AFTER
        the approval lands, at `_bound_snapshot_id`), so no guard's proof
        is deleted in silence. What this witness pins: the refusal fires
        mid-act, tells the truth for THIS caller (the whole act rolls
        back), and leaves nothing behind.

        The switch is thrown from a SECOND connection INSIDE the act — no
        thread, no interleaving, which is what makes it a measurement
        rather than a flake."""
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        before = self._card_counts(card)
        other = psycopg.connect(db_util.DSN, autocommit=True)
        real = confession_mod.record_approval

        def throw_the_freeze_then_approve(*a, **kw):
            with other.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T,))
            set_freeze(other, actor_ref="dean-rivera",
                       reason="a channel hijack, discovered mid-act",
                       frozen=True, tenant_id=T)
            return real(*a, **kw)

        try:
            with mock.patch.object(confession_mod, "record_approval",
                                   throw_the_freeze_then_approve):
                with self.assertRaises(ValueError) as caught:
                    compose_and_approve_confession(
                        self.conn, tenant_id=T, card_id=card,
                        confession_snapshot_id=conf,
                        approver_ref="dean-rivera",
                        reason="this must never commit under a live freeze",
                        authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
            said_mid = str(caught.exception)
            self.assertIn("two-person", said_mid.lower(),
                          "the refusal does not name the ceremony that is "
                          "missing")
            self.assertIn("rolled back whole", said_mid,
                          "door 4's F1 (seated HERE by door 5 — cure 4 "
                          "mis-pasted this into the direct witness): from "
                          "INSIDE the confession act the refusal must name "
                          "the fate that is true HERE, and the total-"
                          "rollback assertion below proves exactly that — "
                          "the message may not claim otherwise")
            self.assertNotIn("the draft stays a draft", said_mid,
                             "door 4's F1: no unconditional one-caller "
                             "fate in a two-caller refusal")
        finally:
            set_freeze(other, actor_ref="dean-rivera",
                       reason="the investigation closed", frozen=False,
                       tenant_id=T)
            other.close()
        self.assertEqual(self._card_counts(card), before,
                         "a confession COMMITTED under a freeze thrown "
                         "mid-act — the rollback must be total, or the "
                         "artifact the freeze exists to prevent survives it")

    # ── the URGENCY FLOOR: a floor is not a ceiling ──
    def test_the_urgency_FLOOR_admits_critical_and_refuses_below_it(self):
        """Canon (ARCHITECTURE.md:636-641) says a harm_correction *"is
        urgency-classed at issuance with a safety FLOOR"* — it names a FLOOR
        and never names the class that sits on it. The first version of this
        piece hard-coded `urgent` and its own docstring called that "THE
        CLASS", quoting the word "floor" in the paragraph that contradicted
        it: a confession about something WORSE than urgent could not be
        recorded as what it was. `critical` is above the floor and lands;
        `routine` and `elevated` are below it and are refused before
        anything at all persists."""
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        before = self._card_counts(card)
        for below in ("routine", "elevated"):
            with self.subTest(urgency=below):
                with self.assertRaises(ValueError) as caught:
                    compose_and_approve_confession(
                        self.conn, tenant_id=T, card_id=card,
                        confession_snapshot_id=conf,
                        approver_ref="dean-rivera",
                        reason="below the floor", urgency=below,
                        authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
                self.assertIn("floor", str(caught.exception).lower(),
                              "the refusal does not name the floor it is "
                              "enforcing")
                self.assertEqual(self._card_counts(card), before,
                                 "a below-floor confession persisted rows — "
                                 "the check must refuse before the "
                                 "transaction opens")
        self.assertNotIn("elevated", URGENCY_FLOOR,
                         "the floor admits a class canon places BELOW the "
                         "safety line")
        cnotice = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=conf,
            approver_ref="dean-rivera", reason="a life is at risk",
            urgency="critical",
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        with self.conn.cursor() as cur:
            cur.execute("SELECT urgency, harm_correction FROM spine.notices "
                        "WHERE notice_id=%s", (cnotice,))
            self.assertEqual(cur.fetchone(), ("critical", True),
                             "the floor became a ceiling — a confession "
                             "about something worse than urgent could not "
                             "be classed as what it is")

    # ── the guard reads the BOUND value, never a re-derivation ──
    def test_the_guard_reads_the_BOUND_snapshot_never_a_RE_DERIVATION(self):
        """The guard asks "did this approval bind the confession?", and a
        guard that answered by RE-RUNNING the derivation would compare the
        derivation to itself and agree with whatever it produced — the
        self-referential shape §5.7's epoch was cured of. Bind S1, seal a
        newer S2, and demand the helper still says S1."""
        card, notice, s1, _ref = self._a_signed_notice()
        s2, _ = self._ordinary_assessment(card)
        self.assertNotEqual(s1, s2)
        self.assertEqual(self._newest_in_lineage(card, False), s2,
                         "precondition: S2 must be the newer seal in the "
                         "same lineage, or a re-derivation would agree by "
                         "accident")
        with self.conn.cursor() as cur:
            self.assertEqual(_bound_snapshot_id(cur, T, notice), s1,
                             "the guard re-DERIVED instead of reading what "
                             "the approval BOUND")
            # a notice that does not exist is NOT a match, and must not
            # crash untyped inside a guard whose contract is a refusal.
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T,))
            self.assertIsNone(
                _bound_snapshot_id(cur, T, str(cur.fetchone()[0])),
                "a notice_id that names nothing reported a bound snapshot")

    # ── the BINDING: approved, and bound to EXACTLY the confession ──
    def test_the_confession_approval_binds_EXACTLY_the_confession_snapshot(self):
        card, notice, harming_snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        self.assertNotEqual(conf, harming_snap, "C1a should seal a NEW "
                            "snapshot, not reuse the harming notice's")
        cnotice = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=conf,
            approver_ref="dean-rivera",
            reason="we misdirected residents; telling the harmed now",
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, urgency FROM spine.notices WHERE "
                        "notice_id=%s", (cnotice,))
            state, urgency = cur.fetchone()
        self.assertEqual(state, "approved", "the confession notice never "
                         "reached approved")
        self.assertEqual(self._bound_snapshot(cnotice), conf,
                         "the approval bound a DIFFERENT snapshot than the "
                         "confession's — the covenant is broken")
        self.assertNotEqual(self._bound_snapshot(cnotice), harming_snap,
                            "the confession bound the HARMING notice's "
                            "audience, not the harmed people's")
        # the urgency-class choice, pinned: the safety FLOOR is `urgent`
        # (canon U4's safety class), not None/elevated (below) or critical
        # (above the floor).
        self.assertEqual(urgency, "urgent", "a harm_correction is "
                         "urgency-classed at a safety floor (canon:638)")

    # ── the AUTHORITY: the correction's human, sealed in notice.approved ──
    def test_the_approver_and_reason_are_the_correction_humans_sealed(self):
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        reason = "the room range was wrong; the harmed are owed this first"
        cnotice = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=conf,
            approver_ref="dean-rivera", reason=reason,
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        fold_staging(self.conn, tenant_id=T)
        with self.conn.cursor() as cur:
            # the sealed notice.approved event names the HUMAN, not a machine
            cur.execute(
                "SELECT actor_type, actor_ref FROM spine.events WHERE "
                "card_id=%s AND literal='notice.approved' AND "
                "payload->>'notice_id'=%s", (card, cnotice))
            self.assertEqual(cur.fetchone(), ("human", "dean-rivera"),
                             "the confession's approval was not sealed to the "
                             "correction's named human")
            # the approval row carries THAT human + reason, and the notice is
            # OWNED by them (§5.6's triad: owner · approval · expiry)
            cur.execute(
                "SELECT a.approver_ref, a.reason, n.owner_ref FROM "
                "spine.approvals a JOIN spine.notices n ON "
                "n.approval_id=a.approval_id AND n.tenant_id=a.tenant_id "
                "WHERE n.notice_id=%s", (cnotice,))
            self.assertEqual(cur.fetchone(),
                             ("dean-rivera", reason, "dean-rivera"))

    # ── the DELIVERY tie to piece A: safety_adjacent ⇒ never held ──
    def test_the_confession_notice_is_safety_adjacent_so_A_never_holds_it(self):
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        cnotice = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=conf,
            approver_ref="dean-rivera", reason="reaching the harmed now",
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        with self.conn.cursor() as cur:
            cur.execute("SELECT safety_adjacent FROM spine.notices WHERE "
                        "notice_id=%s", (cnotice,))
            self.assertTrue(cur.fetchone()[0], "the confession notice does "
                            "not carry safety_adjacent — piece A would let "
                            "the comfort feature hold it")
        # THE TIE TO A: piece A's plan_channels holds a routine notice at
        # 2:14 AM but NEVER a safety_adjacent one — so the flag above IS the
        # never-held delivery. Same clock, flag flipped, is the control.
        night = datetime(2026, 8, 7, 9, 14, tzinfo=timezone.utc)  # 02:14 LA
        kw = dict(urgency="routine", channels=("sms", "email"),
                  tenant_timezone="America/Los_Angeles",
                  quiet_hours={"start": "21:00", "end": "08:00"},
                  cascade_window_minutes=15, now=night)
        held = plan_channels(safety_adjacent=False, **kw)
        self.assertIsNotNone(held[0].deferred_until, "the control failed: a "
                             "routine notice at 2:14 AM should be held")
        for p in plan_channels(safety_adjacent=True, **kw):
            self.assertIsNone(p.deferred_until, "piece A held a "
                              "safety_adjacent confession — it must not")
            self.assertFalse(p.refused)

    # ── the FRESH slot: never the harming notice's audience ──
    def test_the_confession_does_not_collide_with_the_harming_audience(self):
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        with self.conn.cursor() as cur:
            cur.execute("SELECT audience_idx FROM spine.notices WHERE "
                        "notice_id=%s", (notice,))
            harming_idx = cur.fetchone()[0]
        cnotice = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=conf,
            approver_ref="dean-rivera", reason="reaching the harmed now",
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        with self.conn.cursor() as cur:
            cur.execute("SELECT audience_idx FROM spine.notices WHERE "
                        "notice_id=%s", (cnotice,))
            conf_idx = cur.fetchone()[0]
        self.assertNotEqual(conf_idx, harming_idx, "the confession reused the "
                            "harming notice's audience slot")
        self.assertGreater(conf_idx, 0, "the confession composed on slot 0 — "
                           "the original notice's own audience")

    # ── the LOAD-BEARING GUARD: a newer snapshot IN THE LINEAGE ⇒ REFUSE ──
    def test_a_newer_snapshot_IN_THE_LINEAGE_makes_the_binding_REFUSE(self):
        """The covenant's whole reason to exist — and 0086 narrows it to
        exactly the case that can still bite.

        **THE SABOTAGE CHANGED CLASS, AND SAYING SO IS THE POINT.** This
        witness used to race an ORDINARY reassessment onto the card, because
        `record_approval` bound the card's newest ANYTHING. That whole class
        is now cured in the schema — an assessment and a confession are
        different lineages, and the two witnesses above prove an ordinary
        seal neither steals the binding nor strands the confession. A
        sabotage that no longer sabotages tests nothing, so this one uses
        the only thing that can still be newer IN THIS LINEAGE: a SECOND
        CONFESSION, sealed between C1a and the approval. Binding it would
        confess to a different set of harmed people.

        **AND THE ROLLBACK IS COUNTED DIRECTLY, NOT THROUGH A NOTICES
        JOIN.** The first version scored it by joining `spine.approvals` to
        `spine.notices` — so a STRANDED approval, or a staged event for a
        notice that no longer exists, was invisible to the very witness
        claiming nothing survived."""
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        intruder = self._confession_snapshot(card, notice, ref)
        self.assertNotEqual(intruder, conf)
        # separate autocommit seals ⇒ a strictly later created_at, so this
        # witness tests the guard and not a clock tie.
        self.assertEqual(self._newest_in_lineage(card, True), intruder,
                         "sabotage precondition: the intruder must be the "
                         "newest snapshot OF THE CONFESSION LINEAGE")
        before = self._card_counts(card)
        with self.assertRaises(ValueError) as caught:
            compose_and_approve_confession(
                self.conn, tenant_id=T, card_id=card,
                confession_snapshot_id=conf, approver_ref="dean-rivera",
                reason="this must never bind the intruder",
                authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        self.assertIn(intruder, str(caught.exception), "the refusal does not "
                      "name the snapshot it wrongly bound")
        self.assertEqual(
            self._card_counts(card), before,
            "the refused confession left rows behind: notices, audiences, "
            "approvals and staged events are counted DIRECTLY on the card, "
            "so a stranded approval or a stranded staging row scores here "
            "even though its notice was rolled away")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.approvals WHERE "
                        "tenant_id=%s AND card_id=%s "
                        "AND artifact->>'snapshot_id'=%s",
                        (T, card, intruder))
            self.assertEqual(cur.fetchone()[0], 0, "an approval bound the "
                             "intruder snapshot — the wrong audience was "
                             "confessed to")

    # ═══ THE LINEAGE'S OWN DOORS — the guards C1b's DOCSTRING carried and
    #     its CODE did not (the C1b cure-3 door). Each law below was
    #     already written in this repo, in words, on a function that only
    #     ONE path went through. ═══════════════════════════════════════════

    # ── the SECOND LOOK is not a confession's (reassess refuses it) ──
    def test_reassess_REFUSES_a_confession_notice(self):
        """**C1b's docstring already stated this law and NOTHING ENFORCED
        IT:** *"a confession notice must never be fed to `reassess.py`"* —
        followed, in the same bullet, by *"no caller does it and no guard
        stops it"*.

        A door drove it end to end. `reassess_notice` re-runs the §5.5
        GRAPH WALK against CURRENT memberships and diffs that graph answer
        against a human's NAMING — which is a different act's audience by
        construction. On `retouch` it CAS-moves the notice out of
        `approved` and clears `approval_id` under a MACHINE actor
        (`system_job` / `notify.reassess`), an edge no statespec Action
        carries; the approver then re-approves, `record_approval` binds the
        newest of the CONFESSION lineage — a SIBLING's snapshot — and the
        sealed record says the dean confessed to the wrong harmed set.

        A confession's audience is sealed at mint and the naming IS the
        authority, so there is no second look to take: the refusal is the
        law, enforced where the function starts."""
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        cnotice = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=conf,
            approver_ref="dean-rivera", reason="reaching the harmed now",
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))

        def state_and_approval():
            with self.conn.cursor() as cur:
                cur.execute("SELECT state, approval_id FROM spine.notices "
                            "WHERE notice_id=%s", (cnotice,))
                return cur.fetchone()

        before = state_and_approval()
        self.assertEqual(before[0], "approved", "precondition: the "
                         "confession must be standing APPROVED, which is "
                         "the only state reassess would act on")
        ordinary_before = self._newest_in_lineage(card, False)
        with self.assertRaises(ValueError) as caught:
            reassess_notice(self.conn, tenant_id=T, card_id=card,
                            notice_id=cnotice, entities=["space-corr-1"],
                            now=NOW)
        said = str(caught.exception).lower()
        self.assertIn("confession", said, "the refusal does not name what "
                      "was fed to it — a refusal that teaches nothing is a "
                      "dead end wearing a guard's clothes")
        self.assertIn("named", said, "the refusal does not name the category "
                      "error (a NAMED audience diffed against a graph walk)")
        self.assertEqual(state_and_approval(), before,
                         "the second look moved an APPROVED confession — a "
                         "machine actor undoing a named human's act")
        self.assertEqual(self._bound_snapshot(cnotice), conf,
                         "the confession's approval no longer binds the "
                         "audience the human named as harmed")
        self.assertEqual(self._newest_in_lineage(card, False), ordinary_before,
                         "the refusal came AFTER the graph walk sealed a "
                         "fresh ordinary snapshot — a confession's second "
                         "look must not compute at all")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "literal='impact.reassessed'", (T, card))
            self.assertEqual(cur.fetchone()[0], 0, "a reassessment of a "
                             "confession is IN the record — the record now "
                             "carries a second look that must never happen")

    # ── the FREEZE rides the APPROVAL, not one function (:695-698) ──
    def test_the_FREEZE_rides_the_APPROVAL_of_a_DIRECTLY_composed_confession(self):
        """**THE TWO-PERSON REQUIREMENT WAS A PROPERTY OF ONE FUNCTION,
        NOT OF THE ACT.** Canon (ARCHITECTURE.md:695-698) requires a
        correction under an active send-freeze to carry TWO-PERSON
        approval, and that ceremony is unbuilt — but the check lived only
        on `compose_and_approve_confession`. `compose_notice(
        harm_correction=True)` + `record_approval` is the same forbidden
        artifact by a second door: an APPROVED confession on ONE
        signature, permanent (`approvals` is INSERT-only), ready to fly
        the moment the freeze lifts. The switch reading now rides the
        approval itself, which is where the single signature lands.

        **AND THE ORDINARY LINEAGE IS DELIBERATELY UNTOUCHED.** Canon
        freezes SENDS; an ordinary approval under a freeze is lawful and
        the WIRE is what refuses it. Blocking it here would invent a law
        canon does not carry — so the ordinary half is witnessed too:
        approved lawfully, then refused at the claim by the same
        switches."""
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        with self.conn.cursor() as cur:
            cur.execute("SELECT COALESCE(MAX(audience_idx),-1)+1 FROM "
                        "spine.audiences WHERE tenant_id=%s AND card_id=%s",
                        (T, card))
            idx = cur.fetchone()[0]
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,%s)", (T, card, idx))
        # the second door, composed exactly as a caller outside C1b would
        cdraft = compose_notice(self.conn, tenant_id=T, card_id=card,
                                audience_idx=idx, owner_ref="dean-rivera",
                                # the correction templates declare
                                # `{campus}` alone — a confession holds
                                # no entity at all (0103).
                                entities=[],
                                urgency="urgent", safety_adjacent=True,
                                harm_correction=True)
        _osnap, odraft = self._ordinary_assessment(card)
        set_freeze(self.conn, actor_ref="dean-rivera",
                   reason="a channel hijack is suspected", frozen=True,
                   tenant_id=T)
        try:
            with self.assertRaises(ValueError) as caught:
                record_approval(self.conn, tenant_id=T, notice_id=cdraft,
                                approver_ref="dean-rivera",
                                reason="one signature under a live freeze",
                                authorized_by=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
            said = str(caught.exception)
            self.assertIn("two-person", said.lower(),
                          "the refusal does not name the ceremony that is "
                          "missing")
            self.assertIn("695", said,
                          "the refusal does not cite the canon line it obeys")
            self.assertIn("kept where an earlier completed act composed",
                          said,
                          "the refusal must name the STANDALONE fate — a "
                          "draft composed by an earlier act is sitting "
                          "right there, and an error message is where a "
                          "reader looks for the truth")
            self.assertNotIn("the draft stays a draft", said,
                             "door 4's F1: the old sentence asserted one "
                             "caller's fate unconditionally and was FALSE "
                             "from inside C1b, where the whole act rolls "
                             "back — the sentence must be true from every "
                             "caller or say nothing")
            # THE ORDINARY HALF: lawful here, refused at the wire.
            self.assertTrue(record_approval(
                self.conn, tenant_id=T, notice_id=odraft,
                approver_ref="dean-rivera",
                reason="ordinary guidance, signed while sends are frozen"),
                "an ordinary approval was blocked by a freeze — canon "
                "freezes SENDS, and inventing a law it does not carry is "
                "the same defect one direction over")
            outbox = self._outbox_for(odraft)
            with self.assertRaises(EpochStale):
                claim_for_send(self.conn, tenant_id=T, outbox_id=outbox,
                               claimant="worker-frozen", lease_seconds=60)
        finally:
            set_freeze(self.conn, actor_ref="dean-rivera",
                       reason="the investigation closed", frozen=False,
                       tenant_id=T)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, approval_id FROM spine.notices "
                        "WHERE notice_id=%s", (cdraft,))
            self.assertEqual(cur.fetchone(), ("draft", None),
                             "the confession was signed under a live freeze "
                             "on one signature — the artifact the freeze "
                             "exists to prevent survives the refusal")
            cur.execute("SELECT count(*) FROM spine.approvals WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "artifact->>'snapshot_id'=%s", (T, card, conf))
            self.assertEqual(cur.fetchone()[0], 0, "an approval bound the "
                             "harmed people's audience under a live freeze")

    # ── the PRE-COMMIT re-check keeps a witness of its own ──
    def test_the_PRE_COMMIT_re_check_catches_a_freeze_thrown_AFTER_approval(self):
        """**A GUARD THAT LANDS EARLIER STEALS THE OLDER GUARD'S WITNESS,
        AND THAT IS A PROOF DELETED IN SILENCE.** Cure 2's mid-act witness
        throws the freeze immediately BEFORE `record_approval`; the
        approval-side check added in cure 3 now refuses exactly there, so
        that witness no longer exercises the pre-COMMIT re-check it was
        written for. Both stay green, and one of them stopped proving
        anything — the shape this module keeps paying for.

        The window the re-check actually owns is LATER: a freeze
        committing after the approval row lands and before this
        transaction commits. Thrown from a second connection at that
        point, with `_bound_snapshot_id` — the next statement after the
        approval — as the seam."""
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        before = self._card_counts(card)
        other = psycopg.connect(db_util.DSN, autocommit=True)
        real = confession_mod._bound_snapshot_id

        def throw_the_freeze_then_read(*a, **kw):
            with other.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T,))
            set_freeze(other, actor_ref="dean-rivera",
                       reason="a channel hijack, discovered after the "
                              "signature", frozen=True, tenant_id=T)
            return real(*a, **kw)

        try:
            with mock.patch.object(confession_mod, "_bound_snapshot_id",
                                   throw_the_freeze_then_read):
                with self.assertRaises(ValueError) as caught:
                    compose_and_approve_confession(
                        self.conn, tenant_id=T, card_id=card,
                        confession_snapshot_id=conf,
                        approver_ref="dean-rivera",
                        reason="this must never commit under a live freeze",
                        authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
            self.assertIn("two-person", str(caught.exception).lower(),
                          "the refusal does not name the ceremony that is "
                          "missing")
            self.assertIn("composed and approved", str(caught.exception),
                          "the refusal does not say the freeze landed "
                          "INSIDE the act — the pre-commit re-check is not "
                          "the guard that fired")
        finally:
            set_freeze(other, actor_ref="dean-rivera",
                       reason="the investigation closed", frozen=False,
                       tenant_id=T)
            other.close()
        self.assertEqual(self._card_counts(card), before,
                         "a confession COMMITTED under a freeze thrown after "
                         "its approval — the rollback must be total, or the "
                         "artifact the freeze exists to prevent survives it")

    # ═══ C1c — THE WIRING AND THE REACH ═══════════════════════════════════
    # C1a proves the confession's audience and C1b proves its binding. What
    # neither proves is that the confession names THE PEOPLE A NAMED HUMAN
    # NAMED: C1a trusts its `harmed_recipients` argument and C1b trusts its
    # `approver_ref` (the C1a door's F1, docketed to the wiring).
    # `authorize_confession_send` closes that boundary BY CONSTRUCTION —
    # both come out of the sealed `correction.issued` event, so there is no
    # argument left to disagree with the record. The witnesses below
    # therefore attack the EVENT, never the arguments.

    def _seed_contact(self, ref, endpoint, channel="sms"):
        """A mirrored contact endpoint — the only thing that makes a person
        reachable. `opted_out` stays FALSE: every suppression witnessed here
        rides the ENDPOINT row (Q-37), never the member belief."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,%s,%s,%s,'sis.contacts',%s,%s,false)",
                (T, ref, channel, endpoint, NOW - timedelta(hours=1), NOW))

    def _quiet_hours_cover_now(self):
        """Put the ratified quiet window OVER the present moment, in a real
        campus timezone — the 2:14 AM condition.

        **THE WINDOW IS DATA, SO THIS MOVES THE WINDOW AND NEVER THE CLOCK**
        (`test_cascade_wire`'s idiom): `run_send` evaluates `now()` for real,
        and mocking time would witness a mock."""
        local = datetime.now(timezone.utc).astimezone(ZoneInfo(TZ))
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET timezone = %s "
                        "WHERE tenant_id = %s", (TZ, T))
            cur.execute(
                "UPDATE spine.send_policy SET value = %s "
                "WHERE policy_key = 'quiet_hours'",
                (json.dumps({
                    "start": (local - timedelta(hours=1)).strftime("%H:%M"),
                    "end": (local + timedelta(hours=2)).strftime("%H:%M")}),))
            cur.execute("SELECT value FROM spine.send_policy WHERE "
                        "policy_key = 'quiet_hours'")
            quiet = cur.fetchone()[0]
        # THE CONTROL, IN THE WITNESS THAT DEPENDS ON IT: this window really
        # does hold an ordinary notice right now. Without it a green
        # never-held assertion could mean "the window was never live".
        held = plan_channels(
            urgency="routine", safety_adjacent=False, channels=("sms",),
            tenant_timezone=TZ, quiet_hours=quiet, cascade_window_minutes=15,
            now=datetime.now(timezone.utc))
        self.assertIsNotNone(held[0].deferred_until,
                             "the control failed: this window does not hold "
                             "a routine notice, so 'never held' proves "
                             "nothing")

    def _the_stop_really_stops(self, endpoint, member, card):
        """THE POSITIVE CONTROL FOR A LIVE STOP — `_quiet_hours_cover_now`'s
        own discipline, one suppression over.

        "The confession rode past the STOP" is a claim about a STOP, and it
        goes green just as loudly when there is no live suppression at all
        (a superseded row, a typo'd endpoint, a channel mismatch). So the
        control is asserted IN the witness that depends on it: the row is
        LIVE, and it really does suppress an ORDINARY notice to the
        identical endpoint. An ordinary `assess_and_draft` notice is
        urgency-unclassified and not safety_adjacent, so `send.py`'s
        `emergency_override` is off and the endpoint's own opt-out is the
        only thing deciding."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT suppressed FROM spine.channel_suppressions "
                        "WHERE tenant_id=%s AND channel='sms' AND endpoint=%s "
                        "AND superseded_at IS NULL", (T, endpoint))
            self.assertEqual(cur.fetchall(), [(True,)],
                             "the control failed: there is no single LIVE "
                             "STOP on this endpoint, so 'the confession "
                             "rides past it' is a claim about nothing")
        _snap, ordinary = self._ordinary_assessment(card)
        record_approval(self.conn, tenant_id=T, notice_id=ordinary,
                        approver_ref="dean-rivera",
                        reason="ordinary guidance to the same endpoints")
        run_send(self.conn, tenant_id=T, outbox_id=self._outbox_for(ordinary),
                 claimant="c1c-stop-control", adapter=SmsAdapter())
        self.assertIn((member, "sms", "endpoint_suppressed", "opted_out"),
                      self._delivery_rows(ordinary),
                      "the control failed: this STOP does not suppress an "
                      "ORDINARY notice to this endpoint, so the confession "
                      "riding past it proves nothing")

    def _sealed_correction(self, card, notice, harmed, *,
                           actor="dean-rivera",
                           reason="the room range was wrong; residents were "
                                  "sent into the closed wing"):
        """Piece B's act, FOLDED INTO THE CHAIN: the `correction.issued`
        event a named human sealed. C1c reads the harmed set, the human and
        the corrected notice out of exactly this row and nowhere else."""
        fold_staging(self.conn, tenant_id=T)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id FROM spine.events WHERE tenant_id=%s "
                        "AND card_id=%s AND literal='notice.approved' "
                        "ORDER BY seq LIMIT 1", (T, card))
            corrected_event = str(cur.fetchone()[0])
        issue_correction(self.conn, tenant_id=T, card_id=card,
                         corrects_event_id=corrected_event, reason=reason,
                         actor_ref=actor, harmed_recipients=harmed,
                         corrects_notice_id=notice)
        fold_staging(self.conn, tenant_id=T)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id FROM spine.events WHERE tenant_id=%s "
                        "AND card_id=%s AND literal='correction.issued' "
                        "ORDER BY seq DESC LIMIT 1", (T, card))
            return str(cur.fetchone()[0])

    def _armed_outbox(self, notice_id):
        """The send authorization C1c armed — found the way a worker finds
        it: by the notice it names on §5.7's outbox rail."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT outbox_id FROM spine.outbox WHERE "
                        "tenant_id=%s AND payload_ref->>'notice_id'=%s",
                        (T, str(notice_id)))
            rows = cur.fetchall()
        self.assertEqual(len(rows), 1, "the confession was not armed exactly "
                         "once on §5.7's outbox rail")
        return str(rows[0][0])

    def _rail_items(self, notice_id):
        """How many `notice.dispatch` items name this notice — 0097's own
        key, so a witness asks the rail the question the index asks."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.outbox WHERE tenant_id=%s "
                        "AND side_effect_type='notice.dispatch' AND "
                        "payload_ref->>'notice_id'=%s", (T, str(notice_id)))
            return cur.fetchone()[0]

    def _delivery_rows(self, notice_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, channel, state, detail FROM "
                        "spine.delivery_projections WHERE tenant_id=%s AND "
                        "notice_id=%s ORDER BY recipient_ref, channel",
                        (T, notice_id))
            return cur.fetchall()

    def _mint_counts(self, card):
        """(sealed snapshots, notices, armed sends) — the three row classes
        one `authorize_confession_send` can create, the first of them
        IRREVERSIBLE.

        The outbox is counted TENANT-WIDE for the reason
        `test_a_confession_without_a_SEALED_CORRECTION_is_REFUSED` states
        one table over: an arming for a notice that was itself rolled away
        is invisible to any count scoped through `spine.notices`."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.impact_snapshots "
                        "WHERE tenant_id=%s AND card_id=%s", (T, card))
            snaps = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.notices "
                        "WHERE tenant_id=%s AND card_id=%s", (T, card))
            notices = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.outbox WHERE tenant_id=%s "
                        "AND side_effect_type='notice.dispatch'", (T,))
            armed = cur.fetchone()[0]
        return snaps, notices, armed

    def _a_stranded_orphan(self, card, ev):
        """THE DOCUMENTED STRAND, MADE ON PURPOSE — §5.7's rail broken
        exactly where the C1c door broke it, so C1b commits and the arming
        does not. Returns the orphan's notice_id: APPROVED, no expiry, no
        rail item, never flown.

        Extracted because two witnesses need the same orphan — the retry
        one below and the two-prior refusal one — and a second copy of a
        trigger that raises inside the gravest path in this system is a
        second thing to keep true."""
        with self.conn.cursor() as cur:
            cur.execute(
                "CREATE FUNCTION spine.strand_the_arming() RETURNS trigger "
                "LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION "
                "'the arming failed (the door''s own break)'; END $$")
            cur.execute(
                "CREATE TRIGGER strand_the_arming BEFORE INSERT ON "
                "spine.outbox FOR EACH ROW "
                "WHEN (NEW.side_effect_type = 'notice.dispatch') "
                "EXECUTE FUNCTION spine.strand_the_arming()")
        try:
            with self.assertRaises(psycopg.errors.RaiseException):
                authorize_confession_send(
                    self.conn, tenant_id=T, card_id=card,
                    correction_event_id=ev, expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("DROP TRIGGER strand_the_arming ON spine.outbox")
                cur.execute("DROP FUNCTION spine.strand_the_arming()")
        with self.conn.cursor() as cur:
            cur.execute("SELECT notice_id, state, expiry FROM spine.notices "
                        "WHERE tenant_id=%s AND card_id=%s AND harm_correction",
                        (T, card))
            stranded = cur.fetchall()
        self.assertEqual(len(stranded), 1, "the broken arming did not leave "
                         "the documented strand, so this witness measures "
                         "some other world")
        orphan, state, expiry = stranded[0]
        self.assertEqual((state, expiry), ("approved", None),
                         "the strand is not the one C1c's header names "
                         "(approved, no expiry, no rail item)")
        return str(orphan)

    # ── the BOUNDARY: the harmed and the human come OUT OF THE EVENT ──
    def test_the_harmed_and_the_human_come_FROM_THE_SEALED_EVENT(self):
        """**THE F1 BOUNDARY, CLOSED BY CONSTRUCTION.** The C1a door asked
        for a witness that the argument EQUALS the event's payload; there is
        no argument any more, which is the stronger cure — so this witnesses
        the CONSEQUENCE. The sealed confession's audience resolves to exactly
        the people the event names, and the approval carries exactly the
        human the event names, with their own recorded words."""
        card, notice, _snap, harmed = self._a_signed_notice(bystanders=1)
        bystander = f"{harmed}-b0"
        reason = "we sent this wing the wrong exit; the harmed are owed this"
        ev = self._sealed_correction(card, notice, [harmed], reason=reason)
        cnotice = authorize_confession_send(
            self.conn, tenant_id=T, card_id=card, correction_event_id=ev,
            expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        # the audience the approval BOUND, walked back through the send
        # worker's own shield join — it must be the harmed person alone.
        with self.conn.cursor() as cur:
            cur.execute("SELECT inclusion_traces FROM spine.impact_snapshots "
                        "WHERE snapshot_id=%s",
                        (self._bound_snapshot(cnotice),))
            traces = cur.fetchone()[0]
            refs = sorted({r for t in traces
                           for r in t.get("reason_refs", ())})
            cur.execute(
                "SELECT DISTINCT member_ref FROM spine.memberships WHERE "
                "tenant_id=%s AND membership_id = ANY(%s::uuid[])", (T, refs))
            walked = {m for (m,) in cur.fetchall()}
        self.assertEqual(walked, {harmed},
                         "the confession's sealed audience is not exactly "
                         "the people the correction NAMED")
        self.assertNotIn(bystander, walked,
                         "a bystander of the harming notice was swept into "
                         "the confession — the harmed set is a human's "
                         "naming, never the harm's audience")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT a.approver_ref, a.reason, n.owner_ref, n.urgency, "
                "       n.safety_adjacent, n.harm_correction, n.state "
                "FROM spine.notices n JOIN spine.approvals a "
                "  ON a.tenant_id=n.tenant_id AND a.approval_id=n.approval_id "
                "WHERE n.notice_id=%s", (cnotice,))
            self.assertEqual(
                cur.fetchone(),
                ("dean-rivera", reason, "dean-rivera", "urgent", True, True,
                 "approved"),
                "the confession's approval is not the correction human's own "
                "act, in their own recorded words, at the safety floor")

    # ── the BOUNDARY's refusals + the SABOTAGE (a doctored event) ──
    def test_a_confession_without_a_SEALED_CORRECTION_is_REFUSED(self):
        """Four ways the event can fail to be a named human's naming of
        harm, and none of them may mint anything. The last is the sabotage:
        a `correction.issued` folded into the chain by a MACHINE — the exact
        row a compromised writer would stage to make the system confess to
        people no human ever named."""
        card, notice, _snap, harmed = self._a_signed_notice()
        other_card = self._a_signed_notice()[0]   # a real, unrelated card
        ev = self._sealed_correction(card, notice, [harmed])
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id FROM spine.events WHERE tenant_id=%s "
                        "AND card_id=%s AND literal='notice.approved' "
                        "ORDER BY seq LIMIT 1", (T, card))
            approved_event = str(cur.fetchone()[0])
        before = self._card_counts(card)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.impact_snapshots WHERE "
                        "tenant_id=%s AND card_id=%s", (T, card))
            snaps_before = cur.fetchone()[0]
            # counted as a DELTA, tenant-wide: an arming for a notice that
            # was itself rolled away would be invisible to any count scoped
            # through `spine.notices` — the residue class `_card_counts`
            # exists to catch, one table over.
            cur.execute("SELECT count(*) FROM spine.outbox WHERE tenant_id=%s "
                        "AND side_effect_type='notice.dispatch'", (T,))
            armed_before = cur.fetchone()[0]

        # (a) an event_id that names nothing at all
        with self.assertRaises(ValueError) as caught:
            authorize_confession_send(
                self.conn, tenant_id=T, card_id=card, expiry=EXPIRY,
                correction_event_id="00000000-0000-4000-8000-000000000000",
                authorizer=_NA1_AUTHORIZER)
        self.assertIn("no sealed", str(caught.exception).lower())
        # (b) a real event of the WRONG LITERAL
        with self.assertRaises(ValueError) as caught:
            authorize_confession_send(
                self.conn, tenant_id=T, card_id=card, expiry=EXPIRY,
                correction_event_id=approved_event, authorizer=_NA1_AUTHORIZER)
        self.assertIn("notice.approved", str(caught.exception))
        # (c) a real correction sealed on ANOTHER card. **THE BOUNDARY MUST
        #     BE THE ONE THAT REFUSES, and here that is a claim about the
        #     MESSAGE rather than about the outcome:** a mutation deleting
        #     the boundary's card guard still refuses, because C1a's own
        #     `n.card_id` join misses — and blames the corrected notice for
        #     the caller's mistake. So this asserts the sentence only the
        #     boundary can produce: BOTH cards named.
        with self.assertRaises(ValueError) as caught:
            authorize_confession_send(
                self.conn, tenant_id=T, card_id=other_card, expiry=EXPIRY,
                correction_event_id=ev, authorizer=_NA1_AUTHORIZER)
        self.assertIn(str(card), str(caught.exception))
        self.assertIn(str(other_card), str(caught.exception),
                      "the refusal does not name BOTH cards — it came from "
                      "C1a's join, not from the boundary")
        # (d) SABOTAGE — a doctored correction.issued whose actor is a
        #     MACHINE. It folds (nothing in the chain forbids it) and it
        #     looks exactly like a real one from the payload's side.
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,'correction.issued',%s)",
                (T, card, json.dumps({
                    "corrects_event_id": approved_event,
                    "corrects_notice_id": notice,
                    "reason": "a machine named the harmed",
                    "harmed_recipients": [harmed],
                    "_actor": {"type": "system_job",
                               "ref": "notify.doctor"}})))
        fold_staging(self.conn, tenant_id=T)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id FROM spine.events WHERE tenant_id=%s "
                        "AND card_id=%s AND literal='correction.issued' "
                        "ORDER BY seq DESC LIMIT 1", (T, card))
            doctored = str(cur.fetchone()[0])
        self.assertNotEqual(doctored, ev, "the sabotage did not fold — it "
                            "must be a REAL event in the chain, or the "
                            "refusal below proves nothing")
        with self.assertRaises(ValueError) as caught:
            authorize_confession_send(
                self.conn, tenant_id=T, card_id=card, expiry=EXPIRY,
                correction_event_id=doctored, authorizer=_NA1_AUTHORIZER)
        self.assertIn("named human", str(caught.exception).lower())

        # NOTHING was minted by any of the four — the irreversible write
        # (C1a's snapshot) least of all.
        self.assertEqual(self._card_counts(card)[:3], before[:3],
                         "a refused confession left notices, audiences or "
                         "approvals behind")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.impact_snapshots WHERE "
                        "tenant_id=%s AND card_id=%s", (T, card))
            self.assertEqual(cur.fetchone()[0], snaps_before,
                             "a refused confession SEALED an audience — the "
                             "one write that can never be taken back")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.outbox WHERE tenant_id=%s "
                        "AND side_effect_type='notice.dispatch'", (T,))
            self.assertEqual(cur.fetchone()[0], armed_before,
                             "a refused confession ARMED a send")

    # ── the CORRECTION that is not a confession at all ──
    def test_a_correction_naming_NOBODY_or_NO_GUIDANCE_is_REFUSED(self):
        """`issue_correction` lawfully records a correction with no harmed
        people (a typo), and refuses harmed people named with no
        `corrects_notice_id`; a chain may already hold one of those, staged
        here as it was sealed. Neither can become a confession: one knows
        nobody it is owed to, and the other has no signed guidance to be
        sealed against."""
        card, notice, _snap, harmed = self._a_signed_notice()
        fold_staging(self.conn, tenant_id=T)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id FROM spine.events WHERE tenant_id=%s "
                        "AND card_id=%s AND literal='notice.approved' "
                        "ORDER BY seq LIMIT 1", (T, card))
            approved_event = str(cur.fetchone()[0])
        act = dict(tenant_id=T, card_id=card,
                   corrects_event_id=approved_event,
                   reason="a correction that is not a confession",
                   actor_ref="dean-rivera")

        def nobody_harmed():
            issue_correction(self.conn, corrects_notice_id=notice, **act)

        def no_guidance():
            with self.assertRaises(HarmWithoutApprovedNotice):
                issue_correction(self.conn, harmed_recipients=[harmed], **act)
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, 'correction.issued', "
                    "%s)", (T, card, json.dumps({
                        "corrects_event_id": approved_event,
                        "reason": act["reason"],
                        "harmed_recipients": [harmed],
                        "_actor": {"type": "human", "ref": "dean-rivera"}})))

        for stage, expect in ((nobody_harmed, "harmed"),
                              (no_guidance, "notice")):
            stage()
            fold_staging(self.conn, tenant_id=T)
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT event_id FROM spine.events WHERE tenant_id=%s AND "
                    "card_id=%s AND literal='correction.issued' "
                    "ORDER BY seq DESC LIMIT 1", (T, card))
                ev = str(cur.fetchone()[0])
            with self.assertRaises(ValueError) as caught:
                authorize_confession_send(
                    self.conn, tenant_id=T, card_id=card,
                    correction_event_id=ev, expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
            self.assertIn(expect, str(caught.exception).lower())
            # AND IT IS THE BOUNDARY THAT REFUSED, not C1a tripping over an
            # argument the boundary should never have passed on: the refusal
            # names the EVENT. Without this the witness would go green
            # against a wiring with no boundary at all.
            self.assertIn(ev, str(caught.exception),
                          "the refusal does not name the correction event — "
                          "so it came from downstream, not from the boundary")

    # ── ONE SEALED CORRECTION, ONE CONFESSION (0087's structural key) ──
    def test_ONE_SEALED_CORRECTION_IS_CONFESSED_ONCE(self):
        """**THE HARMED PERSON WAS TEXTED TWICE, AND D-034'S QUESTION HAD
        TWO TRUE ANSWERS.** A door called `authorize_confession_send` twice
        on ONE sealed `correction.issued`: both calls minted, both armed,
        both flew — the person we harmed got the same apology twice, riding
        past their live STOP twice — and `confession_reach` answered *"did
        we tell that person?"* out of two separate tallies, each complete,
        neither the record. The correction→confession relation was
        one-to-many with NO KEY.

        **WHAT THIS ACTUALLY MEASURES, AFTER THE 2026-08-14 MUTATION SWEEP
        (kept, annotated, never weakened):** it measures the ARMED leg of
        `if armed or s != "approved"`. The STATE leg is subsumed here and
        everywhere else in the repo — mutating it away
        (`... if armed`) leaves this module and its wide neighbours
        (`test_correction`, `test_restore_reach`, `test_cascade_wire`)
        entirely GREEN, because every prior confession this suite can
        build that has moved out of `approved` is ALSO armed: the rail
        item is created in the same transaction as the notice and nothing
        removes it. **No isolating witness is written for the state leg
        rather than a forged one**, because the row shape it alone
        refuses — a confession past `approved` with NO rail item — is one
        no production path builds today. That is the condition to watch:
        the day anything prunes, archives or partitions
        `spine.outbox`, this leg stops being redundant and becomes the
        only thing between the harmed person and a second apology.

        0087 gives it one: `notices.correction_event_id`. A second arming
        of a correction already confessed is REFUSED, and the refusal names
        the notice that already carries it."""
        card, notice, _snap, harmed = self._a_signed_notice()
        self._seed_contact(harmed, "+12015550175")
        ev = self._sealed_correction(card, notice, [harmed])
        first = authorize_confession_send(
            self.conn, tenant_id=T, card_id=card, correction_event_id=ev,
            expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        run_send(self.conn, tenant_id=T, outbox_id=self._armed_outbox(first),
                 claimant="c1c-once", adapter=SmsAdapter())
        before = self._mint_counts(card)
        with self.assertRaises(ValueError) as caught:
            authorize_confession_send(
                self.conn, tenant_id=T, card_id=card, correction_event_id=ev,
                expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        said = str(caught.exception)
        self.assertIn(str(first), said,
                      "the refusal does not name the notice that ALREADY "
                      "confessed this correction — a refusal nobody can "
                      "act on is a dead end wearing a guard's clothes")
        self.assertIn(str(notice), said,
                      "the refusal does not name the guidance that harmed, "
                      "so a reader cannot tell WHICH incident is already "
                      "confessed")
        self.assertIn(str(ev), said,
                      "the refusal does not name the sealed correction it "
                      "is keying on")
        self.assertEqual(self._mint_counts(card), before,
                         "the refused second confession minted rows — a "
                         "snapshot, a notice or an arming — and the "
                         "snapshot is the one write that can never be "
                         "taken back")
        self.assertEqual(
            confession_reach(self.conn, tenant_id=T,
                             notice_id=first)["harmed"][harmed]["outcome"],
            "pending",
            "the one lawful confession's tally moved under the refused "
            "second one")

    def test_a_STRANDED_first_attempt_does_not_block_the_real_confession(self):
        """**THE DOCUMENTED STRAND MUST NOT BECOME A LOCKED DOOR.** C1c's
        own header names the residual: if the arming fails after C1b has
        committed, the confession is left APPROVED, unexpired and UNARMED
        — never flown, because nothing can dispatch a notice with no outbox
        item. A guard keyed on "a notice already carries this correction"
        would read that orphan as a delivery and refuse the harmed person
        their apology FOREVER, which is the same silence by a second door.

        So the arming is broken exactly where the door broke it — a
        temporary trigger on §5.7's rail — and the retry must go through
        and carry ONE text. The orphan stays honest: unarmed, its tally
        reads `no_delivery_record` forever, superseded by this act.

        **AND SINCE ARC-ε THIS WITNESS RUNS THE HEARTBEAT, BECAUSE THE
        HEARTBEAT IS WHAT BROKE IT.** Everything above was asserted about a
        world where the only thing that could arm a notice was a human's
        act. `worker.py::_arm_approved` ended that: it armed every
        `approved` notice carrying no rail item, which is this orphan
        exactly. The ARC-ε door drove the consequence live, twice — the
        machine armed the orphan, the fence let it through (its expiry leg
        is `expiry IS NOT NULL AND expiry <= now()`, and a strand's expiry
        is NULL), `send.py` seated a 7-day default nobody chose, and beside
        the lawful retry below the harmed person's phone got TWO texts past
        a live STOP. That is 0087's own episode, reachable again through a
        different door.

        The beat below is the production path, adapter and all. RED-first,
        run: drop `AND NOT n.harm_correction` from `_arm_approved` and the
        first assertion goes RED at `1 != 0` — the machine arming an apology.

        **AND THE SECOND FACE OF THE DEFECT, MEASURED WHEN THAT RED WAS
        DRIVEN PAST ITS FIRST ASSERTION, IS WORSE THAN THE DOUBLE TEXT.**
        With the orphan armed AND FLOWN by the beat, the human's lawful
        retry below is REFUSED — by 0087's own guard, correctly, because a
        notice carrying this correction is now `notice_active` and armed.
        Verbatim from that run: *"has ALREADY been confessed by notice(s)
        ['… (notice_active)']"*. So the machine's unauthorised send CONSUMES
        the one confession the correction is allowed, and the named human
        who is trying to apologise is locked out of apologising at all.
        Whether the harmed person gets two texts or the human gets refused
        is then a matter of which happened first — a race deciding whether
        we over-apologise or cannot apologise."""
        card, notice, _snap, harmed = self._a_signed_notice()
        self._seed_contact(harmed, "+12015550176")
        ev = self._sealed_correction(card, notice, [harmed])
        orphan = self._a_stranded_orphan(card, ev)

        # ── THE HEARTBEAT NEVER ARMS A CONFESSION (the ARC-ε door's R1) ──
        sweep = SmsAdapter()
        beaten = worker.beat(self.conn, tenant_id=T, adapter=sweep)
        self.assertEqual(beaten["errors"], {}, f"the beat failed: {beaten}")
        self.assertEqual(
            self._rail_items(orphan), 0,
            "THE WORKER ARMED A STRANDED CONFESSION. Only the named "
            "human's own act may arm an apology; a machine that arms one "
            "nobody finished authorizing is the gravest send in the "
            "product driven by nothing")
        # **NOT AN ENDPOINT CHECK, AND THE FIRST CUT OF THIS LINE WAS ONE —
        # MEASURED WRONG AND KEPT AS THE RECORD.** `assertNotIn(endpoint,
        # sweep.sent)` went RED on the cured build, because this beat
        # LAWFULLY arms and flies the ORDINARY notice this card already
        # carried (`_a_signed_notice` leaves it approved and unarmed), and
        # its recipient is the same person. That send is the machine doing
        # its job. A witness keyed on the phone number cannot tell the two
        # apart; a witness keyed on the NOTICE can, which is why every
        # assertion here names the orphan.
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, expiry FROM spine.notices WHERE "
                        "tenant_id=%s AND notice_id=%s", (T, orphan))
            self.assertEqual(
                cur.fetchone(), ("approved", None),
                "the beat moved the orphan out of the strand — it is meant "
                "to sit there untouched until a human supersedes it")
            cur.execute("SELECT count(*) FROM spine.delivery_projections "
                        "WHERE tenant_id=%s AND notice_id=%s", (T, orphan))
            self.assertEqual(cur.fetchone()[0], 0,
                             "the orphan has delivery rows — something "
                             "dispatched a notice no act ever armed")

        real = authorize_confession_send(
            self.conn, tenant_id=T, card_id=card, correction_event_id=ev,
            expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        sms = SmsAdapter()
        run_send(self.conn, tenant_id=T, outbox_id=self._armed_outbox(real),
                 claimant="c1c-retry", adapter=sms)
        # **ONE APOLOGY, AND NOW IT MEANS THE WHOLE STORY.** The sweep above
        # sent this person their ORDINARY notice — lawful, and why the count
        # below is scoped to the correction's own lineage rather than to the
        # endpoint. What must be ONE is the number of times we apologise for
        # one harm, and the one must be the human's act, never the orphan.
        self.assertEqual(sms.sent, ["+12015550176"],
                         "the retry did not carry EXACTLY ONE text to the "
                         "harmed person")
        # **THE DOUBLE-TEXT SHAPE, COUNTED WHERE IT IS UNAMBIGUOUS.** Across
        # EVERY notice confessing this correction — the orphan and the retry
        # both — the harmed person has exactly ONE delivery. With the
        # heartbeat arming orphans there were two: the machine's, on an
        # expiry nobody chose, and the human's. Two apologies for one harm,
        # past a live STOP, is 0087's own episode.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.delivery_projections d "
                "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
                "  AND n.notice_id = d.notice_id "
                "WHERE d.tenant_id=%s AND n.correction_event_id=%s "
                "  AND d.recipient_ref=%s", (T, ev, harmed))
            self.assertEqual(
                cur.fetchone()[0], 1,
                "the harmed person has more than one delivery for ONE "
                "sealed correction — they were apologised to twice")
        with self.conn.cursor() as cur:
            cur.execute("SELECT notice_id::text FROM spine.notices WHERE "
                        "tenant_id=%s AND card_id=%s "
                        "AND correction_event_id=%s", (T, card, ev))
            carried = sorted(r[0] for r in cur.fetchall())
        self.assertEqual(carried, sorted([str(orphan), str(real)]),
                         "the confession wiring did not record WHICH "
                         "correction each notice confesses — the key the "
                         "tally and the double-arm guard both read")
        self.assertEqual(
            {v["outcome"] for v in confession_reach(
                self.conn, tenant_id=T,
                notice_id=str(orphan))["harmed"].values()},
            {"no_delivery_record"},
            "the stranded confession claims a reach it never had")

    def test_the_double_arm_guard_is_SERIALISED_BY_A_SESSION_LEASE(self):
        """**THE GUARD WAS CHECK-THEN-ACT AND A DOOR PROVED IT ON TWO LIVE
        CONNECTIONS.** Two interleaved `authorize_confession_send` calls on
        ONE `correction.issued` both passed the double-arm SELECT — a bare
        read, READ COMMITTED, no unique index under it — both sealed, both
        armed, and the harmed person was texted TWICE past their own STOP.
        The window is not a hairline: it spans the guard read, C1a's
        irreversible seal, C1b's whole transaction and the expiry+arming
        transaction, across MULTIPLE transactions on one connection (which
        is why the lease is SESSION-scoped: `pg_advisory_xact_lock` would
        be gone at C1b's first COMMIT).

        **THIS WITNESS HAS NO TIMING RACE IN IT, DELIBERATELY.** Racing two
        real callers would prove the defect on the run where the scheduler
        happened to interleave and prove nothing on the run where it did
        not. Instead a SECOND CONNECTION takes the same key's lease by
        hand and holds it; the act must then BLOCK rather than proceed —
        made visible as a loud refusal by bounding the wait with
        `SET lock_timeout` (measured: `lock_timeout` covers advisory
        locks, SQLSTATE 55P03 → `psycopg.errors.LockNotAvailable`). A
        cure that only narrowed the window would sail past the held lease
        and mint; this one stops dead at it and touches NOTHING."""
        card, notice, _snap, harmed = self._a_signed_notice()
        self._seed_contact(harmed, "+12015550177")
        ev = self._sealed_correction(card, notice, [harmed])
        # The key the act builds, rebuilt here rather than imported: if the
        # two ever drift apart, this connection locks a DIFFERENT key, the
        # act sails through and this witness goes RED — which is the
        # failure a shared constant would have hidden.
        key = f"confession:{T}:{ev}"
        holder = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            with holder.cursor() as cur:
                cur.execute("SELECT pg_advisory_lock(hashtextextended(%s,0))",
                            (key,))
            before = self._mint_counts(card)
            with self.conn.cursor() as cur:
                cur.execute("SET lock_timeout = '2s'")
            try:
                with self.assertRaises(psycopg.errors.LockNotAvailable):
                    authorize_confession_send(
                        self.conn, tenant_id=T, card_id=card,
                        correction_event_id=ev, expiry=EXPIRY,
                        authorizer=_NA1_AUTHORIZER)
            finally:
                with self.conn.cursor() as cur:
                    cur.execute("RESET lock_timeout")
            self.assertEqual(
                self._mint_counts(card), before,
                "the act got PAST a held lease and minted — a snapshot, a "
                "notice or an arming — so the second caller was never "
                "serialised and the double is still open")
            with holder.cursor() as cur:
                cur.execute(
                    "SELECT pg_advisory_unlock(hashtextextended(%s,0))",
                    (key,))
                self.assertTrue(cur.fetchone()[0],
                                "this witness never held the lease it "
                                "thinks it just released, so the refusal "
                                "above was about something else")
        finally:
            holder.close()
        # RELEASED → the same call goes straight through, and leaves the
        # lease behind it. A lease that refused forever would be the
        # harmed person's apology denied by a new door.
        real = authorize_confession_send(
            self.conn, tenant_id=T, card_id=card, correction_event_id=ev,
            expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        self.assertTrue(self._armed_outbox(real))
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM pg_locks WHERE "
                        "locktype='advisory'")
            self.assertEqual(cur.fetchone()[0], 0,
                             "the act finished holding its own lease — the "
                             "next confession of this correction would "
                             "wait on a lock nobody is using")

    def test_the_LEASE_OUTLIVES_the_acts_own_TRANSACTIONS(self):
        """**SESSION-SCOPED IS THE LOAD-BEARING WORD, SO SOMETHING HAS TO
        MEASURE IT.** The witness above proves a lease exists and blocks —
        and would go green just as loudly on `pg_advisory_xact_lock`,
        which on this autocommit connection is released the instant its
        own statement ends, i.e. BEFORE C1a has sealed anything. That
        cure would look identical from outside and protect nothing, which
        is the sabotage this witness exists to bite.

        So the lease is checked from a THIRD connection at the one moment
        that tells the two apart: after C1b has COMMITTED its compose +
        approve, mid-act, with the expiry and the arming still to come.
        Session-scoped → still held. Transaction-scoped → long gone."""
        card, notice, _snap, harmed = self._a_signed_notice()
        ev = self._sealed_correction(card, notice, [harmed])
        key = f"confession:{T}:{ev}"
        probe = psycopg.connect(db_util.DSN, autocommit=True)
        held = []
        real_c1b = confession_mod.compose_and_approve_confession

        def look_at_the_lease_after_C1b_commits(*a, **kw):
            out = real_c1b(*a, **kw)
            # TRY, and hand it straight back if it comes: taking the lease
            # is how this asks whether anyone holds it, never a second
            # writer sneaking in.
            with probe.cursor() as cur:
                cur.execute("SELECT pg_try_advisory_lock("
                            "hashtextextended(%s,0))", (key,))
                got = cur.fetchone()[0]
                if got:
                    cur.execute("SELECT pg_advisory_unlock("
                                "hashtextextended(%s,0))", (key,))
            held.append(not got)
            return out

        try:
            with mock.patch.object(confession_mod,
                                   "compose_and_approve_confession",
                                   look_at_the_lease_after_C1b_commits):
                authorize_confession_send(
                    self.conn, tenant_id=T, card_id=card,
                    correction_event_id=ev, expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        finally:
            probe.close()
        self.assertEqual(held, [True],
                         "the lease was NOT held after C1b's transaction "
                         "committed — a transaction-scoped lock leaves the "
                         "seal, the expiry and the arming unprotected, and "
                         "the double re-opens on the half of the act that "
                         "actually reaches the person")

    def test_TWO_THREADS_on_ONE_connection_confess_ONCE(self):
        """**THE SESSION LEASE IS RE-ENTRANT, WHICH IS THE HOLE NEITHER
        WITNESS ABOVE CAN SEE.** Both drive a SECOND CONNECTION, and
        `pg_advisory_lock` excludes CONNECTIONS. Two threads sharing ONE
        connection are one SESSION: both acquires are granted instantly,
        so between them the lease serialises nothing.

        **AND WHAT THAT COSTS IS NOT A DOUBLE TEXT — THE ROUND-3 DOOR
        MEASURED IT AND THIS DOCSTRING HAD IT WRONG (its P2).** Run this
        shape with the module lock lifted AND the connection-mode door
        also out of the way (the configuration matters — with the door
        IN PLACE the loser trips it instead: one clean confession + one
        mode refusal, 17/17 round-5 runs) and the two threads'
        `conn.transaction()` stacks collide before either can arm: ZERO
        armings — the one invariant — with everything else a counted
        roll (usually `OutOfOrderTransactionNesting`, 15/17; the
        connection usually left mid-transaction, 14/17, sometimes clean
        IDLE; permanent orphan `impact_snapshots` SOMETIMES — round-4:
        3 of 15 runs left any; round-5: 5 of 17; the seals usually die
        inside the doomed connection's own still-open transaction, and
        the first writing here stated that minority mechanism as fact).
        Not
        one apology reaches anybody. The double-text lives on the OTHER
        axis — two CONNECTIONS — and the lease is what closes that.

        So the act ALSO holds a module-level `threading.Lock`, outside the
        pg lease, and this is the shape that measures what it buys: two
        threads, ONE connection, one sealed correction. **No parking and
        no timing race** — with the lock, thread 2 begins only after
        thread 1's act is COMPLETE, so exactly ONE confession completes
        cleanly, and the loser's guard read (a fresh READ COMMITTED
        snapshot) sees the committed arming and refuses BY NAME whichever
        order the scheduler picked."""
        card, notice, _snap, harmed = self._a_signed_notice()
        self._seed_contact(harmed, "+12015550179")
        ev = self._sealed_correction(card, notice, [harmed])
        before = self._mint_counts(card)
        out = []

        def confess():
            try:
                out.append(("armed", authorize_confession_send(
                    self.conn, tenant_id=T, card_id=card,
                    correction_event_id=ev, expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)))
            except Exception as exc:   # RECORDED, never swallowed: the
                out.append(("refused", exc))   # refusal IS the evidence

        threads = [threading.Thread(target=confess) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=120)
        self.assertEqual([t for t in threads if t.is_alive()], [],
                         "a confession thread never finished — the two "
                         "locks deadlocked, which is what taking the "
                         "python lock OUTSIDE the pg lease exists to make "
                         "impossible")
        armed = [n for kind, n in out if kind == "armed"]
        refused = [e for kind, e in out if kind == "refused"]
        self.assertEqual(len(armed), 1,
                         f"one sealed correction was confessed {len(armed)} "
                         f"times by two threads on ONE connection — the "
                         f"session lease is re-entrant and granted both "
                         f"(outcomes: {out})")
        self.assertEqual(len(refused), 1,
                         f"the second thread neither confessed nor refused "
                         f"by name (outcomes: {out})")
        self.assertIsInstance(refused[0], ValueError,
                              f"the second thread died of something other "
                              f"than the double-arm refusal: "
                              f"{refused[0]!r}")
        self.assertIn("ALREADY been confessed", str(refused[0]),
                      "the second thread was not refused by the double-arm "
                      "guard — it lost to something else, and what it lost "
                      "to is not the thing this witness measures")
        self.assertIn(str(armed[0]), str(refused[0]),
                      "the refusal does not name the notice that actually "
                      "confessed this correction")
        self.assertEqual(self._mint_counts(card),
                         (before[0] + 1, before[1] + 1, before[2] + 1),
                         "two threads left more than ONE sealed audience, "
                         "notice and arming behind — the snapshot is the "
                         "write that can never be taken back")
        sms = SmsAdapter()
        run_send(self.conn, tenant_id=T,
                 outbox_id=self._armed_outbox(armed[0]),
                 claimant="c1c-threads", adapter=sms)
        self.assertEqual(sms.sent, ["+12015550179"],
                         "the harmed person did not get EXACTLY ONE text")

    def test_a_CONNECTION_INSIDE_A_TRANSACTION_is_REFUSED_at_the_door(self):
        """**THE ESCAPE BOTH LOCKS LEAVE OPEN, AND THE ROUND-3 DOOR
        MEASURED IT WHOLE.** On psycopg3's DEFAULT connection
        (`psycopg.connect(DSN)` — NOT autocommit) the act does not fail:
        it runs to completion and RETURNS a notice id, while every row it
        wrote sits in one never-committed transaction that nobody outside
        can see. In that state, measured: the `finally`'s
        `pg_advisory_unlock` fires anyway — the lease is SESSION-scoped,
        not transaction-scoped — so **0 advisory locks are held while the
        act is still invisible, and the lease excludes NOBODY**. A second
        caller on its own connection then passes the double-arm guard
        (which can only read committed rows), **seals a SECOND
        irreversible `impact_snapshot` for one correction**, and dies at
        `audiences_pkey` on the first act's uncommitted row — or waits
        there forever, unless it bounded itself with `lock_timeout`. And
        when the first caller's transaction rolled back, its whole
        confession evaporated: the notice id it had already returned
        named nothing.

        So the connection mode is refused at the door, the way
        `pipeline.py`'s `_card_lease` refuses one. **BOTH LEGS, because
        neither implies the other** — a non-autocommit connection, and an
        AUTOCOMMIT one whose caller already holds a transaction (its
        savepoints are just as invisible and the guard just as blind).
        Each leg is driven here with the OTHER leg satisfied, so a cure
        that swapped one for the other goes red."""
        card, notice, _snap, harmed = self._a_signed_notice()
        ev = self._sealed_correction(card, notice, [harmed])
        before = self._mint_counts(card)
        # LEG 1 — non-autocommit, and IDLE: the tenant is set and committed
        # first, so this connection differs from a lawful one in exactly
        # one property.
        plain = psycopg.connect(db_util.DSN)          # psycopg3's DEFAULT
        try:
            with plain.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T,))
            plain.commit()
            with self.assertRaises(ValueError) as caught:
                authorize_confession_send(
                    plain, tenant_id=T, card_id=card,
                    correction_event_id=ev, expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
            self.assertIn("autocommit=False", str(caught.exception),
                          "the refusal does not name the connection mode it "
                          "refused on")
            self.assertIn("idle=True", str(caught.exception),
                          "this connection was NOT idle, so the busy leg "
                          "could have produced this refusal and the "
                          "autocommit leg is still unwitnessed")
        finally:
            plain.close()
        # LEG 2 — AUTOCOMMIT, but the caller holds the transaction. The
        # leg `_card_lease` learned the hard way: `autocommit` alone is a
        # proxy that is wrong in exactly the case that matters.
        with self.conn.transaction():
            with self.assertRaises(ValueError) as caught:
                authorize_confession_send(
                    self.conn, tenant_id=T, card_id=card,
                    correction_event_id=ev, expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
            self.assertIn("autocommit=True", str(caught.exception),
                          "this connection was not autocommit, so the first "
                          "leg could have produced this refusal and the "
                          "caller-held-transaction leg is unwitnessed")
            self.assertIn("idle=False", str(caught.exception),
                          "the refusal does not name the open transaction it "
                          "refused on")
        # AND IT REFUSED BEFORE TAKING ANYTHING — the whole point of a
        # door: nothing minted, no lease left behind, no module lock left
        # held for every later confession in this process to wait on.
        self.assertEqual(self._mint_counts(card), before,
                         "the refused act minted rows — a snapshot, a notice "
                         "or an arming — and the snapshot is the write that "
                         "can never be taken back")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM pg_locks WHERE "
                        "locktype='advisory'")
            self.assertEqual(cur.fetchone()[0], 0,
                             "the refusal itself left the lease held, so "
                             "every later confession of this correction "
                             "would wait on a lock nobody is using")
        free = confession_mod._ONE_CONFESSION_AT_A_TIME.acquire(blocking=False)
        if free:
            confession_mod._ONE_CONFESSION_AT_A_TIME.release()
        self.assertTrue(free,
                        "the refusal left the module lock held — every later "
                        "confession in this process would block forever")

    def test_the_double_arm_refusal_names_EVERY_prior_notice(self):
        """**A REFUSAL THAT LISTS SOME OF THE WORLD IS A REFUSAL THAT
        MISLEADS.** The message claimed to say what had already happened
        to this correction, and named only the notices it KEYED on — so
        with two priors on the card (a stranded orphan that never flew
        AND a confession that did) it named the flown one and left the
        orphan invisible, on the gravest act in this system.

        Both must appear, each with its state and whether it is armed;
        and the ONE that refuses must still be the armed one — the orphan
        is listed, never counted (that distinction is
        `test_a_STRANDED_first_attempt...` one witness up)."""
        card, notice, _snap, harmed = self._a_signed_notice()
        self._seed_contact(harmed, "+12015550178")
        ev = self._sealed_correction(card, notice, [harmed])
        orphan = self._a_stranded_orphan(card, ev)
        flown = authorize_confession_send(
            self.conn, tenant_id=T, card_id=card, correction_event_id=ev,
            expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        run_send(self.conn, tenant_id=T, outbox_id=self._armed_outbox(flown),
                 claimant="c1c-two-prior", adapter=SmsAdapter())
        with self.assertRaises(ValueError) as caught:
            authorize_confession_send(
                self.conn, tenant_id=T, card_id=card, correction_event_id=ev,
                expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        said = str(caught.exception)
        self.assertIn(orphan, said,
                      "the refusal does not name the STRANDED prior notice "
                      "— the reader is shown a partial account of what has "
                      "already happened to this correction")
        self.assertIn(flown, said,
                      "the refusal does not name the notice that actually "
                      "flew, which is the one it is refusing on")
        self.assertIn("armed=True", said,
                      "the refusal does not say which prior notice is ARMED, "
                      "so its own list cannot be read")
        self.assertIn("armed=False", said,
                      "the refusal does not say which prior notice is "
                      "UNARMED — the orphan reads as a delivery")

    # ── the REFUSALS THAT USED TO FIRE AFTER THE IRREVERSIBLE SEAL ──
    def test_every_refusal_lands_BEFORE_the_irreversible_seal(self):
        """**A REFUSAL AFTER C1a's SEAL LEAVES AN ORPHAN IN AN INSERT-ONLY
        TABLE.** A door measured three of them on this path — a
        below-floor `urgency` (a plain argument), an ACTIVE send-freeze,
        and a payload with no reason — each refusing only once C1b was
        reached, by which time `mint_correction_audience` had already
        sealed a permanent audience nobody will ever approve. The freeze
        one is the gravest: the new path read the system's gravest switch
        AFTER its one irreversible write, which is the exact law C1b's
        cure-3 door landed one function over ("the freeze rides the ACT").

        And the no-reason case was an untyped `KeyError` out of
        `payload["reason"]` — a caller's `except ValueError` would not
        catch it, on the boundary whose whole contract is a NAMED
        refusal."""
        card, notice, _snap, harmed = self._a_signed_notice()
        ev = self._sealed_correction(card, notice, [harmed])
        before = self._mint_counts(card)

        # (a) a class below canon's safety floor — a plain argument
        with self.assertRaises(ValueError) as caught:
            authorize_confession_send(
                self.conn, tenant_id=T, card_id=card, correction_event_id=ev,
                expiry=EXPIRY, urgency="routine", authorizer=_NA1_AUTHORIZER)
        self.assertIn("floor", str(caught.exception).lower())
        self.assertEqual(self._mint_counts(card), before,
                         "a below-floor confession SEALED an audience "
                         "before refusing")

        # (b) an ACTIVE send-freeze — canon's unbuilt two-person ceremony
        set_freeze(self.conn, actor_ref="dean-rivera",
                   reason="a channel hijack is suspected", frozen=True,
                   tenant_id=T)
        try:
            with self.assertRaises(ValueError) as caught:
                authorize_confession_send(
                    self.conn, tenant_id=T, card_id=card,
                    correction_event_id=ev, expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
            self.assertIn("two-person", str(caught.exception).lower())
        finally:
            set_freeze(self.conn, actor_ref="dean-rivera",
                       reason="the investigation closed", frozen=False,
                       tenant_id=T)
        self.assertEqual(self._mint_counts(card), before,
                         "the gravest switch was read AFTER the one "
                         "irreversible write — a sealed audience survives "
                         "a live freeze")

        # (c) a correction payload with NO reason. `issue_correction`
        #     refuses a blank one, so the row is staged directly — the
        #     same door the machine-actor sabotage uses.
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id FROM spine.events WHERE tenant_id=%s "
                        "AND card_id=%s AND literal='notice.approved' "
                        "ORDER BY seq LIMIT 1", (T, card))
            approved_event = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,'correction.issued',%s)",
                (T, card, json.dumps({
                    "corrects_event_id": approved_event,
                    "corrects_notice_id": notice,
                    "harmed_recipients": [harmed],
                    "_actor": {"type": "human", "ref": "dean-rivera"}})))
        fold_staging(self.conn, tenant_id=T)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id FROM spine.events WHERE tenant_id=%s "
                        "AND card_id=%s AND literal='correction.issued' "
                        "ORDER BY seq DESC LIMIT 1", (T, card))
            reasonless = str(cur.fetchone()[0])
        before = self._mint_counts(card)
        with self.assertRaises(ValueError) as caught:
            authorize_confession_send(
                self.conn, tenant_id=T, card_id=card,
                correction_event_id=reasonless, expiry=EXPIRY,
                authorizer=_NA1_AUTHORIZER)
        self.assertIn("reason", str(caught.exception).lower(),
                      "the refusal does not name the missing words — an "
                      "untyped KeyError is not a refusal")
        self.assertIn(reasonless, str(caught.exception),
                      "the refusal does not name the correction event, so "
                      "it came from downstream and not from the boundary")
        self.assertEqual(self._mint_counts(card), before,
                         "a reasonless correction SEALED an audience "
                         "before refusing")

    # ── END TO END: the event → the wire → EXACTLY the harmed, at 2:14 AM ──
    def test_the_confession_reaches_EXACTLY_the_harmed_inside_the_window(self):
        """**THE WHOLE OF C1, DRIVEN AS A PRODUCTION PATH.** A named human
        issues the correction; the wiring mints the audience, binds the
        approval, seats the expiry and arms the rail; the send worker drives
        it. Inside a LIVE quiet window — every comfort lever says HOLD — and
        the confession goes now, to the harmed person and to nobody else.
        Canon: *"the confession outranks the comfort feature, always; 'we
        tell that person first' cannot wait for morning."*"""
        card, notice, _snap, harmed = self._a_signed_notice(bystanders=1)
        bystander = f"{harmed}-b0"
        self._seed_contact(harmed, "+12015550170")
        self._seed_contact(bystander, "+12015550171")
        self._quiet_hours_cover_now()
        ev = self._sealed_correction(card, notice, [harmed])
        cnotice = authorize_confession_send(
            self.conn, tenant_id=T, card_id=card, correction_event_id=ev,
            expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        sms = SmsAdapter()
        out = run_send(self.conn, tenant_id=T,
                       outbox_id=self._armed_outbox(cnotice),
                       claimant="c1c-wire", adapter=sms)
        self.assertEqual(sms.sent, ["+12015550170"],
                         "the confession did not reach exactly the harmed "
                         "person's phone, now — either it was held for "
                         "morning or it texted a bystander")
        self.assertEqual(out["deferred"], 0,
                         "a leg of the confession was held for the window")
        self.assertEqual(out["accepted"], 1)
        self.assertEqual(
            [(r[0], r[1], r[2]) for r in self._delivery_rows(cnotice)],
            [(harmed, "sms", "dispatched")],
            "the per-person delivery record is not tied to the CONFESSION's "
            "own notice, one row, the harmed person alone")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE notice_id=%s",
                        (cnotice,))
            self.assertEqual(cur.fetchone()[0], "notice_active")

    # ── the THIRD TRIAD LEG: an expiry a human chose, not a seed ──
    def test_the_confession_flies_on_the_CALLERS_expiry_not_D6s_default(self):
        """§5.6's triad is *owner · approval · expiry*, and C1b seats the
        first two while `send.py`'s dispatch move seats the third from an
        UNRATIFIED 7-day seed (fork D6, the founder's). A confession that
        flew on that seed would carry a next-update nobody chose. So C1c
        seats an EXPLICIT expiry BEFORE the rail is armed — and refuses a
        past or clockless one rather than sealing a notice that is over
        before it is sent."""
        card, notice, _snap, harmed = self._a_signed_notice()
        self._seed_contact(harmed, "+12015550172")
        ev = self._sealed_correction(card, notice, [harmed])
        cnotice = authorize_confession_send(
            self.conn, tenant_id=T, card_id=card, correction_event_id=ev,
            expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        with self.conn.cursor() as cur:
            cur.execute("SELECT expiry, state FROM spine.notices WHERE "
                        "notice_id=%s", (cnotice,))
            expiry, state = cur.fetchone()
        self.assertEqual(expiry, EXPIRY, "the expiry was not seated BEFORE "
                         "flight — the notice would have reached the wire "
                         "carrying D6's unratified default")
        self.assertEqual(state, "approved", "the expiry write moved the "
                                            "notice's state")
        run_send(self.conn, tenant_id=T, outbox_id=self._armed_outbox(cnotice),
                 claimant="c1c-expiry", adapter=SmsAdapter())
        with self.conn.cursor() as cur:
            cur.execute("SELECT expiry FROM spine.notices WHERE notice_id=%s",
                        (cnotice,))
            after = cur.fetchone()[0]
        self.assertEqual(after, EXPIRY, "the dispatch move overwrote the "
                         "chosen expiry — COALESCE must respect it")
        self.assertGreater(
            abs(after - (datetime.now(timezone.utc) + timedelta(days=7))),
            timedelta(hours=1),
            "the notice flew on something indistinguishable from D6's "
            "7-day seed, so this witness could not tell them apart")

    def test_an_expiry_already_past_or_without_a_clock_is_REFUSED(self):
        card, notice, _snap, harmed = self._a_signed_notice()
        ev = self._sealed_correction(card, notice, [harmed])
        for bad in (datetime.now(timezone.utc) - timedelta(minutes=1),
                    datetime.now().replace(tzinfo=None) + timedelta(days=2)):
            with self.assertRaises(ValueError) as caught:
                authorize_confession_send(
                    self.conn, tenant_id=T, card_id=card,
                    correction_event_id=ev, expiry=bad, authorizer=_NA1_AUTHORIZER)
            self.assertIn("expiry", str(caught.exception).lower())
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.notices WHERE "
                        "tenant_id=%s AND card_id=%s AND harm_correction",
                        (T, card))
            self.assertEqual(cur.fetchone()[0], 0,
                             "a confession notice survived an expiry refusal")
            # AND THE IRREVERSIBLE WRITE LEAST OF ALL: the expiry is checked
            # before the event is even read, so C1a's INSERT-only seal must
            # never have run.
            cur.execute("SELECT count(*) FROM spine.impact_snapshots WHERE "
                        "tenant_id=%s AND card_id=%s AND harm_correction",
                        (T, card))
            self.assertEqual(cur.fetchone()[0], 0,
                             "an expiry refusal SEALED a confession audience")

    # ── THE REACH TALLY: D-034's provable "we told that person" ──
    def test_the_reach_tally_names_EVERY_harmed_person_from_the_RECORD(self):
        """One tally row per harmed person, derived from the sealed stores
        alone, and tied back to the correction event that named them.

        **THE SUPPRESSED ENDPOINT READS `suppressed`, AND THAT IS THE
        FOUNDER'S R1 (FRONTIER COUNCIL, 2026-08-12) — THE FORK THIS LINE
        WAS WAITING FOR.** `h-stopped`'s endpoint carries a LIVE
        `channel_suppressions` STOP. Until R1 the confession RODE PAST it
        — composed `safety_adjacent` at the `urgent` floor, it fell inside
        Q-38's override band and this assertion read `reached`, with the
        sentence *"if this flips, the founder ruled the consent fork"*
        standing where the flip would land. **He ruled it: NO OVERRIDE. A
        harm_correction NEVER transmits through a STOP/revoked consent;
        the suppressed obligation opens the restore-reach path and a NAMED
        HUMAN carries the apology by hand.** So the tally now reads the
        person as SUPPRESSED — still named, still owed, never dropped —
        and `send.py`'s guard is what makes it so. Q-38 itself is
        untouched (five classes, ruled 2026-08-08, SETTLED LAW as built):
        an ordinary urgent notice still overrides an opt-out, which
        `test_consent_carveout` and `test_cascade_wire` hold. The law that
        moved is `harm_correction`'s alone.
        The dedicated witnesses for the ruled law — the band control, the
        wire, and the restore-reach chain it opens — are the two below."""
        card, notice, _snap, clean = self._a_signed_notice(bystanders=2)
        stopped, unreachable = f"{clean}-b0", f"{clean}-b1"
        self._seed_contact(clean, "+12015550173")
        self._seed_contact(stopped, "+12015550174")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.channel_suppressions (tenant_id, channel, "
                "endpoint, suppressed, source, as_of) VALUES "
                "(%s,'sms','+12015550174',true,'sms_stop',%s)",
                (T, NOW - timedelta(hours=2)))
        self._the_stop_really_stops("+12015550174", stopped, card)
        harmed = [clean, stopped, unreachable]
        ev = self._sealed_correction(card, notice, harmed)
        cnotice = authorize_confession_send(
            self.conn, tenant_id=T, card_id=card, correction_event_id=ev,
            expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        # BEFORE THE WIRE: the tally already names all three, because its
        # spine is the SEALED AUDIENCE and not the delivery rows. A tally
        # built the other way round would report an unsent confession as a
        # complete one — three names missing, nothing visibly wrong.
        armed = confession_reach(self.conn, tenant_id=T, notice_id=cnotice)
        self.assertEqual(
            {m: v["outcome"] for m, v in armed["harmed"].items()},
            {m: "no_delivery_record" for m in harmed},
            "an ARMED-but-unsent confession does not read as owed to "
            "everyone it names")
        sms = SmsAdapter()
        run_send(self.conn, tenant_id=T, outbox_id=self._armed_outbox(cnotice),
                 claimant="c1c-tally", adapter=sms)

        tally = confession_reach(self.conn, tenant_id=T, notice_id=cnotice)
        self.assertEqual(sorted(tally["harmed"]), sorted(harmed),
                         "the tally does not name every person the "
                         "correction named — a harmed person missing from "
                         "the tally is the silent drop it exists to prevent")
        self.assertEqual(tally["harmed"][clean],
                         {"outcome": "pending",
                          "channels": {"sms": "dispatched"}})
        self.assertEqual(tally["harmed"][stopped],
                         {"outcome": "suppressed",
                          "channels": {"sms": "endpoint_suppressed"}},
                         "R1: a harm_correction transmitted through a live "
                         "endpoint STOP. A person who said STOP was messaged "
                         "anyway by the one class that feels most righteous — "
                         "the founder ruled NO OVERRIDE, and the apology is a "
                         "named human's to carry by hand")
        self.assertEqual(tally["harmed"][unreachable],
                         {"outcome": "suppressed",
                          "channels": {"sms": "endpoint_suppressed"}},
                         "a harmed person with no endpoint must read as "
                         "SUPPRESSED — never as reached, never as absent")
        self.assertEqual(tally["correction_event_id"], ev,
                         "the tally is not tied back to the correction event "
                         "that named these people")
        self.assertEqual(tally["notice_id"], str(cnotice))
        self.assertEqual(sorted(sms.sent), ["+12015550173"],
                         "the wire and the tally disagree about who was "
                         "reached — and the STOPPED endpoint must not be on "
                         "the wire at all (R1)")

    # ── R1 · FORK #3 — NO OVERRIDE, THE HUMAN HAND (founder, 2026-08-12) ──
    def _confession_over_a_live_STOP(self, tag, clean_ep, stopped_ep):
        """THE R1 FIXTURE, built through the PRODUCTION PATH — a real
        confession whose harmed set holds one person under a LIVE endpoint
        STOP and one clean bystander to serve as the reached control.

        Nothing is hand-flipped: C1a mints the harmed audience, C1b composes
        and approves the re-notify, and the notice reaches the wire on §5.7's
        outbox rail. The confession therefore carries its OWN production
        flags — `safety_adjacent` at the `urgent` floor — which is precisely
        what puts it INSIDE Q-38's override band and makes the refusal
        load-bearing rather than incidental.

        **THE ENDPOINTS ARE PARAMETERS AND MUST BE UNIQUE IN THIS FILE.** A
        `channel_suppressions` STOP is keyed on (tenant, channel, endpoint)
        and lives for the whole class's shared database, so reusing a number
        another witness texts silently suppresses THAT test instead. Measured
        the hard way: the first cut of this helper borrowed `+12015550176` and
        turned `test_a_STRANDED_first_attempt…` red.

        Returns `(card, cnotice, clean, stopped, sms)` with the wire driven."""
        card, notice, _snap, clean = self._a_signed_notice(bystanders=1)
        stopped = f"{clean}-b0"
        self._seed_contact(clean, clean_ep)
        self._seed_contact(stopped, stopped_ep)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.channel_suppressions (tenant_id, channel, "
                "endpoint, suppressed, source, as_of) VALUES "
                "(%s,'sms',%s,true,'sms_stop',%s)",
                (T, stopped_ep, NOW - timedelta(hours=2)))
        # THE POSITIVE CONTROL FOR THE STOP ITSELF: this row is LIVE and
        # really does suppress an ORDINARY notice to this exact endpoint.
        # Without it, "the confession did not transmit" goes green just as
        # loudly against a superseded row or a typo'd endpoint.
        self._the_stop_really_stops(stopped_ep, stopped, card)
        ev = self._sealed_correction(card, notice, [clean, stopped])
        cnotice = authorize_confession_send(
            self.conn, tenant_id=T, card_id=card, correction_event_id=ev,
            expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        # THE DANGEROUS-SHAPE CONTROL — the half that makes this a witness of
        # R1 and not of an accident. If the confession did NOT sit inside the
        # ratified band, "it refused" would prove nothing about the override:
        # it would only mean nothing was overriding.
        with self.conn.cursor() as cur:
            cur.execute("SELECT urgency, safety_adjacent, harm_correction "
                        "FROM spine.notices WHERE notice_id = %s", (cnotice,))
            urgency, safety_adjacent, harm_correction = cur.fetchone()
        self.assertTrue(harm_correction,
                        "the fixture's notice is not a harm_correction, so "
                        "this witnesses some other class entirely")
        self.assertTrue(
            safety_adjacent or urgency in ("urgent", "critical"),
            "the confession does NOT sit in Q-38's override band "
            f"({urgency!r}, safety_adjacent={safety_adjacent}), so 'it "
            "refused even inside the band' is a claim about nothing — this "
            "control is the whole reason the refusal below is load-bearing")
        sms = SmsAdapter()
        run_send(self.conn, tenant_id=T,
                 outbox_id=self._armed_outbox(cnotice),
                 claimant=f"r1-{tag}", adapter=sms)
        return card, cnotice, clean, stopped, sms

    def test_a_HARM_CORRECTION_does_NOT_transmit_through_a_STOP(self):
        """**R1, THE LAW: A HARM_CORRECTION NEVER TRANSMITS THROUGH A STOP —
        EVEN THOUGH ITS OWN URGENCY SITS IN THE OVERRIDE BAND.**

        The founder ruled fork #3 on 2026-08-12 (FRONTIER COUNCIL): *"a
        harm_correction NEVER transmits through a STOP/revoked consent; the
        suppressed endpoint's obligation opens the restore-reach path and a
        NAMED HUMAN carries the apology by hand. The machine binds its own
        power where it feels most righteous."*

        **THE SHAPE THIS GUARDS WAS NOT HYPOTHETICAL — IT WAS THE LIVE
        PRODUCTION PATH.** Every confession `compose_and_approve_confession`
        composes carries `safety_adjacent=True` at the `urgent` floor, and
        `send.py`'s carve-out was `safety_adjacent or urgency in
        ('urgent','critical')` — so before the guard, EVERY confession rode
        past EVERY member STOP, and `test_the_reach_tally_…` above measured
        it doing exactly that. The cure is one term on that line
        (`not harm_correction and (…)`), at the ONE place all dispatch routes
        through — `run_send`'s mint, the sole writer of
        `spine.delivery_projections`.

        **Q-38 IS NOT TOUCHED, AND THE CONTROLS PROVE IT.** `_the_stop_
        really_stops` shows the row suppressing an ordinary notice;
        `test_consent_carveout` and `test_cascade_wire`'s
        `test_the_Q38_BAND_still_OVERRIDES_a_COMPLAINT_SUPPRESSION` show an
        ordinary URGENT notice still riding the band through an opt-out. The
        band is intact for the five classes he ruled; `harm_correction` is
        the one class now held out of it.

        SABOTAGE (drop `not harm_correction` from `send.py`'s
        `emergency_override`): the stopped endpoint is back on the wire and
        both the wire assertion and the row assertion go RED."""
        _card, cnotice, clean, stopped, sms = self._confession_over_a_live_STOP(
            "fork3", "+12015550180", "+12015550181")
        # ① THE WIRE — the bytes never left for the person who said STOP,
        #    and DID leave for the clean person (so this is not a dead send).
        self.assertEqual(
            sms.sent, ["+12015550180"],
            "R1 VIOLATED: the harm_correction transmitted through a live "
            "STOP. A person who revoked consent was messaged anyway by the "
            "one class that feels most righteous about doing it")
        # ② THE RECORD — the suppression is written per person with its
        #    reason, never a silent drop (and `opted_out` is the word the
        #    restore-reach path reads to know the obligation SURVIVES).
        rows = {(m, ch): (st, d) for m, ch, st, d in
                self._delivery_rows(cnotice)}
        self.assertEqual(
            rows[(stopped, "sms")], ("endpoint_suppressed", "opted_out"),
            "the refused confession left no honest row — a person not "
            "messaged must be recorded as withheld, with the reason")
        self.assertEqual(
            rows[(clean, "sms")][0], "dispatched",
            "the clean harmed person was not reached either — the send is "
            "broken and the refusal above proves nothing")
        # ③ THE COVENANT SURFACE agrees: still NAMED, still owed, and never
        #    reported as told (D-034's "did we tell that person?").
        tally = confession_reach(self.conn, tenant_id=T, notice_id=cnotice)
        self.assertEqual(tally["harmed"][stopped]["outcome"], "suppressed",
                         "the reach tally called a suppressed confession "
                         "REACHED — the sealed surface would be claiming a "
                         "delivery that never happened")
        self.assertIn(stopped, tally["harmed"],
                      "the person dropped OFF the tally — a refusal must "
                      "never become a disappearance")

    def test_the_SUPPRESSED_confession_OPENS_the_restore_reach_task(self):
        """**R1's SECOND HALF: THE OBLIGATION SURVIVES, AND IT OPENS A TASK A
        NAMED HUMAN WORKS.** The refusal above is only half the ruling — a
        confession that simply vanished at the STOP would leave a harmed
        person owed an apology nobody is carrying. `restore_reach.py`'s
        `_OBLIGATION_SURVIVES` already holds `opted_out` (canon's
        endpoint-invalidation law, ARCHITECTURE.md:462-475), so the row
        `send.py` writes IS the opener. This walks that chain end to end:
        live STOP → refused confession → `endpoint_suppressed` row →
        `derive_unreached` → an OPEN `restore_reach_tasks` row.

        The REACHED harmed person is the negative control: they get no task,
        because a last-inch queue that listed them would send a human
        chasing someone who already has the apology.

        **MEASURED, NOT WISHED — THE TASK OPENS `high_need = false`, AND
        THAT IS A FACT ABOUT THE CONFESSION'S OWN SNAPSHOT.**
        `_high_need` recovers the class from the notice's sealed
        `inclusion_traces`, and `mint_correction_audience` seals a named-harm
        Recipient with `declared`/`high_need` left False by construction
        (`confession.py:167-183` — "a named-harm inclusion carries none of
        those computed reasons"). So a harmed person's task opens ORDINARY
        even when that same person is high-need on the notice that harmed
        them. Asserted as it IS rather than as it should be: this is the
        honest place for whoever rules whether a confession's own task
        inherits the class (R6 puts `high_need == declared` until
        criteria-engine v2, so nothing here decides it)."""
        _card, cnotice, clean, stopped, _sms = (
            self._confession_over_a_live_STOP("chain", "+12015550182",
                                              "+12015550183"))
        opened = {o["member_ref"]: o for o in open_restore_reach_tasks(
            self.conn, tenant_id=T, notice_id=cnotice)}
        self.assertIn(
            stopped, opened,
            "the suppressed confession opened NO restore-reach task — the "
            "apology stops at the STOP and no human is told it is owed, "
            "which is the silent drop R1 exists to prevent")
        self.assertEqual(
            opened[stopped]["reason"], "endpoint_suppressed",
            "the task opened on the wrong reason — a human working the last "
            "inch must know the endpoint is dead, not that a clock ran out")
        self.assertTrue(opened[stopped]["opened"],
                        "no row was actually written — the task is a return "
                        "value and not a record")
        self.assertNotIn(
            clean, opened,
            "the REACHED harmed person was tasked too — the queue is a "
            "roster, not the open work")
        self.assertFalse(
            opened[stopped]["high_need"],
            "the confession's task now carries high_need — the measurement "
            "in this docstring is stale and the reading it records has "
            "changed; re-read `mint_correction_audience` before trusting it")
        # AND IT IS A ROW, not just a return value — the record a named human
        # comes to work, standing OPEN on the seat.
        with self.conn.cursor() as cur:
            cur.execute("SELECT reason, resolved_at FROM "
                        "spine.restore_reach_tasks WHERE tenant_id = %s AND "
                        "notice_id = %s AND member_ref = %s",
                        (T, cnotice, stopped))
            self.assertEqual(cur.fetchall(), [("endpoint_suppressed", None)],
                             "the standing task is not one OPEN row on the "
                             "record — the seat has nothing to show the human")

    def test_an_EMAIL_ONLY_harmed_person_at_the_ESP_reads_PENDING(self):
        """**D-034's QUESTION IS "DID WE TELL THAT PERSON?", AND ON EMAIL
        AN ESP's RECEIPT IS NOT AN ANSWER.** §5.6a
        (ARCHITECTURE.md:799) puts an ESP accept at `dispatched` and
        reserves `gateway_accepted` for the recipient MX's own SMTP 250 —
        two different mail servers, and only the second is theirs. While
        the worker recorded an ESP accept at the MX rung, this tally read
        `reached`: the covenant surface answered *"we told them"* on the
        strength of our own vendor's receipt, for a confession, which is
        the one message this system promises hardest.

        `dispatched` was ALREADY in `_PENDING` — the mapping was right
        and the fact under it was wrong, which is the quietest way a
        surface lies. Nothing changes here but the truth arriving.

        The person is EMAIL-ONLY on purpose: their sms leg is
        `endpoint_suppressed` for want of an endpoint, so `reached` can
        come from nowhere else, and `pending` is the honest word — the
        MX may still answer, or bounce."""
        card, notice, _snap, harmed = self._a_signed_notice()
        self._seed_contact(harmed, f"{harmed}@example.edu", channel="email")
        ev = self._sealed_correction(card, notice, [harmed])
        cnotice = authorize_confession_send(
            self.conn, tenant_id=T, card_id=card, correction_event_id=ev,
            expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        email = EmailAdapter()
        run_send(self.conn, tenant_id=T,
                 outbox_id=self._armed_outbox(cnotice),
                 claimant="c1c-mailonly", adapter=SmsAdapter(),
                 email_adapter=email)
        self.assertEqual(email.sent, [f"{harmed}@example.edu"],
                         "the fallback never went, so this witness would "
                         "be measuring an unsent notice")
        tally = confession_reach(self.conn, tenant_id=T, notice_id=cnotice)
        self.assertEqual(
            tally["harmed"][harmed],
            {"outcome": "pending",
             "channels": {"email": "dispatched",
                          "sms": "endpoint_suppressed"}},
            "the confession tally called an ESP's receipt REACH — the "
            "recipient's own mail server has not spoken, and this is the "
            "surface that answers 'did we tell that person?'")

    # ── the TALLY's covenant key holds ONLY what the human signed ──
    def test_a_delivery_row_OUTSIDE_the_sealed_set_is_counted_never_HARMED(self):
        """A delivery row for someone the correction never named is a reach
        NOBODY SIGNED FOR. The tally must not hide it — and must not file it
        under `harmed`, which is the covenant key: it answers *"did we tell
        the people a named human said we harmed?"*, and a stranger silently
        joining that set makes the answer larger than the signature under
        it."""
        card, notice, _snap, harmed = self._a_signed_notice()
        stranger = f"{harmed}-stranger"
        ev = self._sealed_correction(card, notice, [harmed])
        cnotice = authorize_confession_send(
            self.conn, tenant_id=T, card_id=card, correction_event_id=ev,
            expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, detail) "
                "VALUES (%s,%s,%s,'sms','+12015550178','queued',%s)",
                (T, cnotice, stranger, "a reach nobody signed for"))
        tally = confession_reach(self.conn, tenant_id=T, notice_id=cnotice)
        self.assertEqual(sorted(tally["harmed"]), [harmed],
                         "a stranger's delivery row landed under HARMED — "
                         "the covenant key now holds someone no human named")
        self.assertEqual(tally["unsigned_deliveries"],
                         {stranger: {"outcome": "pending",
                                     "channels": {"sms": "queued"}}},
                         "the unsigned reach was hidden rather than counted")

    # ── the TIE-BACK: a recorded fact, never a derivation ──
    def test_the_tie_back_READS_the_recorded_correction_never_a_GUESS(self):
        """**TWO CORRECTIONS NAMING THE SAME HARMED SET, WHICH IS THE
        ORDINARY SHAPE OF AN EVOLVING INCIDENT** — a first naming, then a
        second one after more was understood. The tie-back used to be
        DERIVED from the one fact both rows commit to (the harmed set), so
        two corrections over the same people made it ambiguous and it
        reported `None`: D-034's *"which correction did we confess?"* had
        no answer at exactly the moment there was most to answer for.

        0087 records the key on the notice, so each confession says which
        sealed correction it is — exactly, and without asking the harmed
        set anything."""
        card, notice, _snap, harmed = self._a_signed_notice()
        self._seed_contact(harmed, "+12015550179")
        first = self._sealed_correction(card, notice, [harmed],
                                        reason="the room range was wrong")
        n1 = authorize_confession_send(
            self.conn, tenant_id=T, card_id=card, correction_event_id=first,
            expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        second = self._sealed_correction(
            card, notice, [harmed],
            reason="the exit we named was closed too — the same residents")
        self.assertNotEqual(first, second)
        n2 = authorize_confession_send(
            self.conn, tenant_id=T, card_id=card, correction_event_id=second,
            expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        self.assertEqual(
            confession_reach(self.conn, tenant_id=T,
                             notice_id=n1)["correction_event_id"], first,
            "the tie-back cannot say WHICH correction this confession is — "
            "two corrections named the same people, and a derivation has "
            "two true answers")
        self.assertEqual(
            confession_reach(self.conn, tenant_id=T,
                             notice_id=n2)["correction_event_id"], second)

    def test_a_confession_that_records_NO_correction_reads_NONE_not_a_GUESS(self):
        """The tie-back's `None` branch, and it is not a legacy strand: a
        confession composed straight through C1b records no correction
        event, because no sealed correction drove it. A single correction
        naming exactly these people sits on the card — so the old
        derivation WOULD have answered, uniquely and confidently, and it
        would still have been a guess about which act this notice belongs
        to. `None` is the honest reading, and it is what a reader must be
        able to distinguish from a recorded tie."""
        card, notice, _snap, harmed = self._a_signed_notice()
        ev = self._sealed_correction(card, notice, [harmed])
        conf = self._confession_snapshot(card, notice, harmed)
        direct = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=conf,
            approver_ref="dean-rivera", reason="reaching the harmed now",
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.events WHERE tenant_id=%s "
                        "AND card_id=%s AND literal='correction.issued'",
                        (T, card))
            self.assertEqual(cur.fetchone()[0], 1,
                             "precondition: exactly ONE correction on this "
                             "card, or a derivation would have refused for "
                             "ambiguity rather than guessed")
        self.assertIsNotNone(ev)
        self.assertIsNone(
            confession_reach(self.conn, tenant_id=T,
                             notice_id=direct)["correction_event_id"],
            "the tie-back GUESSED: this notice records no correction, and "
            "a correction that happens to name the same people is not the "
            "same fact as this confession's own provenance")

    # ── the TALLY's sabotage: point it at the guidance that HARMED ──
    def test_the_tally_REFUSES_a_notice_that_is_not_a_confession(self):
        """Pointed at the harming notice — an ordinary notice with a real
        SIGNED audience behind it — the tally must REFUSE, not report.
        An ordinary notice has recipients; it has no HARMED, and a tally
        that answered would invent a confession that never happened.

        **WHAT THIS ACTUALLY MEASURES, AFTER THE 2026-08-14 MUTATION SWEEP
        (kept, annotated, never weakened):** the `harm_correction` gate
        alone. Two further claims inside `confession_reach` came back
        GREEN under mutation and are annotated here rather than witnessed,
        because in both cases a witness would have to assert something
        that cannot fail today:

          * **`elif "endpoint_suppressed" in states:`** — the C1c door's
            P3c cure, which stopped `elif states:` reading a brand-new
            unmapped state as a member's own STOP. Reverting it to
            `elif states:` leaves the module GREEN, and the production
            docstring already says why: all nine of `0070`'s ratified
            states are mapped, so the branch it protects is unreachable
            until a migration adds a tenth. It is forward-looking code
            with an honest label, not a hole.
          * **the `UNION ... spine.declared_dependencies` half of the
            shield walk** — appending `AND false` to it leaves the module
            GREEN. It cannot fire on this path at all: C1a builds a
            confession's Recipients from `spine.memberships` alone, so
            every `reason_ref` a confession seals is a `membership_id`
            and never a `dep_id`. The half is `send.py`'s join carried
            whole (deliberately, per the production comment); on THIS
            read it is dead, and saying so is worth more than a witness
            that would pass on the other half.
        """
        card, notice, _snap, harmed = self._a_signed_notice()
        with self.assertRaises(ValueError) as caught:
            confession_reach(self.conn, tenant_id=T, notice_id=notice)
        self.assertIn("harm_correction", str(caught.exception).lower())
        with self.assertRaises(ValueError):
            confession_reach(
                self.conn, tenant_id=T,
                notice_id="00000000-0000-4000-8000-000000000000")

    # ═══ THE SECOND VACUOUS-WITNESS SWEEP (2026-08-14) ════════════════════
    # Four claims this file made that NOTHING drove, found by deleting the
    # exact production line each name rests on and running the module: GREEN
    # means the guard is a lie. Each cure below is isolating — it fails for
    # its own named line and stays green when a neighbouring leg is broken —
    # and each carries a positive control that genuinely exercises the leg.

    def test_C1a_REFUSES_an_audience_owed_to_NOBODY(self):
        """**C1a's OWN no-harmed refusal, which nothing drove until the
        2026-08-14 mutation sweep.** `mint_correction_audience` opens with
        *"a confession that knows no one it is owed to is not a
        confession"* — and the only witness for that sentence drove C1c
        (`test_a_correction_naming_NOBODY_or_NO_GUIDANCE_is_REFUSED`),
        whose own `if not harmed` fires one function EARLIER. C1a is a
        public boundary — this module imports it directly, and
        `_confession_snapshot` calls it — so the leg was subsumed at the
        only place it was driven and unwitnessed at the place it guards.

        WHAT IT COSTS: with `if not harmed:` replaced by `if False:` the
        act runs to completion. `member_ref = ANY('{}')` matches nothing,
        `unresolvable` is empty because `harmed` is empty, and
        `seal_assessment` — which refuses an un-deduped audience and a
        missing release but never an EMPTY one — writes an
        `impact_snapshot` with `recipient_count = 0` into the INSERT-only,
        ENABLE-ALWAYS-triggered table this module's header calls *"the only
        irreversible one"*. A confession sealed against nobody, permanently,
        on the card of a real incident.

        RED-first (2026-08-14): with that line neutered every
        `assertRaises` below fails and the seal count moves by three.
        """
        card, notice, _snap, ref = self._a_signed_notice()
        before = self._mint_counts(card)[0]
        for empty in ([], None, ["", "   "]):
            with self.subTest(harmed=empty):
                with self.assertRaises(ValueError) as caught:
                    mint_correction_audience(
                        self.conn, tenant_id=T, card_id=card,
                        corrected_notice_id=notice, harmed_recipients=empty)
                self.assertIn("no harmed member was named",
                              str(caught.exception),
                              "the refusal does not name what is missing")
        self.assertEqual(
            self._mint_counts(card)[0], before,
            "a confession owed to NOBODY was sealed into the INSERT-only "
            "impact_snapshots — the one write this system cannot take back")
        # THE POSITIVE CONTROL, and it drives the same line: a real harmed
        # member passes `if not harmed` and the seal happens, so the
        # refusals above are the guard and not a broken fixture.
        sid = mint_correction_audience(
            self.conn, tenant_id=T, card_id=card, corrected_notice_id=notice,
            harmed_recipients=[ref])
        self.assertEqual(self._count(sid), 1,
                         "the control did not seal — this witness proves "
                         "nothing about the refusal above")
        self.assertEqual(self._mint_counts(card)[0], before + 1,
                         "the control's seal is not on this card")

    def test_the_confession_seals_the_CURRENT_belief_never_a_SUPERSEDED_one(
            self):
        """**`AND superseded_at IS NULL` had no witness.** C1a's own
        comment says the read is *"limited to the institution's current
        belief"* — and every fixture in this file seeds exactly one live
        membership per person, so the predicate could be deleted and the
        suite could not tell.

        WHAT IT COSTS: `superseded_at` is how this schema records that a
        source RETRACTED what it said (0051: *"a correction is a NEW row
        plus a supersession stamp"*). Without the predicate the confession's
        Recipients are built from the retracted belief AS WELL as the live
        one, and `inclusion_traces.reason_refs` — the shield-walk keys the
        send worker and `confession_reach` resolve people through — is
        sealed carrying a membership the institution no longer holds, in a
        row that can never be corrected. The apology's own evidence would
        cite a reason we have withdrawn.

        RED-first (2026-08-14): with the predicate neutered to
        `AND (superseded_at IS NULL OR true)` the sealed trace carries TWO
        reason_refs and this fails on the set equality below.
        """
        card, notice, _snap, ref = self._a_signed_notice()
        # THE RETRACTED BELIEF, made the way the schema prescribes: the
        # fixture's own row is superseded and a fresh one mirrored beside
        # it. `_seed_member` stamped `mirrored_at = NOW`, and 0051's CHECK
        # has `superseded_at >= mirrored_at`.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.memberships SET superseded_at = %s "
                        "WHERE tenant_id=%s AND member_ref=%s",
                        (NOW + timedelta(hours=2), T, ref))
            self.assertEqual(cur.rowcount, 1,
                             "the fixture's membership was not superseded — "
                             "this witness would measure a world with no "
                             "retraction in it")
            # …and the SOURCE mirrors its correction as a NEW row, which
            # is the only shape 0050's
            # `memberships_one_assertion_per_source_and_window` admits: a
            # fresh assertion window, never a rewrite of the closed one.
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,'space-corr-1','residence',"
                "%s,'sis.housing',%s,%s)",
                (T, ref, NOW - timedelta(days=29), NOW - timedelta(hours=1),
                 NOW))
        with self.conn.cursor() as cur:
            cur.execute("SELECT membership_id::text, superseded_at IS NULL "
                        "FROM spine.memberships WHERE tenant_id=%s AND "
                        "member_ref=%s", (T, ref))
            rows = dict(cur.fetchall())
        live = {m for m, is_live in rows.items() if is_live}
        retracted = {m for m, is_live in rows.items() if not is_live}
        # BOTH HALVES EXIST, said rather than assumed: a witness that
        # cannot see the retracted row cannot claim the read excluded it.
        self.assertEqual(len(live), 1, "the fixture holds no single live "
                                       "belief for the harmed person")
        self.assertEqual(len(retracted), 1, "nothing was retracted, so the "
                                            "predicate has nothing to bite")
        sid = mint_correction_audience(
            self.conn, tenant_id=T, card_id=card, corrected_notice_id=notice,
            harmed_recipients=[ref])
        with self.conn.cursor() as cur:
            cur.execute("SELECT inclusion_traces FROM spine.impact_snapshots "
                        "WHERE snapshot_id=%s", (sid,))
            traces = cur.fetchone()[0]
        refs = {r for t in traces for r in t.get("reason_refs", ())}
        self.assertEqual(
            refs, live,
            "the confession's permanent seal cites a membership the "
            "institution RETRACTED — the apology's own evidence rests on a "
            "belief we withdrew, in a row that can never be corrected")

    def test_a_STALE_membership_is_SEALED_AS_STALE(self):
        """**`stale=(now - as_of) > timedelta(seconds=freshness)` had no
        witness.** C1a's comment calls it *"the same honest computation
        `resolve_people` makes against the borrowed freshness threshold"* —
        and no witness read `stale` out of a confession's sealed trace at
        all, so `stale=False` (the constant) passed the whole module.

        WHAT IT COSTS: §5.5 makes staleness its own DOUBT AXIS, and the
        seal is the permanent record of how good the evidence was. A
        confession whose every Recipient claims fresh evidence is a
        confession that cannot be audited for the one thing that most often
        makes an audience wrong.

        BOTH DIRECTIONS FIRE HERE, which is the whole difference between a
        witness and a constant: the fixture's membership is `as_of` four
        days back (`NOW`) against a borrowed threshold, and a second
        harmed person is mirrored `as_of` seconds ago. One seals `stale`
        True, the other False, and this asserts the pair.

        RED-first (2026-08-14): with the computation replaced by
        `stale=False` the STALE half fails; with it replaced by
        `stale=True` the FRESH half fails. Neither constant survives.
        """
        card, notice, _snap, ref = self._a_signed_notice()
        fresh_ref = f"{ref}-fresh"
        just_now = datetime.now(timezone.utc) - timedelta(seconds=5)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,'space-corr-1','residence',"
                "%s,'sis.housing',%s,%s)",
                (T, fresh_ref, NOW - timedelta(days=30), just_now, just_now))
        # THE THRESHOLD IS THE HARM'S OWN, and it has to be able to tell
        # the two apart or this witness measures nothing.
        _rel, _ver, thresholds = self._borrowed(_snap)
        freshness = int(thresholds.get("freshness_threshold_seconds", 0))
        self.assertGreater(freshness, 5,
                           "the borrowed freshness threshold cannot "
                           "separate a 5-second-old belief from a "
                           "four-day-old one — the control is blind")
        sid = mint_correction_audience(
            self.conn, tenant_id=T, card_id=card, corrected_notice_id=notice,
            harmed_recipients=[ref, fresh_ref])
        with self.conn.cursor() as cur:
            cur.execute("SELECT inclusion_traces FROM spine.impact_snapshots "
                        "WHERE snapshot_id=%s", (sid,))
            traces = cur.fetchone()[0]
            cur.execute("SELECT membership_id::text, member_ref FROM "
                        "spine.memberships WHERE tenant_id=%s AND "
                        "member_ref = ANY(%s)", (T, [ref, fresh_ref]))
            who = dict(cur.fetchall())
        by_member = {who[r]: t["stale"] for t in traces
                     for r in t.get("reason_refs", ())}
        self.assertIs(by_member.get(ref), True,
                      "a belief four days stale was sealed as FRESH "
                      "evidence — the confession's own doubt axis is a "
                      "constant, and the seal is permanent")
        self.assertIs(by_member.get(fresh_ref), False,
                      "a belief mirrored seconds ago was sealed as STALE — "
                      "the other constant, and it would make every "
                      "confession's evidence read as doubtful")

    def test_C1as_refusal_names_a_twice_named_ghost_ONCE(self):
        """**`sorted({...})` — the SET — had no witness.** The dedupe claim
        (*"one person named twice is one recipient"*) is held downstream by
        `dedupe()` and by SQL's `= ANY`, so turning the set comprehension
        into a list left `test_the_confession_names_exactly_the_harmed`
        green: `recipient_count` was 1 either way.

        The one thing the LINE itself decides is what the refusal SAYS.
        This is the smallest claim in this block and it is stated as such —
        the cost of it being false is a duplicated name in a sentence, not
        a person — but a line nothing can fail is a comment, and this one
        is code.

        RED-first (2026-08-14): with `sorted({...})` changed to
        `sorted([...])` the ghost is named twice and the count below is 2.

        **AND IT IS COUPLED TO ITS NEIGHBOUR, SAID PLAINLY (the door's
        F4).** This also reddens when `if unresolvable:` is neutered,
        because the deduped set is only OBSERVABLE through that
        refusal's message — there is no other reader of `harmed`'s
        shape. Nothing is stolen: the sibling that owns that leg
        (`test_a_harmed_member_with_no_membership_FAILS_LOUD`) fires
        alongside this one, so a reader of the failure sees both and the
        older witness keeps its proof. The isolation this cure does have
        is against the other C1a legs — the superseded-belief read, the
        staleness computation and the borrowed threshold context all
        move without touching it.
        """
        card, notice, _snap, ref = self._a_signed_notice()
        ghost = f"corr-twin-{self._n:03d}"
        with self.assertRaises(ValueError) as caught:
            mint_correction_audience(
                self.conn, tenant_id=T, card_id=card,
                corrected_notice_id=notice,
                harmed_recipients=[ghost, ref, ghost])
        said = str(caught.exception)
        # ~~self.assertEqual(said.count(ghost), 1,
        #                  "the refusal names one person twice — the harmed "
        #                  "set reached the message un-deduped")
        # POSITIVE CONTROL: the resolvable person is NOT in the refusal,
        # so the assertion above is reading the unresolvable list and not
        # a coincidence of the sentence.
        # self.assertNotIn(ref, said,
        #                  "the refusal names a member who DOES resolve — it "
        #                  "is not the unresolvable list being counted")~~
        # — RETIRED 2026-09-24 (U2i, door 4479 A1): the refusal names no ref,
        # so the set is read through the COUNT it states. The ghost named
        # twice beside one member who resolves is 1; the ghost counted twice
        # is 2, and so is the named set counted in place of the unresolvable.
        self.assertEqual([r for r in (ghost, ref) if r in said], [],
                         "the refusal names a ref")
        self.assertTrue(said.startswith("1 of the named harmed members "),
                        "the refusal's count is not the deduped set of the "
                        "unresolvable")

    def test_the_below_floor_refusal_is_C1bs_OWN_and_not_the_constructors(
            self):
        """**C1b's own urgency-floor check was fully subsumed.** Deleting
        `if urgency not in URGENCY_FLOOR` from
        `compose_and_approve_confession` left the module GREEN: the sibling
        floor in `compose_notice` (the C1b cure-3 door's F2, which made the
        floor a law about the LINEAGE) refuses the same call one function
        down, inside the same `conn.transaction()`, so
        `test_the_urgency_FLOOR_admits_critical_and_refuses_below_it` saw
        an identical rollback and an identical `"floor"` in the message.

        That duplication is DELIBERATE — C1b's docstring calls it defense
        in depth on one law — so the cure is not to delete either. It is to
        make the witness able to tell them apart, which is the only thing
        that keeps a defense-in-depth pair from silently becoming one
        guard: each sentence says WHERE it refused, and only C1b's names
        the delivery mechanic it is NOT arguing from.

        RED-first (2026-08-14): with C1b's check neutered the refusal is
        the constructor's and `assertIn` on C1b's own sentence fails; with
        the CONSTRUCTOR's check neutered instead, this stays GREEN and the
        constructor's own witness moves — which is what isolation means.
        """
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        with self.assertRaises(ValueError) as caught:
            compose_and_approve_confession(
                self.conn, tenant_id=T, card_id=card,
                confession_snapshot_id=conf, approver_ref="dean-rivera",
                reason="below the floor", urgency="routine",
                authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        said = str(caught.exception)
        self.assertIn("a confession is never held, whatever its class",
                      said,
                      "the refusal is not C1b's own — the act's floor check "
                      "was reached by the CONSTRUCTOR's, so C1b's guard is "
                      "a line nothing drives")
        self.assertNotIn("this constructor is where that class becomes",
                         said,
                         "the constructor answered first: C1b's own check "
                         "no longer lands before its transaction opens")
        # POSITIVE CONTROL: at the floor, C1b's check passes and the act
        # completes — the sentence above is a refusal, not a fixture that
        # cannot mint.
        cnotice = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=conf,
            approver_ref="dean-rivera", reason="at the floor",
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        self.assertIsNotNone(cnotice, "the control could not mint at the "
                                      "floor — this witness proves nothing")

    def test_the_ENTRY_freeze_read_refuses_BEFORE_anything_is_composed(self):
        """**C1b's ENTRY freeze read was subsumed too**, and by a guard
        that lands LATER. Deleting
        `_refuse_under_freeze(cur, tenant_id, composed=False)` from the top
        of C1b's transaction left the module GREEN, because
        `record_approval` reads the same two switches whenever the notice
        is a harm_correction — three statements further in, after the
        audience slot is seated and the notice composed. Everything rolls
        back either way, so
        `test_a_confession_under_an_ACTIVE_SEND_FREEZE_is_REFUSED` could
        not see the difference. C1b's own docstring already warns about
        exactly this shape: *"a guard that lands earlier silently steals
        the older guard's proof"* — here it was the reverse, a later guard
        covering an earlier one.

        The two refusals differ in the one place a human reads: `leaves`.
        C1b's entry check says NOTHING HAS BEEN COMPOSED; `record_approval`
        says no approval is recorded and the draft's fate is conditional.
        An operator meeting the second sentence has been told a draft may
        survive when none was ever made.

        RED-first (2026-08-14): with the entry read deleted the refusal is
        `record_approval`'s and the `assertIn` below fails.
        """
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        set_freeze(self.conn, actor_ref="dean-rivera",
                   reason="a channel hijack is suspected", frozen=True,
                   tenant_id=T)
        try:
            with self.assertRaises(ValueError) as caught:
                compose_and_approve_confession(
                    self.conn, tenant_id=T, card_id=card,
                    confession_snapshot_id=conf, approver_ref="dean-rivera",
                    reason="this must not fly on one signature",
                    authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
            said = str(caught.exception)
            self.assertIn("nothing has been composed and nothing approved",
                          said,
                          "the refusal came from a guard that lands AFTER "
                          "the notice is composed — C1b's entry read is a "
                          "line nothing drives")
            self.assertNotIn("no approval is recorded", said,
                             "`record_approval`'s later read answered "
                             "first: the entry read did not fire")
        finally:
            set_freeze(self.conn, actor_ref="dean-rivera",
                       reason="the investigation closed", frozen=False,
                       tenant_id=T)
        # POSITIVE CONTROL: with the switch DOWN the same call mints, so
        # the sentence above is the freeze speaking and not a broken act.
        self.assertIsNotNone(
            compose_and_approve_confession(
                self.conn, tenant_id=T, card_id=card,
                confession_snapshot_id=conf, approver_ref="dean-rivera",
                reason="the freeze is lifted and the harmed are owed this",
                authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2)),
            "the control could not mint with the freeze down")

    def test_a_LEASE_THAT_WAS_NOT_HELD_AT_RELEASE_is_RAISED_AFTER_the_act(
            self):
        """**`if not released:` had no witness.** C1c's `finally` READS
        `pg_advisory_unlock` rather than firing and forgetting, and the
        `RuntimeError` under it carries the gravest sentence in this
        module: the confession IS armed, and the mutual exclusion FAILED,
        so a concurrent second confession of this correction may have run
        unserialised and must be checked for. Deleting the check left the
        whole module green — the one branch whose entire job is to tell a
        human that the double-text guard may not have held.

        Driven the way `test_the_LEASE_OUTLIVES_the_acts_own_TRANSACTIONS`
        drives its probe: the lease is released ON THIS CONNECTION mid-act,
        so the `finally`'s own unlock finds nothing held and answers
        `false`. Nothing is faked — the production `SELECT
        pg_advisory_unlock(...)` is what returns it.

        RED-first (2026-08-14): with `if not released:` replaced by
        `if False:` the act returns a notice id and `assertRaises` fails.
        """
        card, notice, _snap, harmed = self._a_signed_notice()
        ev = self._sealed_correction(card, notice, [harmed])
        key = f"confession:{T}:{ev}"
        real_c1b = confession_mod.compose_and_approve_confession

        def release_the_lease_under_the_act(*a, **kw):
            out = real_c1b(*a, **kw)
            with self.conn.cursor() as cur:
                cur.execute("SELECT pg_advisory_unlock("
                            "hashtextextended(%s,0))", (key,))
                self.assertTrue(cur.fetchone()[0],
                                "the act was not holding its lease at C1b — "
                                "this witness would then be measuring its "
                                "own setup, not the release check")
            return out

        with mock.patch.object(confession_mod,
                               "compose_and_approve_confession",
                               release_the_lease_under_the_act):
            with self.assertRaises(RuntimeError) as caught:
                authorize_confession_send(
                    self.conn, tenant_id=T, card_id=card,
                    correction_event_id=ev, expiry=EXPIRY, authorizer=_NA1_AUTHORIZER)
        said = str(caught.exception)
        self.assertIn("was not held at release", said,
                      "the release was fired and forgotten")
        self.assertIn("unserialised", said,
                      "the refusal does not tell the operator WHAT to go "
                      "and check — a raise nobody can act on")
        # AND IT RAISED **AFTER** THE ACT, NEVER INSTEAD OF IT — the
        # sentence promises the confession is armed, so the rail is read.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT n.notice_id::text, n.expiry IS NOT NULL, EXISTS ("
                "  SELECT 1 FROM spine.outbox o WHERE o.tenant_id=n.tenant_id"
                "    AND o.side_effect_type='notice.dispatch'"
                "    AND o.payload_ref->>'notice_id' = n.notice_id::text) "
                "FROM spine.notices n WHERE n.tenant_id=%s AND n.card_id=%s "
                "AND n.correction_event_id=%s", (T, card, ev))
            rows = cur.fetchall()
        self.assertEqual(len(rows), 1, "the act did not complete — the "
                                       "raise landed INSTEAD of it")
        nid, has_expiry, armed = rows[0]
        self.assertTrue(has_expiry and armed,
                        "the confession is not expiry-seated and armed, so "
                        "the sentence this raise carries is false")
        self.assertIn(nid, said,
                      "the raise does not NAME the notice that IS armed, so "
                      "nobody can find what to check")

    def test_the_TALLY_REFUSES_a_confession_NO_HUMAN_HAS_SIGNED(self):
        """**`if snapshot_id is None:` in `confession_reach` had no
        witness.** Every tally witness here reads an APPROVED confession,
        so `_bound_snapshot_id` always answers — and replacing the check
        with `if snapshot_id is not None and False:` left the module
        GREEN.

        WHAT IT COSTS: the very next statement selects
        `inclusion_traces ... WHERE snapshot_id = NULL`, which matches no
        row, and `cur.fetchone()[0]` raises `TypeError: 'NoneType' object
        is not subscriptable`. So D-034's own surface — the read that
        exists to answer *"did we tell that person?"* — answers an
        unsigned confession with a Python traceback three frames in
        instead of the sentence that says there is no sealed harmed set
        because no human has signed one. This module's own ratio, stated
        one function over: a caller error is loud and NAMED.

        RED-first (2026-08-14): with the check neutered this raises
        `TypeError` and `assertRaises(ValueError)` fails.
        """
        card, notice, _snap, ref = self._a_signed_notice()
        conf = self._confession_snapshot(card, notice, ref)
        # A confession DRAFT that no human has approved — composed the
        # direct way C1b's own seams bullet names, so nothing about this
        # row is forged.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT COALESCE(MAX(audience_idx), -1) + 1 FROM "
                "spine.audiences WHERE tenant_id=%s AND card_id=%s",
                (T, card))
            idx = cur.fetchone()[0]
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,%s)", (T, card, idx))
        unsigned = compose_notice(
            self.conn, tenant_id=T, card_id=card, audience_idx=idx,
            owner_ref="dean-rivera", entities=[], urgency="urgent",
            safety_adjacent=True, harm_correction=True)
        self.assertIsNone(
            self._bound_snapshot(unsigned),
            "the draft carries an approval — this witness would be "
            "measuring the signed path it exists to exclude")
        with self.assertRaises(ValueError) as caught:
            confession_reach(self.conn, tenant_id=T, notice_id=unsigned)
        self.assertIn("carries no approval", str(caught.exception),
                      "the tally answered an unsigned confession with "
                      "something other than the reason it cannot answer")
        # POSITIVE CONTROL: the SAME card's signed confession tallies, so
        # the refusal above is the missing signature and not a tally that
        # cannot read this card at all.
        signed = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card, confession_snapshot_id=conf,
            approver_ref="dean-rivera", reason="reaching the harmed now",
            authorizer=_NA1_AUTHORIZER, expiry=NOW + timedelta(days=2))
        out = confession_reach(self.conn, tenant_id=T, notice_id=signed)
        self.assertEqual(set(out["harmed"]), {ref},
                         "the control could not tally a signed confession")


if __name__ == "__main__":
    unittest.main()
