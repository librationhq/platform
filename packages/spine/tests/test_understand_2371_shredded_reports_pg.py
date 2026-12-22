"""Issue #2371 live PostgreSQL 18 witness under spine_app + FORCE RLS.

Drives real `store/envelope.py::shred_envelope` on `data_class='report_content'`
BEFORE Organ 1 (Understanding) runs, then exercises:
  1. `worker._pending_cards`
  2. `understand/prompts._reports` & `understand/prompts.prompts_for`
  3. `understand/runs._slice_already_shredded` & `understand/runs.record_step`
  4. `worker._understand` with a tripwire provider call (0 metered LLM calls)

Every runtime assertion runs as `spine_app` (non-superuser, `rolbypassrls=false`,
subject to `FORCE ROW LEVEL SECURITY`) with explicit fixed clocks and fictional
data only (`@example.edu`).
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import pathlib
import sys
import threading
import time
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import escalation  # noqa: E402
from packages.spine import worker  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.store.envelope import (  # noqa: E402
    content_commitment,
    ensure_envelope,
    shred_envelope,
)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand import prompts as P  # noqa: E402
from packages.spine.understand.pipeline import ProviderHealth  # noqa: E402
from packages.spine.understand.runs import (  # noqa: E402
    _slice_already_shredded,
    prompt_hash,
    record_step,
    report_ref,
)

T1 = db_util.TENANT
FIXED_NOW = datetime(2026, 9, 15, 15, 0, tzinfo=timezone.utc)
PERSON_A = "member-2371-pg-a@example.edu"
PERSON_B = "member-2371-pg-b@example.edu"


class ShreddedReportsUnderstandLivePg(unittest.TestCase):
    """Live PG18 + spine_app + FORCE RLS witness for issue #2371."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_app"),
            autocommit=True,
        )
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            )
            who = cur.fetchone()
            assert who == ("spine_app", False, False), f"expected spine_app, got {who}"
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def setUp(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def _q(self, sql: str, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _intake_and_dek(
        self, *, reporter_ref: str | None, content_text: str
    ) -> tuple[str, str, str]:
        out = intake_report(
            self.conn,
            tenant_id=T1,
            source_channel="member_web",
            verification_tier="authenticated_member" if reporter_ref else "unverified",
            content_text=content_text,
            reporter_ref=reporter_ref,
            provenance={
                "source": "member_web",
                "chain": "direct",
                "time": FIXED_NOW.isoformat(),
            },
            intake_priority="normal",
            arrived_at=FIXED_NOW,
        )
        card_id = str(out["card_id"])
        rep_id = str(out["report_id"])
        dek_id = str(
            self._q(
                "SELECT dek_id FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid "
                "AND person_ref = %s AND data_class = 'report_content'",
                T1,
                card_id,
                reporter_ref or "anonymous",
            )[0][0]
        )
        return card_id, rep_id, dek_id

    def _attach_report(
        self, *, card_id: str, reporter_ref: str | None, content_text: str
    ) -> tuple[str, str]:
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, reporter_ref, verification_tier, "
                    "content_text, provenance, intake_priority) VALUES "
                    "(%s, %s::uuid, 'member_web', %s, %s, %s, %s, 'normal') "
                    "RETURNING report_id",
                    (
                        T1,
                        card_id,
                        reporter_ref,
                        "authenticated_member" if reporter_ref else "unverified",
                        content_text,
                        json.dumps(
                            {
                                "source": "member_web",
                                "chain": "direct",
                                "time": FIXED_NOW.isoformat(),
                            }
                        ),
                    ),
                )
                rep_id = str(cur.fetchone()[0])
            dek_id, _salt = ensure_envelope(
                self.conn,
                tenant_id=T1,
                person_ref=reporter_ref or "anonymous",
                data_class="report_content",
                card_id=card_id,
            )
        return rep_id, dek_id

    def test_pre_understand_shred_blocks_pending_prompts_llm_and_ai_prose_dek(self):
        # 1. Named reporter submits report, then exercises erasure BEFORE Organ 1.
        named_card, named_rep, named_dek = self._intake_and_dek(
            reporter_ref=PERSON_A,
            content_text="Broken latch on the south entrance door.",
        )
        # 2. Anonymous (NULL reporter_ref) submits report, then exercises erasure.
        anon_card, anon_rep, anon_dek = self._intake_and_dek(
            reporter_ref=None,
            content_text="Water pooling near the north stairwell.",
        )
        # 3. Unshredded control card must stay selectable and understandable.
        live_card, live_rep, _live_dek = self._intake_and_dek(
            reporter_ref=PERSON_B,
            content_text="West hallway overhead light is out.",
        )

        shred_envelope(self.conn, tenant_id=T1, dek_id=named_dek)
        shred_envelope(self.conn, tenant_id=T1, dek_id=anon_dek)

        # Precondition: both reports were blanked and report_content DEKs stamped.
        for erased_card in (named_card, anon_card):
            self.assertEqual(
                self._q(
                    "SELECT content_text FROM spine.reports "
                    "WHERE tenant_id = %s AND card_id = %s::uuid",
                    T1,
                    erased_card,
                ),
                [("",)],
            )
            self.assertIsNotNone(
                self._q(
                    "SELECT shredded_at FROM spine.dek_registry "
                    "WHERE tenant_id = %s AND card_id = %s::uuid "
                    "AND data_class = 'report_content'",
                    T1,
                    erased_card,
                )[0][0]
            )

        # Seam 1: worker._pending_cards excludes both erased cards, keeps live card.
        pending = dict(worker._pending_cards(self.conn, tenant_id=T1, limit=1000))
        self.assertNotIn(named_card, pending, "shredded named card still selected")
        self.assertNotIn(anon_card, pending, "shredded anonymous card still selected")
        self.assertEqual(pending.get(live_card), [report_ref(live_rep)])

        # Seam 2: prompts._reports returns [] and prompts_for refuses to build.
        for erased_card in (named_card, anon_card):
            self.assertEqual(P._reports(self.conn, erased_card), [])
            with self.assertRaises(ValueError):
                P.prompts_for(
                    self.conn,
                    erased_card,
                    "u1",
                    {},
                    taxonomy_release="issue-taxonomy/v0",
                    graph_release=None,
                )

        # Seam 3: _slice_already_shredded is True for both named & anonymous,
        # and record_step mints ZERO new ai_prose DEKs or spine.ai_prose rows.
        self.assertTrue(_slice_already_shredded(self.conn, T1, PERSON_A, named_card))
        self.assertTrue(_slice_already_shredded(self.conn, T1, "anonymous", anon_card))
        self.assertTrue(_slice_already_shredded(self.conn, T1, None, anon_card))
        self.assertFalse(_slice_already_shredded(self.conn, T1, PERSON_B, live_card))

        claim = C.U1Relevance(
            rationale="model paraphrase that must be withheld after erasure",
            confidence=0.88,
            campus_relevant=True,
            emergency_like=False,
            person_implicating=False,
        )
        for cid, rid in ((named_card, named_rep), (anon_card, anon_rep)):
            run_id, _ = record_step(
                self.conn,
                tenant_id=T1,
                card_id=cid,
                step="u1",
                model_id="m-fictional",
                model_version="v1",
                prompt="prompt-shredded",
                input_refs=[report_ref(rid)],
                source_refs=[report_ref(rid)],
                response=claim,
            )
            ai_prose_deks = self._q(
                "SELECT count(*) FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid "
                "AND data_class = 'ai_prose'",
                T1,
                cid,
            )[0][0]
            self.assertEqual(
                ai_prose_deks,
                0,
                "record_step minted a fresh unshredded ai_prose DEK after "
                "report_content erasure",
            )
            prose_rows = self._q(
                "SELECT count(*) FROM spine.ai_prose "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                T1,
                run_id,
            )[0][0]
            self.assertEqual(prose_rows, 0)
            out = self._q(
                "SELECT output FROM spine.ai_runs "
                "WHERE tenant_id = %s AND run_id = %s::uuid",
                T1,
                run_id,
            )[0][0]
            self.assertNotIn("_prose_commitment", out)
            self.assertIn("rationale", out.get("_prose_withheld", []))

    def test_mixed_card_one_shredded_one_live_and_zero_llm_calls_on_erased_only(self):
        # Mixed card: PERSON_A shredded, PERSON_B still live.
        mixed_card, rep_a, dek_a = self._intake_and_dek(
            reporter_ref=PERSON_A,
            content_text="Member A private report words.",
        )
        rep_b, _dek_b = self._attach_report(
            card_id=mixed_card,
            reporter_ref=PERSON_B,
            content_text="Member B report: Aspen elevator 3 stopped.",
        )
        shred_envelope(self.conn, tenant_id=T1, dek_id=dek_a)

        pending = dict(worker._pending_cards(self.conn, tenant_id=T1, limit=1000))
        self.assertEqual(
            pending.get(mixed_card),
            [report_ref(rep_b)],
            "mixed card must only carry unshredded report_b in input_refs",
        )

        blocks = P._reports(self.conn, mixed_card)
        self.assertEqual(len(blocks), 1)
        self.assertIn("Aspen elevator 3 stopped.", blocks[0])
        self.assertNotIn("Member A private report words.", blocks[0])
        self.assertNotIn('"""\n  \n  """', blocks[0])

        built = P.prompts_for(
            self.conn,
            mixed_card,
            "u1",
            {},
            taxonomy_release="issue-taxonomy/v0",
            graph_release=None,
        )
        self.assertIn("Aspen elevator 3 stopped.", built.user)
        self.assertNotIn('"""\n  \n  """', built.user)

        # Erased-only card: running worker._understand dispatches ZERO LLM calls
        # for the erased card (isolate by closing all other received cards first).
        erased_only_card, _er_rep, er_dek = self._intake_and_dek(
            reporter_ref=PERSON_A,
            content_text="Will be erased before worker beat.",
        )
        shred_envelope(self.conn, tenant_id=T1, dek_id=er_dek)
        # Fixture isolation only: 0160 forbids non-superuser received -> triaged shortcut jumps.
        with psycopg.connect(db_util.DSN, autocommit=True) as admin:
            with admin.transaction():
                with admin.cursor() as acur:
                    acur.execute("SELECT set_config('app.tenant_id', %s, true)", (T1,))
                    acur.execute(
                        "UPDATE spine.cards SET base = 'triaged' "
                        "WHERE tenant_id = %s AND card_id <> %s::uuid "
                        "AND base IN ('received', 'understanding')",
                        (T1, erased_only_card),
                    )

        calls = []

        def tripwire_call(step, prompt, on_progress):
            calls.append((step, prompt))
            raise AssertionError("metered LLM call dispatched for erased card")

        mind = worker.Understanding(
            call=tripwire_call,
            prompts_for=P.prompts_for,
            model_for=lambda step: ("m-fictional", "v1"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=lambda dt: "business_hours",
            health=ProviderHealth(),
            provider=None,
        )
        summary = worker._understand(
            self.conn, tenant_id=T1, understanding=mind, now=FIXED_NOW
        )
        self.assertEqual(calls, [], "erased card triggered a metered LLM call")
        self.assertEqual(summary["understood"], 0)
        self.assertEqual(summary["failures"], [])

    def test_whitespace_only_newlines_and_tabs_excluded_standalone_and_mixed(self):
        """PG 1-arg btrim() trims only ASCII space 0x20 and leaves \\n/\\t
        untouched. Using `r.content_text ~ '\\S'` excludes newline/tab-only
        reports identically across worker._pending_cards and prompts._reports."""
        nl_card, _nl_rep, _nl_dek = self._intake_and_dek(
            reporter_ref=PERSON_A,
            content_text="   \n  ",
        )
        tab_card, _tab_rep, _tab_dek = self._intake_and_dek(
            reporter_ref=PERSON_B,
            content_text="\t\r\n",
        )
        mixed_card, _ws_rep, _ws_dek = self._intake_and_dek(
            reporter_ref=PERSON_A,
            content_text="\t\n",
        )
        live_rep, _live_dek = self._attach_report(
            card_id=mixed_card,
            reporter_ref=PERSON_B,
            content_text="North corridor exit sign is dark.",
        )

        pending = dict(worker._pending_cards(self.conn, tenant_id=T1, limit=1000))
        self.assertNotIn(nl_card, pending, "newline-only card selected by _pending_cards")
        self.assertNotIn(tab_card, pending, "tab-only card selected by _pending_cards")
        self.assertEqual(
            pending.get(mixed_card),
            [report_ref(live_rep)],
            "mixed card must exclude tab/newline-only report from input_refs",
        )

        for blank_card in (nl_card, tab_card):
            self.assertEqual(P._reports(self.conn, blank_card), [])
            with self.assertRaises(ValueError):
                P.prompts_for(
                    self.conn,
                    blank_card,
                    "u1",
                    {},
                    taxonomy_release="issue-taxonomy/v0",
                    graph_release=None,
                )

        blocks = P._reports(self.conn, mixed_card)
        self.assertEqual(len(blocks), 1)
        self.assertIn("North corridor exit sign is dark.", blocks[0])
        self.assertNotIn('"""\n  \n  """', blocks[0])

    def test_concurrent_shred_envelope_and_record_step_serialized_by_for_share(self):
        """P0 MVCC race witness under spine_app + FORCE RLS:
        Conn A locks the report_content DEK row FOR UPDATE and marks it shredded
        (uncommitted); Thread B runs record_step() -> blocks on FOR SHARE ->
        Conn A commits -> Thread B unblocks, observes shredded_at IS NOT NULL,
        withholds prose, and mints 0 ai_prose DEKs / 0 spine.ai_prose rows."""
        race_card, race_rep, race_dek = self._intake_and_dek(
            reporter_ref=PERSON_A,
            content_text="East wing stair rail is loose.",
        )

        conn_shred = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_app"),
            autocommit=True,
        )
        self.addCleanup(conn_shred.close)
        conn_step = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_app"),
            autocommit=True,
        )
        self.addCleanup(conn_step.close)
        conn_obs = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_app"),
            autocommit=True,
        )
        self.addCleanup(conn_obs.close)

        for c in (conn_shred, conn_step, conn_obs):
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        step_pid = conn_step.info.backend_pid
        claim = C.U1Relevance(
            rationale="paraphrase racing concurrent shred_envelope commit",
            confidence=0.90,
            campus_relevant=True,
            emergency_like=False,
            person_implicating=False,
        )

        done_evt = threading.Event()
        result: dict[str, object] = {}

        def run_record_step():
            try:
                run_id, _out = record_step(
                    conn_step,
                    tenant_id=T1,
                    card_id=race_card,
                    step="u1",
                    model_id="m-fictional",
                    model_version="v1",
                    prompt="prompt-concurrent-race",
                    input_refs=[report_ref(race_rep)],
                    source_refs=[report_ref(race_rep)],
                    response=claim,
                )
                result["run_id"] = run_id
            except BaseException as exc:  # noqa: BLE001
                result["exc"] = exc
            finally:
                done_evt.set()

        thread_b = threading.Thread(target=run_record_step, daemon=True)
        blocked_on_lock = False
        finished_while_held = False

        try:
            with conn_shred.transaction():
                with conn_shred.cursor() as cur:
                    # Exact lock + scrub + shred sequence of shred_envelope.
                    cur.execute(
                        "SELECT person_ref, card_id FROM spine.dek_registry "
                        "WHERE tenant_id = %s AND dek_id = %s::uuid FOR UPDATE",
                        (T1, race_dek),
                    )
                    cur.execute(
                        "UPDATE spine.reports SET content_text = '' "
                        "WHERE tenant_id = %s AND card_id = %s::uuid "
                        "AND reporter_ref = %s",
                        (T1, race_card, PERSON_A),
                    )
                    cur.execute(
                        "UPDATE spine.dek_registry SET wrapped_dek = %s, "
                        "shredded_at = now() "
                        "WHERE tenant_id = %s AND dek_id = %s::uuid",
                        (b"", T1, race_dek),
                    )

                thread_b.start()

                deadline = time.monotonic() + 5.0
                while time.monotonic() < deadline:
                    if done_evt.is_set():
                        finished_while_held = True
                        break
                    with conn_obs.cursor() as cur:
                        cur.execute(
                            "SELECT EXISTS ("
                            "  SELECT 1 FROM pg_locks "
                            "  WHERE pid = %s AND NOT granted"
                            ")",
                            (step_pid,),
                        )
                        if cur.fetchone()[0]:
                            blocked_on_lock = True
                            break
                    done_evt.wait(0.02)
                # Exiting this block commits conn_shred, releasing FOR UPDATE.
        finally:
            if thread_b.is_alive():
                thread_b.join(timeout=10.0)

        self.assertFalse(
            thread_b.is_alive(),
            "record_step thread did not finish after shred_envelope committed",
        )
        self.assertNotIn(
            "exc",
            result,
            f"record_step raised unexpectedly: {result.get('exc')!r}",
        )
        self.assertFalse(
            finished_while_held,
            "record_step finished BEFORE concurrent shred_envelope committed "
            "(MVCC race: unlocked SELECT bypassed FOR UPDATE)",
        )
        self.assertTrue(
            blocked_on_lock,
            "record_step did not block on FOR SHARE of spine.dek_registry "
            "while shred_envelope held FOR UPDATE",
        )

        ai_prose_deks = self._q(
            "SELECT count(*) FROM spine.dek_registry "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND data_class = 'ai_prose'",
            T1,
            race_card,
        )[0][0]
        self.assertEqual(
            ai_prose_deks,
            0,
            "concurrent record_step minted an unshredded ai_prose DEK that "
            "survived shred_envelope commit",
        )
        prose_rows = self._q(
            "SELECT count(*) FROM spine.ai_prose "
            "WHERE tenant_id = %s AND card_id = %s::uuid",
            T1,
            race_card,
        )[0][0]
        self.assertEqual(
            prose_rows,
            0,
            "concurrent record_step stored plaintext spine.ai_prose after "
            "shred_envelope committed",
        )
        out = self._q(
            "SELECT output FROM spine.ai_runs "
            "WHERE tenant_id = %s AND run_id = %s::uuid",
            T1,
            result["run_id"],
        )[0][0]
        self.assertNotIn("_prose_commitment", out)
        self.assertIn("rationale", out.get("_prose_withheld", []))

    def test_concurrent_shred_envelope_and_record_step_two_row_u2_no_deadlock(self):
        """P1 AB-BA deadlock witness under spine_app + FORCE RLS:
        After U1 has already created an ai_prose DEK alongside report_content,
        running real shred_envelope(dek_id=report_content_dek) concurrently with
        U2 record_step() must never deadlock (40P01) and must leave zero
        surviving plaintext spine.ai_prose or unshredded DEKs."""
        conn_shred = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_app"),
            autocommit=True,
        )
        self.addCleanup(conn_shred.close)
        conn_step = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_app"),
            autocommit=True,
        )
        self.addCleanup(conn_step.close)
        for c in (conn_shred, conn_step):
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        u1_claim = C.U1Relevance(
            rationale="U1 paraphrase naming an east stairwell hazard",
            confidence=0.92,
            campus_relevant=True,
            emergency_like=False,
            person_implicating=False,
        )
        u4_claim = C.U4Urgency(
            rationale="U4 paraphrase racing shred_envelope on two-row slice",
            confidence=0.87,
            urgency="elevated",
            safety_adjacent=True,
            person_implicating=False,
        )

        for idx in range(5):
            card_id, rep_id, report_dek = self._intake_and_dek(
                reporter_ref=PERSON_A,
                content_text=f"East stairwell handrail wobble case {idx}.",
            )
            # U1 creates the ai_prose DEK + spine.ai_prose row so BOTH rows
            # ('ai_prose' and 'report_content') exist in spine.dek_registry.
            record_step(
                self.conn,
                tenant_id=T1,
                card_id=card_id,
                step="u1",
                model_id="m-fictional",
                model_version="v1",
                prompt=f"prompt-u1-{idx}",
                input_refs=[report_ref(rep_id)],
                source_refs=[report_ref(rep_id)],
                response=u1_claim,
            )

            barrier = threading.Barrier(2)
            errors: list[BaseException] = []

            def do_shred():
                try:
                    barrier.wait(timeout=5.0)
                    shred_envelope(conn_shred, tenant_id=T1, dek_id=report_dek)
                except BaseException as exc:  # noqa: BLE001
                    errors.append(exc)

            def do_u4_step():
                try:
                    barrier.wait(timeout=5.0)
                    record_step(
                        conn_step,
                        tenant_id=T1,
                        card_id=card_id,
                        step="u4",
                        model_id="m-fictional",
                        model_version="v1",
                        prompt=f"prompt-u4-{idx}",
                        input_refs=[report_ref(rep_id)],
                        source_refs=[report_ref(rep_id)],
                        response=u4_claim,
                    )
                except BaseException as exc:  # noqa: BLE001
                    errors.append(exc)

            t_shred = threading.Thread(target=do_shred, daemon=True)
            t_step = threading.Thread(target=do_u4_step, daemon=True)
            t_shred.start()
            t_step.start()
            t_shred.join(timeout=10.0)
            t_step.join(timeout=10.0)

            self.assertFalse(t_shred.is_alive(), "shred_envelope thread hung")
            self.assertFalse(t_step.is_alive(), "record_step thread hung")
            self.assertEqual(
                errors,
                [],
                f"concurrent shred_envelope + U4 record_step raised on iter {idx}: {errors!r}",
            )

            # Every DEK in the slice must be shredded; zero plaintext may survive.
            unshredded_deks = self._q(
                "SELECT count(*) FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s::uuid "
                "AND shredded_at IS NULL",
                T1,
                card_id,
            )[0][0]
            self.assertEqual(unshredded_deks, 0)

            surviving_prose = self._q(
                "SELECT count(*) FROM spine.ai_prose "
                "WHERE tenant_id = %s AND card_id = %s::uuid "
                "AND prose <> '{}'::jsonb",
                T1,
                card_id,
            )[0][0]
            self.assertEqual(
                surviving_prose,
                0,
                "plaintext spine.ai_prose survived concurrent shred_envelope",
            )
            self.assertEqual(
                self._q(
                    "SELECT content_text FROM spine.reports "
                    "WHERE tenant_id = %s AND card_id = %s::uuid",
                    T1,
                    card_id,
                ),
                [("",)],
            )

    def test_concurrent_record_step_inflight_ai_prose_not_missed_by_shred_envelope_mvcc(
        self,
    ):
        """P0 MVCC LockRows shred-bypass witness under PG18 READ COMMITTED +
        spine_app + FORCE RLS:
        When record_step holds the slice lock and inserts a brand-new ai_prose
        DEK + plaintext spine.ai_prose (uncommitted), a concurrent real
        shred_envelope(dek_id=report_content_dek) MUST block on the slice
        advisory lock BEFORE taking its spine.dek_registry snapshot, wake after
        record_step commits, observe the newly committed ai_prose row, and shred
        BOTH DEKs + scrub plaintext spine.ai_prose (never returning success with
        a surviving ai_prose DEK or plaintext paraphrase)."""
        card_id, rep_id, report_dek = self._intake_and_dek(
            reporter_ref=PERSON_A,
            content_text="North elevator doors sticking between floors.",
        )

        conn_step = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_app"),
            autocommit=True,
        )
        self.addCleanup(conn_step.close)
        conn_shred = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_app"),
            autocommit=True,
        )
        self.addCleanup(conn_shred.close)
        for c in (conn_step, conn_shred):
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        with conn_shred.cursor() as cur:
            cur.execute("SELECT pg_backend_pid()")
            shred_pid = cur.fetchone()[0]

        shred_err: list[BaseException] = []
        shred_done = threading.Event()

        def run_shred():
            try:
                shred_envelope(conn_shred, tenant_id=T1, dek_id=report_dek)
            except BaseException as exc:  # noqa: BLE001
                shred_err.append(exc)
            finally:
                shred_done.set()

        thread_shred = threading.Thread(target=run_shred, daemon=True)
        blocked_on_advisory = False
        finished_while_held = False

        try:
            with conn_step.transaction():
                # Exact write sequence of runs.record_step before COMMIT:
                # 1. Acquire slice lock + FOR SHARE via _slice_already_shredded
                self.assertFalse(
                    _slice_already_shredded(conn_step, T1, PERSON_A, card_id)
                )
                # 2. Mint brand-new uncommitted ai_prose DEK
                ai_dek, ai_salt = ensure_envelope(
                    conn_step,
                    tenant_id=T1,
                    person_ref=PERSON_A,
                    data_class="ai_prose",
                    card_id=card_id,
                )
                # 3. Insert uncommitted ai_runs + plaintext spine.ai_prose
                prose_body = {
                    "rationale": "paraphrase that shred_envelope MUST not miss under MVCC"
                }
                body = {
                    "campus_relevant": True,
                    "emergency_like": False,
                    "person_implicating": False,
                    "confidence": 0.9,
                    "_prose_withheld": ["rationale"],
                    "_prose_commitment": {
                        **content_commitment(
                            ai_salt, json.dumps(prose_body, sort_keys=True)
                        ),
                        "dek_ref": ai_dek,
                    },
                }
                ref_list = [report_ref(rep_id)]
                with conn_step.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.ai_runs (tenant_id, card_id, step, "
                        "model_id, model_version, prompt_hash, input_refs, output, "
                        "confidence, source_refs) "
                        "VALUES (%s, %s::uuid, 'u1', 'm-fictional', 'v1', %s, %s, "
                        "%s, 0.9, %s) RETURNING run_id",
                        (
                            T1,
                            card_id,
                            prompt_hash("prompt-mvcc-bypass"),
                            json.dumps(ref_list),
                            json.dumps(body),
                            json.dumps(ref_list),
                        ),
                    )
                    run_id = cur.fetchone()[0]
                    cur.execute(
                        "INSERT INTO spine.ai_prose (run_id, tenant_id, card_id, "
                        "person_ref, prose) VALUES (%s, %s, %s::uuid, %s, %s)",
                        (run_id, T1, card_id, PERSON_A, json.dumps(prose_body)),
                    )

                # Launch concurrent real shred_envelope while conn_step is still uncommitted!
                thread_shred.start()

                deadline = time.monotonic() + 5.0
                while time.monotonic() < deadline:
                    if shred_done.is_set():
                        finished_while_held = True
                        break
                    row = self._q(
                        "SELECT EXISTS ("
                        "  SELECT 1 FROM pg_locks "
                        "  WHERE pid = %s AND locktype = 'advisory' AND NOT granted"
                        ")",
                        shred_pid,
                    )[0][0]
                    if row:
                        blocked_on_advisory = True
                        break
                    shred_done.wait(0.02)
                # Exiting this block commits conn_step (publishing ai_prose DEK +
                # plaintext spine.ai_prose and releasing the slice advisory lock).
        finally:
            if thread_shred.is_alive():
                thread_shred.join(timeout=10.0)

        self.assertFalse(thread_shred.is_alive(), "shred_envelope thread hung")
        self.assertEqual(shred_err, [], f"shred_envelope raised: {shred_err!r}")
        self.assertFalse(
            finished_while_held,
            "shred_envelope finished BEFORE concurrent record_step committed",
        )
        self.assertTrue(
            blocked_on_advisory,
            "shred_envelope did not block on slice pg_advisory_xact_lock BEFORE "
            "taking its spine.dek_registry snapshot",
        )

        # BOTH report_content and newly committed ai_prose DEKs must exist and be shredded!
        dek_rows = self._q(
            "SELECT data_class, shredded_at IS NOT NULL, wrapped_dek "
            "FROM spine.dek_registry "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "ORDER BY data_class",
            T1,
            card_id,
        )
        self.assertEqual(
            [(cls, is_shred, bytes(w)) for cls, is_shred, w in dek_rows],
            [("ai_prose", True, b""), ("report_content", True, b"")],
            "MVCC LockRows shred bypass: concurrent ai_prose DEK survived shred_envelope!",
        )
        surviving_prose = self._q(
            "SELECT count(*) FROM spine.ai_prose "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND prose <> '{}'::jsonb",
            T1,
            card_id,
        )[0][0]
        self.assertEqual(
            surviving_prose,
            0,
            "MVCC LockRows shred bypass: plaintext spine.ai_prose survived shred_envelope!",
        )
        self.assertEqual(
            self._q(
                "SELECT content_text FROM spine.reports "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                T1,
                card_id,
            ),
            [("",)],
        )

    def test_invisible_unicode_zwsp_and_rlo_reports_excluded_and_multiline_kept(self):
        """P1 visibility alignment witness under PG18 + spine_app + FORCE RLS:
        Reports containing only invisible Unicode characters (U+200B ZWSP,
        U+202E RLO, BOM/ZWJ/whitespace mix) must be excluded identically by
        worker._pending_cards and prompts._reports (no Python vs SQL split),
        while lawful multi-line reports (containing \\n) and visible+invisible
        reports remain admitted."""
        card_zwsp, _rep_zwsp, _ = self._intake_and_dek(
            reporter_ref=PERSON_A,
            content_text="\u200b",
        )
        card_rlo, _rep_rlo, _ = self._intake_and_dek(
            reporter_ref=PERSON_A,
            content_text="\u202e",
        )
        card_mix_inv, _rep_mix_inv, _ = self._intake_and_dek(
            reporter_ref=None,
            content_text="\u200b\u202e\ufeff\u200d\t\n ",
        )
        card_multiline, rep_multiline, _ = self._intake_and_dek(
            reporter_ref=PERSON_B,
            content_text="North corridor smoke\nSecond floor stairwell",
        )
        card_vis_zwsp, rep_vis_zwsp, _ = self._intake_and_dek(
            reporter_ref=PERSON_B,
            content_text="South latch broken\u200b",
        )
        # Mixed card: invisible sibling reports alongside one visible report.
        card_mixed, _rep_m_zwsp, _ = self._intake_and_dek(
            reporter_ref=PERSON_A,
            content_text="\u200b",
        )
        self._attach_report(
            card_id=card_mixed,
            reporter_ref=None,
            content_text="\u202e",
        )
        rep_m_live, _ = self._attach_report(
            card_id=card_mixed,
            reporter_ref=PERSON_B,
            content_text="Boiler room pipe dripping.",
        )

        pending = dict(worker._pending_cards(self.conn, tenant_id=T1, limit=1000))
        for invisible_card in (card_zwsp, card_rlo, card_mix_inv):
            self.assertNotIn(
                invisible_card,
                pending,
                "worker._pending_cards admitted an invisible-only report",
            )
            self.assertEqual(P._reports(self.conn, invisible_card), [])
            with self.assertRaises(ValueError):
                P.prompts_for(
                    self.conn,
                    invisible_card,
                    "u1",
                    {},
                    taxonomy_release="issue-taxonomy/v0",
                    graph_release=None,
                )

        self.assertEqual(pending.get(card_multiline), [report_ref(rep_multiline)])
        self.assertEqual(pending.get(card_vis_zwsp), [report_ref(rep_vis_zwsp)])
        self.assertEqual(pending.get(card_mixed), [report_ref(rep_m_live)])

        multiline_blocks = P._reports(self.conn, card_multiline)
        self.assertEqual(len(multiline_blocks), 1)
        self.assertIn("North corridor smoke", multiline_blocks[0])

        vis_zwsp_blocks = P._reports(self.conn, card_vis_zwsp)
        self.assertEqual(len(vis_zwsp_blocks), 1)
        self.assertIn("South latch broken", vis_zwsp_blocks[0])

        mixed_blocks = P._reports(self.conn, card_mixed)
        self.assertEqual(len(mixed_blocks), 1)
        self.assertIn("Boiler room pipe dripping.", mixed_blocks[0])

    def test_all_shredded_received_card_past_240m_does_not_open_stale_task_or_page(
        self,
    ):
        """P1 stale-clock loop regression witness under PG18 + spine_app + FORCE RLS:
        An all-shredded received (overlay='none') card older than 240 minutes
        must NOT open card_waiting_received, flip stale_pending, seal
        report.stale_escalated, or surface in read_stale_tasks; meanwhile, a
        non-shredded received card, a mixed (partially shredded) card, a bare
        received card, and an all-shredded card with an active overlay STILL
        escalate."""
        shred_named_card, _, shred_named_dek = self._intake_and_dek(
            reporter_ref=PERSON_A,
            content_text="Named report erased before understanding.",
        )
        shred_anon_card, _, shred_anon_dek = self._intake_and_dek(
            reporter_ref=None,
            content_text="Anonymous report erased before understanding.",
        )
        live_card, _, _ = self._intake_and_dek(
            reporter_ref=PERSON_B,
            content_text="Live unshredded report waiting past 240m.",
        )
        mixed_card, _, mixed_shred_dek = self._intake_and_dek(
            reporter_ref=PERSON_A,
            content_text="First report erased on mixed card.",
        )
        self._attach_report(
            card_id=mixed_card,
            reporter_ref=PERSON_B,
            content_text="Second report still live on mixed card.",
        )
        engaged_shred_card, _, engaged_shred_dek = self._intake_and_dek(
            reporter_ref=PERSON_A,
            content_text="Erased report on card with active overlay.",
        )
        bare_card = str(
            self._q(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'received') "
                "RETURNING card_id",
                T1,
            )[0][0]
        )

        shred_envelope(self.conn, tenant_id=T1, dek_id=shred_named_dek)
        shred_envelope(self.conn, tenant_id=T1, dek_id=shred_anon_dek)
        shred_envelope(self.conn, tenant_id=T1, dek_id=mixed_shred_dek)
        shred_envelope(self.conn, tenant_id=T1, dek_id=engaged_shred_dek)

        self._q(
            "UPDATE spine.cards SET overlay = 'engaged' "
            "WHERE tenant_id = %s AND card_id = %s::uuid",
            T1,
            engaged_shred_card,
        )

        all_cards = (
            shred_named_card,
            shred_anon_card,
            live_card,
            mixed_card,
            engaged_shred_card,
            bare_card,
        )
        # Fixture clock backdate only: 0160 forbids non-superuser created_at mutation.
        with psycopg.connect(db_util.DSN, autocommit=True) as admin:
            with admin.transaction():
                with admin.cursor() as acur:
                    acur.execute("SELECT set_config('app.tenant_id', %s, true)", (T1,))
                    for cid in all_cards:
                        acur.execute(
                            "UPDATE spine.cards SET created_at = now() - interval '300 minutes' "
                            "WHERE tenant_id = %s AND card_id = %s::uuid",
                            (T1, cid),
                        )

        escalation.sweep_stale(self.conn, tenant_id=T1, now=FIXED_NOW)
        open_tasks = escalation.read_stale_tasks(self.conn, tenant_id=T1)
        open_task_cards = {
            t["card_id"] for t in open_tasks if t["kind"] == "card_waiting_received"
        }

        for erased_card in (shred_named_card, shred_anon_card):
            self.assertNotIn(
                erased_card,
                open_task_cards,
                "all-shredded received (overlay='none') card surfaced in read_stale_tasks",
            )
            self.assertEqual(
                self._q(
                    "SELECT count(*) FROM spine.escalation_tasks "
                    "WHERE tenant_id = %s AND card_id = %s::uuid",
                    T1,
                    erased_card,
                )[0][0],
                0,
                "all-shredded received card opened an escalation_tasks row",
            )
            self.assertFalse(
                self._q(
                    "SELECT stale_pending FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s::uuid",
                    T1,
                    erased_card,
                )[0][0],
                "all-shredded received card flipped stale_pending=true",
            )
            self.assertEqual(
                self._q(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s::uuid "
                    "AND literal = 'report.stale_escalated'",
                    T1,
                    erased_card,
                )[0][0],
                0,
                "all-shredded received card sealed report.stale_escalated",
            )

        for control_card in (live_card, mixed_card, engaged_shred_card, bare_card):
            self.assertIn(
                control_card,
                open_task_cards,
                f"control card {control_card} must still open card_waiting_received",
            )
            self.assertTrue(
                self._q(
                    "SELECT stale_pending FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s::uuid",
                    T1,
                    control_card,
                )[0][0],
            )
            self.assertGreaterEqual(
                self._q(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s::uuid "
                    "AND literal = 'report.stale_escalated'",
                    T1,
                    control_card,
                )[0][0],
                1,
            )

    def test_concurrent_shred_and_record_step_serialize_across_noncanonical_uuid_forms(
        self,
    ):
        """P0 UUID canonicalization witness under PG18 + spine_app + FORCE RLS:
        When record_step passes hyphenless / braced / whitespace-padded / UUID
        forms for tenant_id and card_id while shred_envelope passes another
        valid PostgreSQL UUID spelling (e.g. braced uppercase tenant_id, PG
        uuid.UUID card_id), both MUST take the exact same slice advisory lock,
        block on locktype='advisory', and leave zero unshredded DEKs or
        surviving plaintext spine.ai_prose."""
        card_id, rep_id, report_dek = self._intake_and_dek(
            reporter_ref=PERSON_A,
            content_text="South stairwell handrail loose.",
        )

        step_tenant = T1.replace("-", "")
        step_card = "{" + card_id.replace("-", "").upper() + "}"
        shred_tenant = "{" + T1.upper() + "}"

        conn_step = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_app"),
            autocommit=True,
        )
        self.addCleanup(conn_step.close)
        conn_shred = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_app"),
            autocommit=True,
        )
        self.addCleanup(conn_shred.close)
        for c in (conn_step, conn_shred):
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        with conn_shred.cursor() as cur:
            cur.execute("SELECT pg_backend_pid()")
            shred_pid = cur.fetchone()[0]

        shred_err: list[BaseException] = []
        shred_done = threading.Event()

        def run_shred():
            try:
                shred_envelope(conn_shred, tenant_id=shred_tenant, dek_id=report_dek)
            except BaseException as exc:  # noqa: BLE001
                shred_err.append(exc)
            finally:
                shred_done.set()

        thread_shred = threading.Thread(target=run_shred, daemon=True)
        blocked_on_advisory = False
        finished_while_held = False

        try:
            with conn_step.transaction():
                # 1. Non-canonical hyphenless tenant + whitespace-padded braced card
                self.assertFalse(
                    _slice_already_shredded(conn_step, step_tenant, PERSON_A, step_card)
                )
                # 2. Mint uncommitted ai_prose DEK with uuid.UUID card form
                ai_dek, ai_salt = ensure_envelope(
                    conn_step,
                    tenant_id=step_tenant,
                    person_ref=PERSON_A,
                    data_class="ai_prose",
                    card_id=uuid.UUID(card_id),
                )
                # 3. Insert uncommitted ai_runs + plaintext spine.ai_prose
                prose_body = {
                    "rationale": "paraphrase under non-canonical UUID spelling"
                }
                body = {
                    "campus_relevant": True,
                    "emergency_like": False,
                    "person_implicating": False,
                    "confidence": 0.9,
                    "_prose_withheld": ["rationale"],
                    "_prose_commitment": {
                        **content_commitment(
                            ai_salt, json.dumps(prose_body, sort_keys=True)
                        ),
                        "dek_ref": ai_dek,
                    },
                }
                ref_list = [report_ref(rep_id)]
                with conn_step.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.ai_runs (tenant_id, card_id, step, "
                        "model_id, model_version, prompt_hash, input_refs, output, "
                        "confidence, source_refs) "
                        "VALUES (%s, %s::uuid, 'u1', 'm-fictional', 'v1', %s, %s, "
                        "%s, 0.9, %s) RETURNING run_id",
                        (
                            T1,
                            card_id,
                            prompt_hash("prompt-uuid-canonical"),
                            json.dumps(ref_list),
                            json.dumps(body),
                            json.dumps(ref_list),
                        ),
                    )
                    run_id = cur.fetchone()[0]
                    cur.execute(
                        "INSERT INTO spine.ai_prose (run_id, tenant_id, card_id, "
                        "person_ref, prose) VALUES (%s, %s, %s::uuid, %s, %s)",
                        (run_id, T1, card_id, PERSON_A, json.dumps(prose_body)),
                    )

                thread_shred.start()

                deadline = time.monotonic() + 5.0
                while time.monotonic() < deadline:
                    if shred_done.is_set():
                        finished_while_held = True
                        break
                    row = self._q(
                        "SELECT EXISTS ("
                        "  SELECT 1 FROM pg_locks "
                        "  WHERE pid = %s AND locktype = 'advisory' AND NOT granted"
                        ")",
                        shred_pid,
                    )[0][0]
                    if row:
                        blocked_on_advisory = True
                        break
                    shred_done.wait(0.02)
        finally:
            if thread_shred.is_alive():
                thread_shred.join(timeout=10.0)

        self.assertFalse(thread_shred.is_alive(), "shred_envelope thread hung")
        self.assertEqual(shred_err, [], f"shred_envelope raised: {shred_err!r}")
        self.assertFalse(
            finished_while_held,
            "shred_envelope bypassed advisory lock across non-canonical UUID spellings",
        )
        self.assertTrue(
            blocked_on_advisory,
            "shred_envelope did not block on identical slice advisory lock "
            "when tenant_id/card_id used different valid PostgreSQL UUID spellings",
        )

        dek_rows = self._q(
            "SELECT data_class, shredded_at IS NOT NULL, wrapped_dek "
            "FROM spine.dek_registry "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "ORDER BY data_class",
            T1,
            card_id,
        )
        self.assertEqual(
            [(cls, is_shred, bytes(w)) for cls, is_shred, w in dek_rows],
            [("ai_prose", True, b""), ("report_content", True, b"")],
        )
        surviving_prose = self._q(
            "SELECT count(*) FROM spine.ai_prose "
            "WHERE tenant_id = %s AND card_id = %s::uuid "
            "AND prose <> '{}'::jsonb",
            T1,
            card_id,
        )[0][0]
        self.assertEqual(surviving_prose, 0)


if __name__ == "__main__":
    unittest.main()
