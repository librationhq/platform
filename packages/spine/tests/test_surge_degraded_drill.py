"""Phase 3 Track P3-7 — Surge Drill and Degraded-Mode Drills.

Exercises the real production modules against live PostgreSQL 18 across four
end-to-end drills mandated by 3_Engineering.md section 8 ("a surge drill and a
degraded-mode drill (a channel, a model or a campus system down: toward human
review, never toward silence)"):

  1. SurgeDrill — intake flood past the structural admission cap and content
     burst throttle: overflow rows are durably persisted (never silently
     dropped), operator-tier intake is never starved, backlog and tripwire
     counts surface on the console read path (`console.intake_backlog` /
     `read_queue`), and standing-worker recovery (`drain_tick`) drains in the
     law's priority order (tripwire -> LEP -> normal) without loss or
     duplication.
  2. ModelDownDegradedDrill — LLM provider outage and confidence collapse:
     wire failures trip the durable breaker (`DbProviderHealth` /
     `spine.provider_health`), breaker-skipped and wire-failed cards land in
     `triage_review` with `raw_degraded` + `ASSIST_DEGRADED_BANNER`, LEP cards
     are floored ahead of ordinary degraded cards (`triage_order`), half-open
     recovery runs end-to-end through `run_pipeline` until healthy probes close
     the breaker, and honest low-confidence answers on an isolated tenant route
     to human review (`declined`, `assist_banner is None`) without tripping the
     outage breaker.
  3. ChannelDownDegradedDrill — outbound notify SMS channel outage and on-call
     paging SMS channel outage: refused and ambiguous deliveries are never
     dressed as delivered (`spine.delivery_projections`), wire refusals open
     `restore_reach` tasks immediately on the operator escalations surface
     (high-need first + any-hour page), ambiguous deliveries stay waiting
     inside `RECONCILIATION_WINDOW` and then reconcile -> resend once ->
     exhaust -> open an `outcome_unknown` `restore_reach` task, and a failing
     paging channel escalates primary -> backup -> `manual_required` on
     `open_dispatch` so a named human can record `record_manual_fallback` and
     `acknowledge_page`.
  4. CampusSystemDownDegradedDrill — external CMMS vendor unavailable,
     corrupted vendor response, and foreign divergence (`canceled`): work
     orders land `push_failed` with `workorder.sync_degraded` (never silently
     completed), cards remain active on `read_queue`, the per-card lease
     blocks duplicates, redacted `manual_entry_packet` + `record_manual_entry`
     and `abandon_draft` -> `OwnStore` recovery work cleanly, and foreign
     cancellation seals `workorder.conflict_detected` without closing the card.

Production writes, drains, routing, paging, restore-reach, escalations, and
folds run under the non-superuser `NOBYPASSRLS` application role (`spine_app`,
migration 0116) with `app.tenant_id` bound; the owner connection is kept only
for fixture seeding, harness clock advancement, and `read_queue`/`read_evidence`
(which execute `SET LOCAL ROLE spine_console_reader`, granted only to the
applying role in migration 0015).

Fictional data only (`@example.edu`, `555-01xx` dialable fictional range). No
external network or credentials.
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import page_delivery  # noqa: E402
from packages.spine.console.dispatch_read import open_dispatch  # noqa: E402
from packages.spine.console.escalation_read import read_escalations  # noqa: E402
from packages.spine.console.queue import (  # noqa: E402
    ASSIST_DEGRADED_BANNER, read_evidence, read_queue)
from packages.spine.escalation import sweep_stale  # noqa: E402
from packages.spine.intake.damper import (  # noqa: E402
    ADMISSION, BURST, headroom, overflow_age_seconds, submit_report,
    window_counts)
from packages.spine.intake.worker import drain_tick  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import (  # noqa: E402
    SendAmbiguous, SendRefused)
from packages.spine.notify.restore_reach import (  # noqa: E402
    open_restore_reach_tasks, resolve_restore_reach_task)
from packages.spine.notify.send import (  # noqa: E402
    RECONCILIATION_WINDOW, reconcile_ambiguous, release_deferred, run_send)
from packages.spine.paging import acknowledge_page, sweep_pages  # noqa: E402
from packages.spine.route.apply import route_card  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402
from packages.spine.triage.order import triage_order  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402
from packages.spine.understand.pipeline import BREAKER, run_pipeline  # noqa: E402
from packages.spine.workorder.contract import (  # noqa: E402
    Created, PollResult, Refused)
from packages.spine.workorder.store import (  # noqa: E402
    OwnStore, abandon_draft, draft_work_order, manual_entry_packet,
    record_manual_entry, record_poll)
from packages.spine.workorder.stub import StubbedVendor  # noqa: E402

# Unclaimed isolated synthetic tenant UUIDs for each drill leg.
SURGE_TENANT = "00000000-0000-4000-8000-000000003701"
MODEL_DOWN_TENANT = "00000000-0000-4000-8000-000000003702"
CHANNEL_DOWN_TENANT = "00000000-0000-4000-8000-000000003703"
CAMPUS_DOWN_TENANT = "00000000-0000-4000-8000-000000003704"
MODEL_CONFIDENCE_TENANT = "00000000-0000-4000-8000-000000003705"

DRILL_NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
AFTER_HOURS = lambda _now: "after_hours"        # noqa: E731
BUSINESS_HOURS = lambda _now: "business_hours"  # noqa: E731


def _open_app_conn(tenant_id: str | None = None):
    """Open an idle autocommit connection as `spine_app` (NOSUPERUSER,
    NOBYPASSRLS — migration 0116) so production drill calls run under real RLS."""
    conn = psycopg.connect(
        make_conninfo(db_util.DSN, options="-c role=spine_app"),
        autocommit=True)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT current_user, r.rolsuper, r.rolbypassrls "
            "FROM pg_roles r WHERE r.rolname = current_user")
        who = cur.fetchone()
        if who != ("spine_app", False, False):
            conn.close()
            raise AssertionError(
                f"expected non-superuser NOBYPASSRLS spine_app, got {who!r}")
        if tenant_id is not None:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
    return conn


def _seed_tenant(conn, tenant_id: str, slug: str, display_name: str) -> None:
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                    (tenant_id,))
        cur.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, %s, %s, true) ON CONFLICT DO NOTHING",
            (tenant_id, slug, display_name))


def _ontology_release(conn) -> str:
    with conn.cursor() as cur:
        cur.execute("SELECT release_id FROM spine.ontology_types "
                    "WHERE kind = 'edge' LIMIT 1")
        return cur.fetchone()[0]


def _seed_graph_release(conn, *, tenant_id: str, release_id: str,
                        note: str) -> str:
    ontology = _ontology_release(conn)
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO spine.releases (release_id, kind, ratified_by, "
            "ratified_at, note) VALUES (%s, 'graph', 'founder (drill P3-7)', "
            "'2026-08-12', %s)",
            (release_id, note))
        cur.execute(
            "INSERT INTO spine.graph_releases (tenant_id, release_id, "
            "ontology_release, compiled_from) VALUES (%s, %s, %s, %s)",
            (tenant_id, release_id, ontology,
             json.dumps({"source": "synthetic drill fixture",
                         "ingestion_run": "p3-7"})))
    return ontology


def _healthy_claim(step: str, graph_release: str, **overrides) -> dict:
    base = {"rationale": "synthetic drill answer", "confidence": 0.85}
    defaults = {
        "u1": {**base, "campus_relevant": True, "emergency_like": False,
               "person_implicating": False},
        "u2": {**base, "leaf": "access.entrance"},
        "u3": {**base, "graph_release_ref": graph_release,
               "candidates": [
                   {"entity_ref": "bldg-aspen", "rank": 1, "score": 0.92},
                   {"entity_ref": "bldg-cedar", "rank": 2, "score": 0.31},
               ]},
        "u4": {**base, "urgency": "routine", "safety_adjacent": False,
               "person_implicating": False},
        "u5": {**base},
        "u6": {**base},
        "u7": {**base, "issue_description": "west door opener jammed"},
        "u8": {**base},
    }
    return {**defaults[step], **overrides}


class _FailingSmsWire:
    """External SMS transport seam stub: refuses or dies ambiguous."""

    wire = "fake"

    def __init__(self, *, refuse=(), ambiguous=()):
        self.refuse = set(refuse)
        self.ambiguous = set(ambiguous)
        self.calls: list[tuple[str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.calls.append((endpoint, client_ref))
        if endpoint in self.refuse:
            raise SendRefused("upstream SMS provider returned 503")
        if endpoint in self.ambiguous:
            raise SendAmbiguous("TCP reset after request bytes left")
        return f"SM-{client_ref[:8]}"


class _CorruptedCmmsPort:
    """External CMMS seam stub returning a malformed non-name reference."""

    def create(self, request):
        return Created(their_ref="ERROR 502 bad gateway from campus CMMS")

    def poll(self, their_ref: str) -> PollResult:
        raise RuntimeError("unreachable campus CMMS")


class SurgeDrill(unittest.TestCase):
    """Leg 1: Surge past damper cap and burst throttle -> visible backlog,
    never silent drop, priority-ordered recovery via standing drain."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        _seed_tenant(cls.conn, SURGE_TENANT, "p37-surge-campus",
                     "P3-7 Surge Drill Campus")
        cls.app_conn = _open_app_conn(SURGE_TENANT)
        cls.addClassCleanup(cls.app_conn.close)

    def test_surge_overflows_visibly_and_drains_in_law_order_without_loss(self):
        cap = ADMISSION["unverified_per_window"]
        admitted_web_ids: list[str] = []

        # 1. Fill the structural unverified window up to the cap under spine_app.
        for i in range(cap):
            out = submit_report(
                self.app_conn, tenant_id=SURGE_TENANT,
                source_channel="member_web",
                reporter_ref=f"member-{i:02d}@example.edu",
                verification_tier="unverified",
                content_text=f"There is a baseline intake report number {i} for the North Hall.",
                provenance={"source": "member_web", "chain": "direct"})
            self.assertEqual(out["disposition"], "admitted")
            admitted_web_ids.append(out["report_id"])

        self.assertEqual(
            headroom(self.app_conn, tenant_id=SURGE_TENANT,
                     source_channel="member_web"), 0,
            "window must report zero headroom once the cap is reached")

        # 2. Drive a surge past the cap in reverse priority order:
        #    normal -> LEP Spanish -> emergency tripwire.
        normal_over = submit_report(
            self.app_conn, tenant_id=SURGE_TENANT, source_channel="member_web",
            reporter_ref="surge-normal@example.edu",
            verification_tier="unverified",
            content_text="There is an ordinary hallway light flickering in the Aspen West wing.",
            provenance={"source": "member_web", "chain": "direct"})
        lep_over = submit_report(
            self.app_conn, tenant_id=SURGE_TENANT, source_channel="member_web",
            reporter_ref="surge-lep@example.edu",
            verification_tier="unverified",
            content_text="El grifo del baño del segundo piso gotea mucho.",
            provenance={"source": "member_web", "chain": "direct"})
        tripwire_over = submit_report(
            self.app_conn, tenant_id=SURGE_TENANT, source_channel="member_web",
            reporter_ref="surge-fire@example.edu",
            verification_tier="unverified",
            content_text="There is a fire in the east stairwell, someone trapped.",
            provenance={"source": "member_web", "chain": "direct"})

        for name, disp in (("normal", normal_over), ("lep", lep_over),
                           ("tripwire", tripwire_over)):
            self.assertEqual(disp["disposition"], "overflowed",
                             f"{name} surge report must overflow, never drop")
            self.assertTrue(disp.get("overflow_id"))

        # Operator-tier intake is never starved by an unverified flood.
        op_out = submit_report(
            self.app_conn, tenant_id=SURGE_TENANT, source_channel="member_web",
            reporter_ref="ops-p37@example.edu",
            verification_tier="operator",
            content_text="The operator has logged a warning for the main chiller pressure.",
            provenance={"source": "member_web", "chain": "direct"})
        self.assertEqual(op_out["disposition"], "admitted")

        # 3. Verify durable overflow storage and console visibility.
        landed, queued = window_counts(
            self.app_conn, tenant_id=SURGE_TENANT, source_channel="member_web")
        self.assertEqual((landed, queued), (cap, 3))
        age = overflow_age_seconds(self.app_conn, tenant_id=SURGE_TENANT)
        self.assertIsNotNone(age)
        self.assertGreaterEqual(age, 0.0)

        page = read_queue(self.conn, tenant_id=SURGE_TENANT)
        self.assertEqual(page.total, cap + 1)
        self.assertEqual(page.backlog.waiting, 3)
        self.assertEqual(page.backlog.waiting_tripwire, 1)
        self.assertIsNotNone(page.backlog.oldest_enqueued_at)
        self.assertEqual(page.backlog.waiting_deferred, 0)

        # 4. Content-keyed burst throttle on an independent channel (member_sms)
        #    plus the emergency tripwire carve-out (corroboration never throttled).
        repeat_body = "There is a broken lamp on the path outside the Birch entrance."
        sms_repeat_results = [
            submit_report(
                self.app_conn, tenant_id=SURGE_TENANT,
                source_channel="member_sms",
                reporter_ref="+12015550171", verification_tier="unverified",
                content_text=repeat_body,
                provenance={"source": "member_sms", "chain": "direct"})
            for _ in range(BURST["identical_tolerance"] + 1)
        ]
        self.assertEqual(
            [r["disposition"] for r in sms_repeat_results],
            ["admitted"] * BURST["identical_tolerance"] + ["overflowed"],
            "near-duplicate burst past tolerance must defer to overflow")

        # Identical emergency reports bypass burst throttling (corroboration).
        for _ in range(BURST["identical_tolerance"] + 1):
            em = submit_report(
                self.app_conn, tenant_id=SURGE_TENANT,
                source_channel="member_sms",
                reporter_ref="+12015550172", verification_tier="unverified",
                content_text="Smell of gas in the Birch basement hallway.",
                provenance={"source": "member_sms", "chain": "direct"})
            self.assertEqual(em["disposition"], "admitted")

        page_with_deferred = read_queue(self.conn, tenant_id=SURGE_TENANT)
        self.assertEqual(page_with_deferred.backlog.waiting, 4)
        self.assertEqual(page_with_deferred.backlog.waiting_deferred, 1)

        # 5. Slide the member_web window deterministically (owner harness clock)
        #    and run the standing drain worker under spine_app; confirm
        #    law-order landing, word scrubbing, zero loss, and zero duplication.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.reports SET received_at = now() - "
                "make_interval(secs => %s) "
                "WHERE tenant_id = %s AND report_id = ANY(%s::uuid[])",
                (ADMISSION["window_seconds"] + 15, SURGE_TENANT,
                 admitted_web_ids))

        tick1 = drain_tick(self.app_conn, tenant_id=SURGE_TENANT)
        self.assertEqual(tick1["drained"], 3, tick1)

        # Confirm the 3 member_web overflow rows landed under their reserved IDs
        # in exact law order: tripwire_lexicon -> lep_low_confidence -> normal.
        reserved_ids = [
            tripwire_over["overflow_id"],
            lep_over["overflow_id"],
            normal_over["overflow_id"],
        ]
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT r.report_id::text, r.intake_priority, c.overlay, "
                "       s.staging_seq "
                "FROM spine.reports r "
                "JOIN spine.cards c ON c.tenant_id = r.tenant_id "
                "  AND c.card_id = r.card_id "
                "JOIN spine.event_staging s ON s.tenant_id = r.tenant_id "
                "  AND s.card_id = r.card_id AND s.literal = 'report.received' "
                "WHERE r.tenant_id = %s AND r.report_id = ANY(%s::uuid[]) "
                "ORDER BY s.staging_seq ASC",
                (SURGE_TENANT, reserved_ids))
            landed_rows = cur.fetchall()
        self.assertEqual(
            [(rid, prio, ov) for rid, prio, ov, _ in landed_rows],
            [
                (tripwire_over["overflow_id"], "tripwire_lexicon", "engaged"),
                (lep_over["overflow_id"], "lep_low_confidence", "none"),
                (normal_over["overflow_id"], "normal", "none"),
            ],
            "overflow drain must land tripwire first (with hold engaged), "
            "then LEP, then normal, preserving every reserved report ID")

        # Finished overflow rows are marked drained and scrubbed of reporter words.
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT payload, drained_at FROM spine.intake_overflow "
                "WHERE tenant_id = %s AND source_channel = 'member_web'",
                (SURGE_TENANT,))
            finished = cur.fetchall()
        self.assertEqual(len(finished), 3)
        for payload, drained_at in finished:
            self.assertIsNotNone(drained_at)
            self.assertEqual(payload, {"source_channel": "member_web"})

        # A second immediate tick drains nothing (idempotent; deferred SMS held).
        tick2 = drain_tick(self.app_conn, tenant_id=SURGE_TENANT)
        self.assertEqual(tick2["drained"], 0, tick2)

        # Expire the burst hold on the deferred SMS row and drain it too.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.intake_overflow SET not_before = now() - "
                "interval '1 second' WHERE tenant_id = %s "
                "AND source_channel = 'member_sms' AND drained_at IS NULL",
                (SURGE_TENANT,))
        tick3 = drain_tick(self.app_conn, tenant_id=SURGE_TENANT)
        self.assertEqual(tick3["drained"], 1, tick3)

        after_recovery = read_queue(self.conn, tenant_id=SURGE_TENANT)
        self.assertEqual(after_recovery.backlog.waiting, 0)
        self.assertEqual(after_recovery.backlog.waiting_deferred, 0)
        expected_total = (cap + 1 + 3
                          + (BURST["identical_tolerance"] + 1)
                          + (BURST["identical_tolerance"] + 1))
        self.assertEqual(after_recovery.total, expected_total)

        folded = fold_staging(self.app_conn, tenant_id=SURGE_TENANT)
        self.assertEqual(folded["quarantined"], 0, folded)
        # Ruling 165 (#2368): each of the 4 throttled overflow submissions
        # (3 capacity overflow + 1 burst-deferred SMS) atomically seals a
        # card-free `degrade.entered` audit event alongside the report events.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT literal, count(*) FROM spine.events "
                "WHERE tenant_id = %s GROUP BY literal",
                (SURGE_TENANT,))
            by_literal = dict(cur.fetchall())
        self.assertEqual(by_literal.get("report.received"), expected_total, by_literal)
        self.assertEqual(by_literal.get("degrade.entered"), 4, by_literal)
        self.assertEqual(folded["sealed"], expected_total + 4, folded)


class ModelDownDegradedDrill(unittest.TestCase):
    """Leg 2: Model provider outage + durable breaker trip + half-open recovery
    through `run_pipeline` + isolated confidence collapse -> human review
    (`triage_review`), never silence."""

    GRAPH_RELEASE = "p37-model-down-graph/v0"
    CONF_GRAPH_RELEASE = "p37-model-conf-graph/v0"
    OUTAGE_PROVIDER = "p37-drill-outage-provider"
    CONFIDENCE_PROVIDER = "p37-drill-confidence-provider"

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        for tenant_id, slug, name, rel, note in (
            (MODEL_DOWN_TENANT, "p37-model-down-campus",
             "P3-7 Model-Down Campus", cls.GRAPH_RELEASE,
             "model-down degraded drill campus graph"),
            (MODEL_CONFIDENCE_TENANT, "p37-model-conf-campus",
             "P3-7 Model-Confidence Campus", cls.CONF_GRAPH_RELEASE,
             "model-confidence degraded drill campus graph"),
        ):
            _seed_tenant(cls.conn, tenant_id, slug, name)
            ontology = _seed_graph_release(
                cls.conn, tenant_id=tenant_id, release_id=rel, note=note)
            with cls.conn.cursor() as cur:
                for node_id, label in (("bldg-aspen", "Aspen Hall"),
                                       ("bldg-cedar", "Cedar Library")):
                    cur.execute(
                        "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                        "ontology_release, node_id, node_type, label, "
                        "epistemic_class, provenance) VALUES (%s, %s, %s, %s, "
                        "'building', %s, 'asserted_fact', "
                        "'{\"source_document\":\"drill.pdf\"}')",
                        (tenant_id, rel, ontology, node_id, label))
        cls.app_conn = _open_app_conn(MODEL_DOWN_TENANT)
        cls.addClassCleanup(cls.app_conn.close)
        cls.conf_app_conn = _open_app_conn(MODEL_CONFIDENCE_TENANT)
        cls.addClassCleanup(cls.conf_app_conn.close)

    def _connect_app(self):
        return _open_app_conn()

    def _ingest(self, text: str, ref: str = "reporter-m@example.edu", *,
                conn=None, tenant_id: str = MODEL_DOWN_TENANT) -> dict:
        out = submit_report(
            conn or self.app_conn, tenant_id=tenant_id,
            source_channel="member_web", reporter_ref=ref,
            verification_tier="unverified", content_text=text,
            provenance={"source": "member_web", "chain": "direct"})
        self.assertEqual(out["disposition"], "admitted")
        return out

    def _run(self, sub: dict, call, health: DbProviderHealth, *,
             conn=None, tenant_id: str = MODEL_DOWN_TENANT,
             graph_release: str | None = None) -> dict:
        return run_pipeline(
            conn or self.app_conn, tenant_id=tenant_id, card_id=sub["card_id"],
            call=call,
            prompts={s: f"drill prompt for {s}" for s in C.STEPS},
            input_refs=[f"report:{sub['report_id']}"],
            model_for=lambda _step: ("drill-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            health=health,
            graph_release=graph_release or self.GRAPH_RELEASE)

    def test_provider_outage_trips_durable_breaker_and_routes_to_human_review(
            self):
        health = DbProviderHealth(self._connect_app,
                                  provider=self.OUTAGE_PROVIDER)
        reader_health = DbProviderHealth(self._connect_app,
                                         provider=self.OUTAGE_PROVIDER)

        def dead_wire(step, prompt, on_progress):
            raise ConnectionRefusedError("model provider endpoint unreachable")

        # 1. Drive min_samples failures to trip the durable provider breaker.
        outage_cards: list[str] = []
        bodies = [
            "There is a leaking sink in the bathroom on the first floor of Aspen.",
            "There is a flickering light in the hallway of the Cedar library.",
            "The door latch at the east exit of Aspen is sticking today.",
            "El grifo del segundo piso gotea desde anoche sin parar.",
        ]
        while len(bodies) < BREAKER["min_samples"]:
            bodies.append(
                f"There is an ordinary maintenance issue {len(bodies)} in the Aspen wing.")

        for idx in range(BREAKER["min_samples"]):
            sub = self._ingest(bodies[idx], ref=f"outage-{idx}@example.edu")
            res = self._run(sub, dead_wire, health)
            self.assertEqual(res["route"], "triage_review")
            self.assertEqual(res["causes"], ["transport_error"])
            outage_cards.append(sub["card_id"])

        # Durable health row records the outage across separate connections.
        self.assertTrue(
            reader_health.is_open,
            "durable provider breaker must be open across connections")

        # 2. While the breaker is open, a new LEP report skips the wire
        #    immediately, lands in triage_review (never dropped/silenced), and
        #    records honest breaker_open abstention.
        wire_calls: list[str] = []

        def spy_wire(step, prompt, on_progress):
            wire_calls.append(step)
            return _healthy_claim(step, self.GRAPH_RELEASE)

        lep_sub = self._ingest(
            "La puerta principal del edificio oeste no cierra bien hoy.",
            ref="outage-lep@example.edu")
        lep_res = self._run(lep_sub, spy_wire, health)
        self.assertEqual(wire_calls, [],
                         "open breaker must skip external model calls")
        self.assertEqual(lep_res["route"], "triage_review")
        self.assertEqual(lep_res["causes"], ["breaker_open"])

        # 3. Console queue surfaces the degraded banner, raw_degraded state,
        #    and abstention evidence; LEP triage floor hoists degraded LEP cards
        #    ahead of earlier ordinary degraded cards.
        page = read_queue(self.conn, tenant_id=MODEL_DOWN_TENANT)
        self.assertEqual(page.assist_banner, ASSIST_DEGRADED_BANNER)
        by_id = {r.card_id: r for r in page.rows}
        for cid in [*outage_cards, lep_sub["card_id"]]:
            self.assertIn(cid, by_id)
            self.assertEqual(by_id[cid].base, "triage_review")
            self.assertEqual(by_id[cid].assist_state, "raw_degraded")
            self.assertTrue(by_id[cid].floored)

        evidence = read_evidence(self.conn, tenant_id=MODEL_DOWN_TENANT,
                                 card_id=lep_sub["card_id"])
        self.assertEqual(len(evidence), 1)
        self.assertFalse(evidence[0].evidence_withheld)
        self.assertEqual(evidence[0].step, "u1")
        self.assertEqual(evidence[0].claim["abstained"], True)
        self.assertEqual(evidence[0].claim["cause"], "breaker_open")

        ordered = triage_order(self.app_conn, tenant_id=MODEL_DOWN_TENANT)
        rank_of = {row["card_id"]: idx for idx, row in enumerate(ordered)}
        self.assertLess(
            rank_of[lep_sub["card_id"]], rank_of[outage_cards[0]],
            "degraded LEP card must be floored ahead of earlier normal card")

        # 4. Half-open recovery driven purely through run_pipeline: elapse
        #    open_seconds before each half-open probe until healthy outcomes
        #    lower the rolling error rate below BREAKER["error_rate_to_open"]
        #    and close the durable breaker without manual health.record calls.
        probe_texts = [
            "The west stairwell handrail in Aspen has a loose bracket today.",
            "The north lobby bench in Cedar has a chipped wooden corner.",
            "The east radiator valve in Aspen is making a clicking noise.",
            "The south corridor drinking fountain in Cedar has low water flow.",
            "The main atrium bulletin board in Aspen has a broken glass latch.",
            "The ground floor study room blinds in Cedar will not roll up.",
            "The second floor copier room door in Aspen rubs against the frame.",
            "The basement bike rack anchor near Cedar is missing a bolt.",
            "The third floor projector screen in Aspen stops halfway down.",
            "The west terrace drain grate outside Cedar is clogged with leaves.",
        ]
        closed_via_pipeline = False
        for probe_idx in range(BREAKER["window"]):
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.provider_health SET opened_at = "
                    "now() - make_interval(secs => %s) WHERE provider = %s",
                    (BREAKER["open_seconds"] + 5, self.OUTAGE_PROVIDER))
            probe_calls: list[str] = []

            def recovering_wire(step, _prompt, on_progress):
                probe_calls.append(step)
                on_progress()
                return _healthy_claim(step, self.GRAPH_RELEASE)

            probe_sub = self._ingest(
                probe_texts[probe_idx],
                ref=f"probe-{probe_idx}@example.edu")
            probe_res = self._run(probe_sub, recovering_wire, health)
            if probe_idx == 0:
                # First half-open pass admits only the single u1 probe while
                # the rolling error rate remains above threshold; Rounds 2-3
                # stay gated as breaker_open.
                self.assertEqual(probe_calls, ["u1"])
                self.assertEqual(probe_res["route"], "triage_review")
                self.assertEqual(probe_res["causes"], ["breaker_open"])
                self.assertTrue(reader_health.is_open)
            if not reader_health.is_open:
                self.assertEqual(probe_res["route"], "continue")
                self.assertEqual(probe_res["degraded"], [])
                self.assertEqual(
                    set(probe_calls),
                    {"u1", "u2", "u3", "u4", "u6", "u7", "u8"},
                    "closing probe must open Rounds 2 and 3 within the same pass")
                closed_via_pipeline = True
                break

        self.assertTrue(
            closed_via_pipeline,
            "healthy half-open run_pipeline probes must close the durable breaker")
        self.assertFalse(reader_health.is_open)

        # Post-recovery report succeeds cleanly with no further clock advance.
        recovered_sub = self._ingest(
            "The automatic door opener at the west exit of Aspen needs a fix.",
            ref="recovered@example.edu")
        recovered_res = self._run(
            recovered_sub,
            lambda step, _p, on_progress: (
                on_progress(), _healthy_claim(step, self.GRAPH_RELEASE))[1],
            health)
        self.assertEqual(recovered_res["route"], "continue")
        self.assertEqual(recovered_res["degraded"], [])

        folded = fold_staging(self.app_conn, tenant_id=MODEL_DOWN_TENANT)
        self.assertEqual(folded["quarantined"], 0, folded)

    def test_confidence_collapse_routes_to_human_review_without_tripping_breaker(
            self):
        health = DbProviderHealth(self._connect_app,
                                  provider=self.CONFIDENCE_PROVIDER)

        def low_confidence_wire(step, _prompt, on_progress):
            on_progress()
            if step == "u2":
                return _healthy_claim(step, self.CONF_GRAPH_RELEASE,
                                      confidence=0.15)
            return _healthy_claim(step, self.CONF_GRAPH_RELEASE)

        sub = self._ingest(
            "There is an unusual noise in the utility corridor near the basement.",
            ref="low-conf@example.edu",
            conn=self.conf_app_conn, tenant_id=MODEL_CONFIDENCE_TENANT)
        res = self._run(
            sub, low_confidence_wire, health,
            conn=self.conf_app_conn, tenant_id=MODEL_CONFIDENCE_TENANT,
            graph_release=self.CONF_GRAPH_RELEASE)
        self.assertEqual(res["route"], "triage_review")
        self.assertEqual(res["degraded"], [])
        self.assertFalse(
            health.is_open,
            "low-confidence answer is not a wire outage and must not trip breaker")

        page = read_queue(self.conn, tenant_id=MODEL_CONFIDENCE_TENANT)
        self.assertIsNone(
            page.assist_banner,
            "honest low-confidence decline must not raise the outage banner")
        by_id = {r.card_id: r for r in page.rows}
        self.assertIn(sub["card_id"], by_id)
        self.assertEqual(by_id[sub["card_id"]].base, "triage_review")
        self.assertEqual(by_id[sub["card_id"]].assist_state, "declined")

        folded = fold_staging(self.conf_app_conn,
                              tenant_id=MODEL_CONFIDENCE_TENANT)
        self.assertEqual(folded["quarantined"], 0, folded)


class ChannelDownDegradedDrill(unittest.TestCase):
    """Leg 3: Outbound notify SMS channel down AND on-call paging channel down
    -> honest delivery state, immediate restore-reach tasks + high-need paging,
    and paging manual fallback open to a named human."""

    GRAPH_RELEASE = "p37-channel-down-graph/v0"
    SPACE_ID = "space-p37-cedar"
    OPERATOR = "ops-p37-lead"
    ONCALL_PRIMARY = "oncall-p37-primary"
    ONCALL_BACKUP = "oncall-p37-backup"
    EP_ORDINARY = "+12015550171"
    EP_HIGHNEED = "+12015550172"
    EP_AMBIG = "+12015550175"
    EP_PRIMARY = "+12015550173"
    EP_BACKUP = "+12015550174"

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        _seed_tenant(cls.conn, CHANNEL_DOWN_TENANT, "p37-channel-down-campus",
                     "P3-7 Channel-Down Campus")
        ontology = _seed_graph_release(
            cls.conn, tenant_id=CHANNEL_DOWN_TENANT,
            release_id=cls.GRAPH_RELEASE,
            note="channel-down degraded drill campus graph")
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s, %s, %s, %s, "
                "'space', 'Cedar Hall Lobby', 'asserted_fact', "
                "'{\"source_document\":\"drill.pdf\"}')",
                (CHANNEL_DOWN_TENANT, cls.GRAPH_RELEASE, ontology,
                 cls.SPACE_ID))
            for handle in (cls.OPERATOR, cls.ONCALL_PRIMARY,
                           cls.ONCALL_BACKUP):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s, %s, %s, "
                    "crypt('drill-sandbox', gen_salt('bf')))",
                    (CHANNEL_DOWN_TENANT, handle, f"Seat {handle}"))
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s) ON CONFLICT DO NOTHING",
                (CHANNEL_DOWN_TENANT, cls.ONCALL_PRIMARY))
            cur.execute(
                "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, "
                "seat_ref, endpoint, set_by) VALUES "
                "(%s, 1, 'primary', %s, %s, %s), "
                "(%s, 1, 'backup', %s, %s, %s)",
                (CHANNEL_DOWN_TENANT, cls.ONCALL_PRIMARY, cls.EP_PRIMARY,
                 cls.OPERATOR,
                 CHANNEL_DOWN_TENANT, cls.ONCALL_BACKUP, cls.EP_BACKUP,
                 cls.OPERATOR))
            seed_approver_cur(cur, CHANNEL_DOWN_TENANT, cls.OPERATOR)
        cls.app_conn = _open_app_conn(CHANNEL_DOWN_TENANT)
        cls.addClassCleanup(cls.app_conn.close)

    def test_a_notify_channel_outage_surfaces_restore_reach_and_high_need_page(
            self):
        # Use PostgreSQL's live clock so contact freshness (as_of <= now()) and
        # notice expiry (now + 7d > clock_timestamp()) remain lawful on any date.
        with self.conn.cursor() as cur:
            cur.execute("SELECT now()")
            now = cur.fetchone()[0]

        # 1. Seed three affected residents (ordinary, high-need declared,
        #    and ambiguous-wire resident) with SMS contacts.
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) "
                "VALUES (%s, 'triaged') RETURNING card_id",
                (CHANNEL_DOWN_TENANT,))
            card_id = str(cur.fetchone()[0])
            for ref, ep in (
                ("member-ordinary@example.edu", self.EP_ORDINARY),
                ("member-ambig@example.edu", self.EP_AMBIG),
            ):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s, %s, %s, 'residence', %s, "
                    "'sis.housing', %s, %s)",
                    (CHANNEL_DOWN_TENANT, ref, self.SPACE_ID,
                     now - timedelta(days=30),
                     now - timedelta(hours=1), now))
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s, %s, 'sms', %s, 'sis.contacts', "
                    "%s, %s)",
                    (CHANNEL_DOWN_TENANT, ref, ep,
                     now - timedelta(hours=1), now))
            cur.execute(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s, %s, %s, 'space', 'depends on it', %s)",
                (CHANNEL_DOWN_TENANT, "member-highneed@example.edu",
                 self.SPACE_ID, now - timedelta(days=5)))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                (CHANNEL_DOWN_TENANT, "member-highneed@example.edu",
                 self.EP_HIGHNEED, now - timedelta(hours=1), now))

        drafted = assess_and_draft(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT, card_id=card_id,
            entities=[self.SPACE_ID], owner_ref=self.OPERATOR,
            now=now, urgency="urgent")
        notice_id = drafted["notice_id"]
        record_approval(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT, notice_id=notice_id,
            approver_ref=self.OPERATOR,
            reason="Cedar Hall outage affects three residents")
        with self.app_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s, 'notice.dispatch', %s) "
                "RETURNING outbox_id",
                (CHANNEL_DOWN_TENANT, json.dumps({"notice_id": notice_id})))
            outbox_id = str(cur.fetchone()[0])

        # 2. Drive dispatch through a failing SMS transport seam under spine_app.
        wire = _FailingSmsWire(
            refuse=(self.EP_ORDINARY, self.EP_HIGHNEED),
            ambiguous=(self.EP_AMBIG,))
        send_out = run_send(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT, outbox_id=outbox_id,
            claimant="drill-send-worker", adapter=wire, send_clock=now)
        self.assertEqual(send_out["accepted"], 0, send_out)
        self.assertEqual(send_out["failed"], 2, send_out)
        self.assertEqual(send_out["ambiguous"], 1, send_out)

        # Delivery projections record honest failure / ambiguity — never delivered.
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT recipient_ref, state, attempt_count, accepted_at, "
                "       receipt_ref "
                "FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s "
                "ORDER BY recipient_ref",
                (CHANNEL_DOWN_TENANT, notice_id))
            proj = {r[0]: (r[1], r[2], r[3], r[4]) for r in cur.fetchall()}
        self.assertEqual(proj["member-ordinary@example.edu"],
                         ("failed", 1, None, None))
        self.assertEqual(proj["member-highneed@example.edu"],
                         ("failed", 1, None, None))
        self.assertEqual(proj["member-ambig@example.edu"],
                         ("outcome_ambiguous", 1, None, None))

        # Inside RECONCILIATION_WINDOW the ambiguous send stays waiting (not yet
        # resent and not yet closed into restore_reach).
        within_win = reconcile_ambiguous(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT, adapter=wire,
            now=now + timedelta(minutes=5))
        self.assertEqual(within_win["waiting"], 1, within_win)
        self.assertEqual(within_win["resent"], 0, within_win)
        self.assertEqual(within_win["exhausted"], 0, within_win)

        # 3. Restore-reach opens immediately for both wire-refused people,
        #    surfaces high-need first on the operator escalations read, and
        #    pages on-call even during business hours for the high-need person.
        opened = open_restore_reach_tasks(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT, notice_id=notice_id)
        by_member = {row["member_ref"]: row for row in opened}
        self.assertEqual(set(by_member),
                         {"member-ordinary@example.edu",
                          "member-highneed@example.edu"})
        self.assertTrue(by_member["member-highneed@example.edu"]["opened"])
        self.assertTrue(by_member["member-highneed@example.edu"]["high_need"])
        self.assertEqual(by_member["member-highneed@example.edu"]["reason"],
                         "channel_failed")
        self.assertEqual(by_member["member-ordinary@example.edu"]["reason"],
                         "channel_failed")

        esc = read_escalations(self.app_conn, tenant_id=CHANNEL_DOWN_TENANT)
        self.assertEqual(len(esc.escalations), 2)
        self.assertEqual(esc.escalations[0].member_ref,
                         "member-highneed@example.edu")
        self.assertTrue(esc.escalations[0].high_need)
        self.assertEqual(esc.escalations[0].reason, "channel_failed")
        self.assertEqual(esc.escalations[1].member_ref,
                         "member-ordinary@example.edu")

        paged = sweep_pages(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT,
            window_at=BUSINESS_HOURS, now=now)
        self.assertEqual(paged["high_need_pages"], 1, paged)
        # Migration 0172: the 3-recipient SMS outage (2 failed + 1 ambiguous)
        # also lawfully triggers one harm_risk_notify page.
        self.assertEqual(paged["harm_risk_pages"], 1, paged)

        # 4. A named human resolves the high-need last-inch task and
        #    acknowledges the high-need page; ordinary task remains open.
        hn_task_id = esc.escalations[0].task_id
        closed = resolve_restore_reach_task(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT, task_id=hn_task_id,
            resolver_ref=self.OPERATOR,
            reason="Delivered outage notice in person at Cedar Hall lobby")
        self.assertEqual(closed["resolved_by"], self.OPERATOR)

        remaining = read_escalations(self.app_conn,
                                     tenant_id=CHANNEL_DOWN_TENANT)
        self.assertEqual([e.member_ref for e in remaining.escalations],
                         ["member-ordinary@example.edu"])

        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT page_id::text FROM spine.pages "
                "WHERE tenant_id = %s AND subject_kind = 'restore_reach_high_need' "
                "  AND subject_id = %s",
                (CHANNEL_DOWN_TENANT, hn_task_id))
            hn_page_id = cur.fetchone()[0]
        acknowledge_page(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT, page_id=hn_page_id,
            actor_ref=self.ONCALL_PRIMARY)

        # Acknowledge the lawfully triggered harm_risk_notify page
        # (notify_dead_letter_surge) so test_b only exercises the stale-card page.
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT p.page_id::text, e.signal_kind "
                "FROM spine.pages p "
                "JOIN spine.harm_risk_episodes e "
                "  ON e.tenant_id = p.tenant_id AND e.page_id = p.page_id "
                "WHERE p.tenant_id = %s AND p.subject_kind = 'harm_risk_notify' "
                "  AND p.acked_at IS NULL",
                (CHANNEL_DOWN_TENANT,))
            hr_rows = cur.fetchall()
        self.assertEqual(len(hr_rows), 1, hr_rows)
        hr_page_id, hr_signal_kind = hr_rows[0]
        self.assertEqual(hr_signal_kind, "notify_dead_letter_surge")
        acknowledge_page(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT, page_id=hr_page_id,
            actor_ref=self.ONCALL_PRIMARY)

        # 5. Past RECONCILIATION_WINDOW, reconcile_ambiguous queues the one
        #    lawful resend; release_deferred re-drives the ambiguous wire,
        #    exhausts the resend bound, and open_restore_reach_tasks opens an
        #    outcome_unknown last-inch task visible on read_escalations.
        after_window = now + RECONCILIATION_WINDOW + timedelta(minutes=1)
        resent_pass = reconcile_ambiguous(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT, adapter=wire,
            now=after_window)
        self.assertEqual(resent_pass["resent"], 1, resent_pass)
        self.assertEqual(resent_pass["waiting"], 0, resent_pass)
        self.assertEqual(resent_pass["exhausted"], 0, resent_pass)

        released = release_deferred(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT, adapter=wire,
            send_clock=after_window)
        self.assertEqual(len(released), 1, released)
        self.assertEqual(released[0]["ambiguous"], 1, released[0])
        self.assertEqual(released[0]["accepted"], 0, released[0])

        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT state, attempt_count, accepted_at, receipt_ref "
                "FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s "
                "  AND recipient_ref = %s",
                (CHANNEL_DOWN_TENANT, notice_id, "member-ambig@example.edu"))
            self.assertEqual(cur.fetchone(), ("outcome_ambiguous", 2, None, None))

        exhausted_pass = reconcile_ambiguous(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT, adapter=wire,
            now=after_window + RECONCILIATION_WINDOW + timedelta(minutes=1))
        self.assertEqual(exhausted_pass["exhausted"], 1, exhausted_pass)
        self.assertEqual(exhausted_pass["resent"], 0, exhausted_pass)

        opened_after = open_restore_reach_tasks(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT, notice_id=notice_id)
        by_member_after = {row["member_ref"]: row for row in opened_after}
        self.assertEqual(
            set(by_member_after),
            {"member-ordinary@example.edu", "member-ambig@example.edu"})
        self.assertFalse(
            by_member_after["member-ordinary@example.edu"]["opened"])
        self.assertTrue(
            by_member_after["member-ambig@example.edu"]["opened"])
        self.assertEqual(
            by_member_after["member-ambig@example.edu"]["reason"],
            "outcome_unknown")
        self.assertFalse(
            by_member_after["member-ambig@example.edu"]["high_need"])

        esc_after = read_escalations(self.app_conn,
                                     tenant_id=CHANNEL_DOWN_TENANT)
        self.assertEqual(
            {(e.member_ref, e.reason) for e in esc_after.escalations},
            {("member-ordinary@example.edu", "channel_failed"),
             ("member-ambig@example.edu", "outcome_unknown")})

        folded = fold_staging(self.app_conn, tenant_id=CHANNEL_DOWN_TENANT)
        self.assertEqual(folded["quarantined"], 0, folded)

    def test_b_paging_channel_outage_escalates_to_backup_then_manual_fallback(
            self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT now()")
            now = cur.fetchone()[0]

        # 1. Seed a stale waiting card -> real escalation task -> after-hours page.
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) "
                "VALUES (%s, 'received') RETURNING card_id",
                (CHANNEL_DOWN_TENANT,))
            card_id = str(cur.fetchone()[0])
            cur.execute(
                "UPDATE spine.cards SET created_at = now() - "
                "interval '300 minutes' WHERE tenant_id = %s AND card_id = %s",
                (CHANNEL_DOWN_TENANT, card_id))

        stale_out = sweep_stale(self.app_conn, tenant_id=CHANNEL_DOWN_TENANT)
        self.assertGreaterEqual(stale_out["card_tasks"], 1, stale_out)

        page_out = sweep_pages(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT,
            window_at=AFTER_HOURS, now=now)
        self.assertEqual(page_out["pages_sent"], 1, page_out)
        # Still-open notify_dead_letter_surge episode from test_a deduplicates
        # (and standalone runs have no outage), so zero new harm-risk pages fire.
        self.assertEqual(page_out.get("harm_risk_pages", 0), 0, page_out)

        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT page_id::text FROM spine.pages "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND subject_kind = 'escalation_task'",
                (CHANNEL_DOWN_TENANT, card_id))
            page_id = cur.fetchone()[0]

        # 2. Paging SMS channel is completely down for both primary and backup.
        down_wire = _FailingSmsWire(refuse=(self.EP_PRIMARY, self.EP_BACKUP))

        beat1 = page_delivery.beat(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT, wire=down_wire)
        self.assertEqual(beat1["sent"], 1, beat1)
        self.assertEqual(beat1["refused"], 1, beat1)
        self.assertEqual(beat1["accepted"], 0, beat1)

        # Primary ack clock expires unanswered -> stale seal names backup.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.pages SET ack_deadline = now() - "
                "interval '1 minute' WHERE tenant_id = %s AND page_id = %s",
                (CHANNEL_DOWN_TENANT, page_id))
        stale_page_out = sweep_pages(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT,
            window_at=BUSINESS_HOURS, now=now)
        self.assertEqual(stale_page_out["stale_pages"], 1, stale_page_out)

        # Beat 2 escalates to backup and attempts backup SMS (also refused).
        beat2 = page_delivery.beat(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT, wire=down_wire)
        self.assertEqual(beat2["escalated"], 1, beat2)
        self.assertEqual(beat2["refused"], 1, beat2)
        self.assertEqual(beat2["accepted"], 0, beat2)

        # Backup ack clock expires unanswered (shift both timestamps to keep
        # migration 0136's backup_deadline = escalated_at + ack_minutes CHECK).
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.page_deliveries "
                "SET escalated_at = escalated_at - interval '2 hours', "
                "    backup_deadline = backup_deadline - interval '2 hours' "
                "WHERE tenant_id = %s AND page_id = %s",
                (CHANNEL_DOWN_TENANT, page_id))

        # Beat 3 moves the page into manual_required — never silence.
        beat3 = page_delivery.beat(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT, wire=down_wire)
        self.assertEqual(beat3["manual"], 1, beat3)

        # 3. Dispatcher surface exposes the page, both failed attempts, and
        #    manual_required_at for human takeover.
        dispatch = open_dispatch(self.app_conn, tenant_id=CHANNEL_DOWN_TENANT)
        matching = [p for p in dispatch.pages if p.page_id == page_id]
        self.assertEqual(len(matching), 1)
        dp = matching[0]
        self.assertIsNotNone(dp.stale_sealed_at)
        self.assertIsNotNone(dp.manual_required_at)
        self.assertEqual([(a.slot, a.state) for a in dp.attempts],
                         [("primary", "refused"), ("backup", "refused")])

        # 4. Named human executes campus manual fallback and acknowledges page.
        page_delivery.record_manual_fallback(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT, page_id=page_id,
            actor_ref=self.OPERATOR, outcome="reached",
            reached_ref=self.ONCALL_BACKUP)

        dispatch_after_manual = open_dispatch(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT)
        after_row = [p for p in dispatch_after_manual.pages
                     if p.page_id == page_id][0]
        self.assertIsNone(after_row.manual_required_at,
                          "recorded manual fallback clears manual obligation")

        acknowledge_page(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT, page_id=page_id,
            actor_ref=self.ONCALL_BACKUP)
        dispatch_after_ack = open_dispatch(
            self.app_conn, tenant_id=CHANNEL_DOWN_TENANT)
        self.assertEqual(
            [p for p in dispatch_after_ack.pages if p.page_id == page_id], [])

        folded = fold_staging(self.app_conn, tenant_id=CHANNEL_DOWN_TENANT)
        self.assertEqual(folded["quarantined"], 0, folded)


class CampusSystemDownDegradedDrill(unittest.TestCase):
    """Leg 4: External campus CMMS outage, malformed vendor answer, and foreign
    divergence -> honest `push_failed` / `workorder.conflict_detected`, card
    stays active on operator queue, manual-entry and OwnStore recovery work."""

    GRAPH_RELEASE = "p37-campus-down-graph/v0"
    ASSET_ID = "asset-opener-birch-w"
    SEAT_ID = "seat-doors-p37"
    POLICY_ID = "policy-p37-std"
    CAL_ID = "cal-p37-bh"
    OPERATOR = "ops-p37-lead"

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        _seed_tenant(cls.conn, CAMPUS_DOWN_TENANT, "p37-campus-down-campus",
                     "P3-7 Campus-System-Down Campus")
        ontology = _seed_graph_release(
            cls.conn, tenant_id=CAMPUS_DOWN_TENANT,
            release_id=cls.GRAPH_RELEASE,
            note="campus-system-down degraded drill graph")
        prov = '{"source_document": "drill.pdf"}'
        policy_attrs = json.dumps({
            "ack_minutes": {"urgent": 15, "normal": 120},
            "sla_minutes": {"urgent": 240, "normal": 1440},
        })
        with cls.conn.cursor() as cur:
            for node_id, ntype, label, attrs in (
                (cls.ASSET_ID, "asset", "Birch west door opener", "{}"),
                (cls.SEAT_ID, "duty_seat", "Doors duty desk", "{}"),
                (cls.POLICY_ID, "escalation_policy", "Standard drill policy",
                 policy_attrs),
                (cls.CAL_ID, "calendar_window", "Business hours",
                 '{"window": "business_hours"}'),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s, %s, %s, %s, %s, %s, 'asserted_fact', %s::jsonb, "
                    "%s::jsonb)",
                    (CAMPUS_DOWN_TENANT, cls.GRAPH_RELEASE, ontology,
                     node_id, ntype, label, prov, attrs))
            for etype, src, dst, attrs in (
                ("route_to", cls.ASSET_ID, cls.SEAT_ID,
                 '{"issue_class": "access.entrance"}'),
                ("governed_by", cls.SEAT_ID, cls.POLICY_ID, "{}"),
                ("scheduled_at", cls.SEAT_ID, cls.CAL_ID, "{}"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s, %s, %s, %s, %s, %s, 'asserted_fact', %s::jsonb, "
                    "%s::jsonb)",
                    (CAMPUS_DOWN_TENANT, cls.GRAPH_RELEASE, ontology,
                     etype, src, dst, prov, attrs))
        cls.app_conn = _open_app_conn(CAMPUS_DOWN_TENANT)
        cls.addClassCleanup(cls.app_conn.close)

    def _routed_card(self, reporter: str, content: str) -> str:
        sub = submit_report(
            self.app_conn, tenant_id=CAMPUS_DOWN_TENANT,
            source_channel="member_web", reporter_ref=reporter,
            verification_tier="unverified", content_text=content,
            provenance={"source": "member_web", "chain": "direct"})
        self.assertEqual(sub["disposition"], "admitted")
        card_id = sub["card_id"]
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.cards SET base = 'triaged' "
                "WHERE tenant_id = %s AND card_id = %s",
                (CAMPUS_DOWN_TENANT, card_id))
        route_card(
            self.app_conn, tenant_id=CAMPUS_DOWN_TENANT, card_id=card_id,
            issue_class="access.entrance", entities=[self.ASSET_ID],
            urgency="urgent", calendar_window="business_hours", now=DRILL_NOW)
        return card_id

    def test_vendor_outage_and_divergence_preserve_queue_and_manual_fallback(
            self):
        reporter = "witness-birch@example.edu"
        card_id = self._routed_card(
            reporter=reporter,
            content="Birch west automatic door opener will not open for wheelchair user.")

        # 1. External CMMS wire unavailable -> push_failed + sync_degraded seal.
        vendor = StubbedVendor()
        wo_id, outcome = draft_work_order(
            self.app_conn, tenant_id=CAMPUS_DOWN_TENANT, card_id=card_id,
            port=vendor)
        self.assertIsInstance(outcome, Refused)
        self.assertEqual(outcome.cause, "wire_stubbed")

        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT state, their_ref FROM spine.work_orders "
                "WHERE tenant_id = %s AND wo_id = %s",
                (CAMPUS_DOWN_TENANT, wo_id))
            wo_state, their_ref = cur.fetchone()
            cur.execute(
                "SELECT base, resolve FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (CAMPUS_DOWN_TENANT, card_id))
            base, resolve = cur.fetchone()
        self.assertEqual(wo_state, "push_failed")
        self.assertIsNone(their_ref)
        self.assertEqual((base, resolve), ("active", "owner_assigned"))

        # Card remains visible on the operator queue (never silently dropped).
        queue_ids = {r.card_id for r in read_queue(
            self.conn, tenant_id=CAMPUS_DOWN_TENANT).rows}
        self.assertIn(card_id, queue_ids)

        # Per-card lease refuses duplicate creation while push_failed is open.
        dup = draft_work_order(
            self.app_conn, tenant_id=CAMPUS_DOWN_TENANT, card_id=card_id,
            port=vendor)
        self.assertIsInstance(dup, Refused)
        self.assertEqual(dup.cause, "in_flight")

        # 2. Manual-entry fallback packet is redacted (no reporter identity)
        #    and a named human keys the CMMS reference in manually.
        pkt = manual_entry_packet(
            self.app_conn, tenant_id=CAMPUS_DOWN_TENANT, wo_id=wo_id)
        self.assertEqual(pkt["work_order"], wo_id)
        self.assertEqual(pkt["packet"]["locations"], (self.ASSET_ID,))
        self.assertNotIn(reporter, json.dumps(pkt))

        record_manual_entry(
            self.app_conn, tenant_id=CAMPUS_DOWN_TENANT, wo_id=wo_id,
            their_ref="CMMS-P37-401", actor_ref=self.OPERATOR)
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT state, their_ref, manually_entered, entered_by "
                "FROM spine.work_orders WHERE tenant_id = %s AND wo_id = %s",
                (CAMPUS_DOWN_TENANT, wo_id))
            self.assertEqual(
                cur.fetchone(),
                ("linked", "CMMS-P37-401", True, self.OPERATOR))

        # 3. External CMMS diverges (cancels ticket) -> conflict_detected sealed,
        #    work order stays linked, and card remains active on operator queue.
        poll_outcome = record_poll(
            self.app_conn, tenant_id=CAMPUS_DOWN_TENANT, wo_id=wo_id,
            result=PollResult(their_ref="CMMS-P37-401", status="canceled"))
        self.assertEqual(poll_outcome, "conflict_detected")

        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT state FROM spine.work_orders "
                "WHERE tenant_id = %s AND wo_id = %s",
                (CAMPUS_DOWN_TENANT, wo_id))
            self.assertEqual(cur.fetchone()[0], "linked")
            cur.execute(
                "SELECT base, resolve FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (CAMPUS_DOWN_TENANT, card_id))
            self.assertEqual(cur.fetchone(), ("active", "owner_assigned"))
            cur.execute(
                "SELECT literal FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND literal LIKE 'workorder.%%' "
                "ORDER BY created_at, staging_seq",
                (CAMPUS_DOWN_TENANT, card_id))
            literals = [r[0] for r in cur.fetchall()]
        self.assertEqual(
            literals,
            ["workorder.drafted", "workorder.sync_degraded",
             "workorder.linked", "workorder.conflict_detected"])

        folded = fold_staging(self.app_conn, tenant_id=CAMPUS_DOWN_TENANT)
        self.assertEqual(folded["quarantined"], 0, folded)

    def test_corrupted_vendor_answer_degrades_honestly_and_recovers_via_own_store(
            self):
        card_id = self._routed_card(
            reporter="witness-birch-2@example.edu",
            content="Birch west automatic opener button stuck depressed.")

        # 1. Degraded CMMS returns malformed non-name reference -> push_failed
        #    with their_ref_not_a_name (never crashes, never accepts garbage).
        wo_bad, bad_outcome = draft_work_order(
            self.app_conn, tenant_id=CAMPUS_DOWN_TENANT, card_id=card_id,
            port=_CorruptedCmmsPort())
        self.assertIsInstance(bad_outcome, Refused)
        self.assertEqual(bad_outcome.cause, "their_ref_not_a_name")

        # 2. Operator abandons failed push (releasing lease, keeping card active)
        #    and falls back to the local OwnStore system of record.
        abandon_draft(
            self.app_conn, tenant_id=CAMPUS_DOWN_TENANT, wo_id=wo_bad,
            reason="Campus CMMS returning 502; falling back to local store")
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT state, abandoned FROM spine.work_orders "
                "WHERE tenant_id = %s AND wo_id = %s",
                (CAMPUS_DOWN_TENANT, wo_bad))
            self.assertEqual(cur.fetchone(), ("closed", True))
            cur.execute(
                "SELECT base, resolve FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (CAMPUS_DOWN_TENANT, card_id))
            self.assertEqual(cur.fetchone(), ("active", "owner_assigned"))

        wo_local, local_outcome = draft_work_order(
            self.app_conn, tenant_id=CAMPUS_DOWN_TENANT, card_id=card_id,
            port=OwnStore(self.app_conn, CAMPUS_DOWN_TENANT))
        self.assertIsInstance(local_outcome, Created)
        self.assertEqual(local_outcome.their_ref, wo_local)

        queue_ids = {r.card_id for r in read_queue(
            self.conn, tenant_id=CAMPUS_DOWN_TENANT).rows}
        self.assertIn(card_id, queue_ids)

        folded = fold_staging(self.app_conn, tenant_id=CAMPUS_DOWN_TENANT)
        self.assertEqual(folded["quarantined"], 0, folded)


if __name__ == "__main__":
    unittest.main()
