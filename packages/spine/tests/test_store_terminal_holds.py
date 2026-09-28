"""Direct stored-tuple consistency: real SQL, independent of Python guards.

Every refusing witness names the new constraint and records the original
outcome and committed rows before asserting. Existing FK protections are
separate positive controls. Fixture rows are fictional, with scalar checks,
approval FKs and expiry satisfied; this does not claim human approval provenance.
"""
import json
import unittest
import uuid

import psycopg

from packages.spine.tests import db_util

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000002"
TERMINALS = ("resolved", "closed_unverified", "closed_not_campus", "merged")
FLIGHT = ("approved", "dispatching", "notice_active")
HOLD = "card_hold_consistency"
CONTEXT = "card_hold_context"


class StoredTerminalHolds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        cls.admin.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        cls.admin.execute("INSERT INTO spine.tenants "
                          "(tenant_id,slug,display_name,synthetic) VALUES "
                          "(%s,'cedar-store-fixture','Cedar Fixture University',true) "
                          "ON CONFLICT DO NOTHING", (T2,))

    def _conn(self, role="postgres", tenant=T1):
        c = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(c.close)
        c.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        c.execute("SET statement_timeout='12s'")
        if role == "spine_app":
            c.execute("SET ROLE spine_app")
        self.assertEqual(c.execute("SELECT current_user").fetchone()[0], role)
        return c

    @staticmethod
    def _axes(base, protect="guiding", overlay="none"):
        resolve = ("verified_resolved" if base in ("resolved", "resolved_pending_proof")
                   else "closed_unverified" if base == "closed_unverified"
                   else "owner_assigned")
        if base in ("resolved", "resolved_pending_proof"):
            protect = "protect_complete"
        prior = "resolved" if base == "reopened_for_correction" else None
        return base, resolve, protect, overlay, prior

    def _card(self, c, base="active", protect="guiding", overlay="none", tenant=T1, card=None):
        card = card or str(uuid.uuid4())
        c.execute("INSERT INTO spine.cards "
                  "(card_id,tenant_id,base,resolve,protect,overlay,prior_terminal) "
                  "VALUES (%s,%s,%s,%s,%s,%s,%s)",
                  (card, tenant, *self._axes(base, protect, overlay)))
        return card

    def _end(self, c, card, base, protect="guiding"):
        c.execute("UPDATE spine.cards SET base=%s,resolve=%s,protect=%s,"
                  "overlay=%s,prior_terminal=%s WHERE tenant_id=%s AND card_id=%s",
                  (*self._axes(base, protect), T1, card))

    @staticmethod
    def _aud(c, card, status="unserved", idx=0, tenant=T1):
        c.execute("INSERT INTO spine.audiences (tenant_id,card_id,audience_idx,"
                  "status,discharge_reason,discharged_by) VALUES (%s,%s,%s,%s,%s,%s)",
                  (tenant, card, idx, status,
                   "fictional waived obligation" if status == "discharged" else None,
                   "fixture-operator" if status == "discharged" else None))

    @staticmethod
    def _notice(c, card, state="approved", idx=0, correction=False):
        approval = str(uuid.uuid4())
        notice = str(uuid.uuid4())
        c.execute("INSERT INTO spine.approvals (approval_id,tenant_id,card_id,"
                  "approver_ref,reason,rendering_hash,artifact) VALUES "
                  "(%s,%s,%s,'fixture-operator','fictional store witness',%s,%s::jsonb)",
                  (approval, T1, card, bytes(32), '{"fixture":"stored tuple"}'))
        c.execute("INSERT INTO spine.notices (notice_id,tenant_id,card_id,audience_idx,"
                  "state,owner_ref,approval_id,expiry,harm_correction) VALUES "
                  "(%s,%s,%s,%s,%s,'fixture-operator',%s,now()+interval '1 day',%s)",
                  (notice, T1, card, idx, state,
                   approval if state in FLIGHT else None, correction))
        return notice, approval

    def _readback(self, cards):
        result = {}
        for card in cards:
            row = self.admin.execute("SELECT tenant_id::text,base,resolve,protect,overlay "
                                     "FROM spine.cards WHERE card_id=%s", (card,)).fetchone()
            aud = self.admin.execute("SELECT audience_idx,status FROM spine.audiences "
                                     "WHERE card_id=%s ORDER BY audience_idx", (card,)).fetchall()
            notices = self.admin.execute("SELECT notice_id::text,state,approval_id::text "
                                         "FROM spine.notices WHERE card_id=%s ORDER BY notice_id",
                                         (card,)).fetchall()
            approvals = self.admin.execute("SELECT count(*) FROM spine.approvals WHERE card_id=%s",
                                           (card,)).fetchone()[0]
            seals = self.admin.execute("SELECT literal,count(*) FROM spine.event_staging "
                                      "WHERE card_id=%s GROUP BY literal ORDER BY literal", (card,)).fetchall()
            result[card] = dict(card=row, audiences=aud, notices=notices,
                                approvals=approvals, seals=seals)
        return result

    def _attempt(self, c, label, operation, cards, expected=HOLD):
        error = None
        try:
            with c.transaction():
                operation()
        except Exception as exc:
            error = exc
        diag = getattr(error, "diag", None)
        observed = dict(case=label, committed=error is None,
                        error=type(error).__name__ if error else None,
                        sqlstate=getattr(error, "sqlstate", None),
                        constraint=getattr(diag, "constraint_name", None),
                        message=str(error) if error else None,
                        durable=self._readback(cards))
        print("STORE_WITNESS " + json.dumps(observed, default=str), flush=True)
        if expected is None:
            self.assertIsNone(error, observed)
        else:
            self.assertIsInstance(error, psycopg.IntegrityError, observed)
            self.assertEqual(diag.constraint_name, expected, observed)
            if expected in (HOLD, CONTEXT):
                self.assertEqual(error.sqlstate, "23514", observed)
        return observed

    def _compatibility_attempt(self, c, label, operation, card, expected):
        error = None
        try:
            with c.transaction():
                operation()
        except psycopg.Error as exc:
            error = exc
        # A new connection observes durable rows after success or rollback.
        with psycopg.connect(db_util.DSN, autocommit=True) as fresh:
            parent = fresh.execute("SELECT tenant_id::text,base FROM spine.cards "
                                   "WHERE card_id=%s", (card,)).fetchall()
            children = fresh.execute("SELECT tenant_id::text,status FROM spine.audiences "
                                     "WHERE card_id=%s", (card,)).fetchall()
        actual = (getattr(error, "sqlstate", None),
                  getattr(getattr(error, "diag", None), "constraint_name", None))
        observed = dict(case=label, committed=error is None, sqlstate=actual[0],
                        constraint=actual[1], message=str(error) if error else None,
                        durable_parent=parent, durable_children=children)
        print("STORE_COMPATIBILITY " + json.dumps(observed), flush=True)
        self.assertEqual(actual, expected, observed)
        self.assertEqual(len(children), 1 if expected == (None, None) else 0, observed)
        return observed

    def test_missing_parent_uses_real_fk_in_owner_replica_and_app_origin(self):
        ri = self.admin.execute(
            "SELECT con.conname,t.tgname,t.tgenabled FROM pg_constraint con "
            "JOIN pg_trigger t ON t.tgconstraint=con.oid "
            "WHERE con.conname='audiences_tenant_card_fkey' ORDER BY t.tgname").fetchall()
        self.assertEqual(len(ri), 4, ri)
        self.assertTrue(all(row[2] == "A" for row in ri), ri)
        counts = self.admin.execute(
            "SELECT count(*) FILTER (WHERE NOT t.tgisinternal AND t.tgenabled='A') "
            "FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid "
            "JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='spine'").fetchone()[0]
        rls = self.admin.execute(
            "SELECT count(*),count(*) FILTER (WHERE c.relrowsecurity), "
            "count(*) FILTER (WHERE c.relforcerowsecurity) FROM pg_class c "
            "JOIN pg_namespace n ON n.oid=c.relnamespace "
            "WHERE n.nspname='spine' AND c.relkind IN ('r','p')").fetchone()
        print("STORE_COMPATIBILITY_CATALOGUE " + json.dumps(
            dict(audience_fk_triggers=ri, spine_noninternal_always=counts,
                 spine_tables=rls[0], spine_rls=rls[1], spine_force_rls=rls[2])), flush=True)
        for role, mode in (("postgres", "origin"), ("postgres", "replica"),
                           ("spine_app", "origin")):
            c = self._conn(role)
            if mode == "replica":
                c.execute("SET session_replication_role=replica")
            self.assertEqual(c.execute("SHOW session_replication_role").fetchone()[0], mode)
            for shape in ("orphan", "foreign", "own"):
                with self.subTest(role=role, mode=mode, shape=shape):
                    card = str(uuid.uuid4())
                    if shape == "foreign":
                        self.admin.execute("SELECT set_config('app.tenant_id',%s,false)", (T2,))
                        try:
                            self._card(self.admin, tenant=T2, card=card)
                        finally:
                            self.admin.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
                    elif shape == "own":
                        self._card(c, card=card)
                    expected = ((None, None) if shape == "own" else
                                ("23503", "audiences_tenant_card_fkey"))
                    self._compatibility_attempt(c, role + "_" + mode + "_" + shape,
                                                lambda: self._aud(c, card), card, expected)

    def test_new_parent_after_old_snapshot_refuses_without_a_durable_hold(self):
        for role, mode in (("postgres", "origin"), ("postgres", "replica"),
                           ("spine_app", "origin")):
            for isolation in ("READ COMMITTED", "REPEATABLE READ"):
                with self.subTest(role=role, mode=mode, isolation=isolation):
                    c = self._conn(role)
                    if mode == "replica":
                        c.execute("SET session_replication_role=replica")
                    self.assertEqual(c.execute("SHOW session_replication_role").fetchone()[0], mode)
                    c.execute("SET default_transaction_isolation='" + isolation + "'")
                    card = str(uuid.uuid4())
                    def insert_after_snapshot():
                        self.assertEqual(c.execute("SELECT count(*) FROM spine.cards "
                                                   "WHERE tenant_id=%s AND card_id=%s",
                                                   (T1, card)).fetchone()[0], 0)
                        # admin autocommit makes this a separate durable step.
                        self._card(self.admin, "closed_not_campus", card=card)
                        visible = c.execute("SELECT count(*) FROM spine.cards "
                                            "WHERE tenant_id=%s AND card_id=%s",
                                            (T1, card)).fetchone()[0]
                        self.assertEqual(visible, 0 if isolation == "REPEATABLE READ" else 1)
                        self._aud(c, card)
                    expected = (("23503", "audiences_tenant_card_fkey")
                                if isolation == "REPEATABLE READ" else ("23514", HOLD))
                    observed = self._compatibility_attempt(
                        c, role + "_" + mode + "_new_parent_" + isolation,
                        insert_after_snapshot, card, expected)
                    self.assertEqual(observed["durable_parent"], [(T1, "closed_not_campus")])

    def test_each_terminal_refuses_each_independent_hold_on_card_update(self):
        c = self._conn()
        for base in TERMINALS:
            for leg in ("owed", *FLIGHT):
                with self.subTest(base=base, leg=leg):
                    card = self._card(c)
                    self._aud(c, card, "unserved" if leg == "owed" else "served")
                    # More than one slot: ending one obligation is not all.
                    self._aud(c, card, "served", idx=1)
                    if leg != "owed":
                        self._notice(c, card, leg)
                    self._attempt(c, "parent_update_" + base + "_" + leg,
                                  lambda: self._end(c, card, base), [card])

    def test_terminal_first_inserts_refuse_the_final_owed_or_live_tuple(self):
        c = self._conn()
        for base in TERMINALS:
            for leg in ("owed", "approved"):
                with self.subTest(base=base, leg=leg):
                    card = str(uuid.uuid4())
                    def insert():
                        self._card(c, base=base, card=card)
                        self._aud(c, card, "unserved" if leg == "owed" else "served")
                        if leg != "owed":
                            self._notice(c, card)
                    self._attempt(c, "terminal_insert_" + base + "_" + leg, insert, [card])
                    self.assertIsNone(self._readback([card])[card]["card"])

    def test_reverse_audience_creation_and_frozen_status_reset(self):
        c = self._conn("spine_app")
        for base in TERMINALS:
            for prior in (None, "served", "discharged"):
                with self.subTest(base=base, prior=prior):
                    card = self._card(c, base)
                    if prior:
                        self._aud(c, card, prior)
                    def owe():
                        if prior:
                            c.execute("UPDATE spine.audiences SET status='unserved' "
                                      "WHERE tenant_id=%s AND card_id=%s", (T1, card))
                        else:
                            self._aud(c, card)
                    self._attempt(c, "reverse_audience_" + base + "_" + str(prior), owe, [card])

    def test_reverse_notice_insertion_and_entry_into_each_flight_state(self):
        c = self._conn("spine_app")
        for base in TERMINALS:
            for state in FLIGHT:
                for insert in (False, True):
                    with self.subTest(base=base, state=state, insert=insert):
                        card = self._card(c, base)
                        self._aud(c, card, "served")
                        if not insert:
                            notice, approval = self._notice(c, card, "draft")
                        def fly():
                            if insert:
                                self._notice(c, card, state)
                            else:
                                c.execute("UPDATE spine.notices SET state=%s,approval_id=%s "
                                          "WHERE tenant_id=%s AND notice_id=%s",
                                          (state, approval, T1, notice))
                        self._attempt(c, "reverse_notice_" + base + "_" + state + "_" + str(insert),
                                      fly, [card])

    def test_protect_complete_cannot_owe_even_outside_terminals(self):
        c = self._conn()
        for base in ("active", "triaged", "reopened_for_correction"):
            with self.subTest(base=base):
                card = self._card(c, base)
                self._aud(c, card)
                self._attempt(c, "I1_parent_" + base,
                              lambda: c.execute("UPDATE spine.cards SET protect='protect_complete' "
                                                "WHERE card_id=%s", (card,)), [card])
                clean = self._card(c, base, "protect_complete")
                self._attempt(c, "I1_child_" + base, lambda: self._aud(c, clean), [clean])

    def test_pending_proof_rejects_both_holds_but_preserves_overlay(self):
        c = self._conn()
        for leg in ("owed", "notice_active"):
            with self.subTest(leg=leg):
                card = self._card(c, "resolved_pending_proof", overlay="engaged")
                if leg != "owed":
                    self._aud(c, card, "served")
                self._attempt(c, "pending_proof_" + leg,
                              lambda: self._aud(c, card) if leg == "owed" else self._notice(c, card, leg),
                              [card])
        card = str(uuid.uuid4())
        self._attempt(c, "pending_proof_overlay_allowed",
                      lambda: self._card(c, "resolved_pending_proof", overlay="engaged", card=card),
                      [card], expected=None)

    def test_valid_pretrack_completed_draft_and_reopened_correction_controls(self):
        c = self._conn("spine_app")
        for base, protect, status, state in (
                ("triaged", "none", "unserved", "draft"),
                ("active", "guiding", "unserved", "approved"),
                ("active", "protect_complete", "served", "draft"),
                # Full I6 is explicitly outside this bounded store predicate.
                ("active", "protect_complete", "served", "approved"),
                ("reopened_for_correction", "protect_complete", "served", "notice_active"),
                ("reopened_for_correction", "protect_complete", "discharged", "approved")):
            with self.subTest(base=base, protect=protect, status=status, state=state):
                card = str(uuid.uuid4())
                def lawful():
                    self._card(c, base, protect, card=card)
                    self._aud(c, card, status)
                    self._notice(c, card, state, correction=base == "reopened_for_correction")
                self._attempt(c, "lawful_" + base + "_" + protect + "_" + status + "_" + state,
                              lawful, [card], expected=None)

    def test_reparented_owed_audience_and_live_notice_validate_new_parent(self):
        c = self._conn()
        for table in ("audiences", "notices"):
            with self.subTest(table=table):
                old, new = self._card(c), self._card(c, "closed_not_campus")
                self._aud(c, old, "unserved" if table == "audiences" else "served")
                if table == "notices":
                    self._aud(c, new, "served")
                    self._notice(c, old)
                self._attempt(c, "reparent_" + table,
                              lambda: c.execute("UPDATE spine." + table + " SET card_id=%s "
                                                "WHERE tenant_id=%s AND card_id=%s", (new, T1, old)),
                              [old, new])

    def test_existing_composite_fk_already_refuses_parent_tenant_split(self):
        c = self._conn()
        card = self._card(c)
        self._aud(c, card)
        self._attempt(c, "existing_parent_tenant_fk",
                      lambda: c.execute("UPDATE spine.cards SET tenant_id=%s WHERE card_id=%s", (T2, card)),
                      [card], expected="audiences_tenant_card_fkey")

    def test_complete_owner_removal_and_empty_parent_tenant_move_are_not_blanket_forbidden(self):
        c = self._conn()
        card = self._card(c)
        self._aud(c, card)
        def remove():
            c.execute("DELETE FROM spine.audiences WHERE card_id=%s", (card,))
            c.execute("DELETE FROM spine.cards WHERE card_id=%s", (card,))
        self._attempt(c, "owner_removes_debt_and_parent", remove, [card], expected=None)
        card = self._card(c)
        def move():
            c.execute("SELECT set_config('app.tenant_id',%s,true)", (T2,))
            c.execute("UPDATE spine.cards SET tenant_id=%s WHERE card_id=%s", (T2, card))
        self._attempt(c, "empty_parent_moves_tenant", move, [card], expected=None)

    def test_final_lawful_multi_statement_states_in_both_orders(self):
        c = self._conn()
        for parent_first in (False, True):
            for leg in ("owed", "flight"):
                with self.subTest(parent_first=parent_first, leg=leg):
                    card = self._card(c)
                    self._aud(c, card, "unserved" if leg == "owed" else "served")
                    if leg == "flight":
                        notice, _ = self._notice(c, card)
                    def finish():
                        def parent():
                            self._end(c, card, "closed_not_campus", "protect_complete")
                        def child():
                            if leg == "owed":
                                c.execute("UPDATE spine.audiences SET status='served' WHERE card_id=%s", (card,))
                            else:
                                c.execute("UPDATE spine.notices SET state='notice_resolved' WHERE notice_id=%s", (notice,))
                        (parent if parent_first else child)()
                        (child if parent_first else parent)()
                        c.execute("SET CONSTRAINTS ALL IMMEDIATE")
                    self._attempt(c, "lawful_final_" + leg + "_" + str(parent_first),
                                  finish, [card], expected=None)

    def test_immediate_mode_checks_child_after_its_real_write(self):
        c = self._conn()
        card = self._card(c, "closed_not_campus")
        def immediate():
            c.execute("SET CONSTRAINTS ALL IMMEDIATE")
            self._aud(c, card)
        self._attempt(c, "immediate_child_insert", immediate, [card])
        self.assertEqual(self._readback([card])[card]["audiences"], [])

    def test_nested_savepoint_can_finish_but_outer_commit_refuses_atomically(self):
        c = self._conn()
        card = self._card(c)
        self._aud(c, card)
        before = self._readback([card])
        reached = []
        def stage():
            with c.transaction():
                c.execute("UPDATE spine.cards SET protect='protect_complete' WHERE card_id=%s", (card,))
                self._notice(c, card, "draft")
                c.execute("INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) "
                          "VALUES (%s,%s,'notice.drafted',%s::jsonb)",
                          (T1, card, '{"fixture":"deferred rollback","_actor":{"type":"system_job","ref":"store-fixture"}}'))
            reached.append("savepoint_returned")
        self._attempt(c, "outer_commit_after_savepoint", stage, [card])
        self.assertEqual(reached, ["savepoint_returned"])
        self.assertEqual(self._readback([card]), before)

    def test_deferred_fire_rechecks_current_tenant_for_owner_and_app(self):
        for role in ("postgres", "spine_app"):
            for changed in ("", "not-a-tenant", T2):
                with self.subTest(role=role, changed=changed):
                    c = self._conn(role)
                    card = str(uuid.uuid4())
                    def lose_context():
                        self._card(c, card=card)
                        c.execute("SELECT set_config('app.tenant_id',%s,true)", (changed,))
                    self._attempt(c, "deferred_context_" + role + "_" + changed,
                                  lose_context, [card], expected=CONTEXT)
                    self.assertIsNone(self._readback([card])[card]["card"])


    def _thread(self, operation):
        import threading
        outcome = {}
        def run():
            try:
                outcome["value"] = operation()
            except Exception as exc:
                outcome["error"] = exc
            finally:
                outcome["done"] = True
        thread = threading.Thread(target=run)
        thread.start()
        self.addCleanup(thread.join, 15)
        return thread, outcome

    def _blocked_or_finished(self, waiter, first, outcome):
        import threading
        import time
        deadline, pace = time.monotonic() + 8, threading.Event()
        while time.monotonic() < deadline:
            if outcome.get("done"):
                return "finished"
            pids = self.admin.execute("SELECT pg_blocking_pids(%s)",
                                      (waiter.info.backend_pid,)).fetchone()[0]
            if first.info.backend_pid in pids:
                return "blocked_by_first"
            pace.wait(.01)
        self.fail("neither a completed transaction nor its actual blocking PID was observed")

    def _race_operations(self, c, card, kind, notice=None, approval=None):
        def parent():
            if kind == "complete":
                c.execute("UPDATE spine.cards SET protect='protect_complete' WHERE card_id=%s", (card,))
            else:
                self._end(c, card, "closed_not_campus")
        def child():
            if kind == "flight":
                c.execute("UPDATE spine.notices SET state='approved',approval_id=%s "
                          "WHERE notice_id=%s", (approval, notice))
            else:
                self._aud(c, card)
        return parent, child

    def _race_record(self, label, card, outcomes, progress):
        observed = {key: dict(error=type(out["error"]).__name__,
                             sqlstate=getattr(out["error"], "sqlstate", None),
                             constraint=getattr(getattr(out["error"], "diag", None), "constraint_name", None),
                             message=str(out["error"])) if "error" in out else out
                    for key, out in outcomes.items()}
        got = self._readback([card])[card]
        print("STORE_RACE " + json.dumps(dict(case=label, outcomes=observed,
              progress=progress, durable=got), default=str), flush=True)
        return got

    def _assert_consistent(self, got):
        _, base, _, protect, _ = got["card"]
        owed = any(status == "unserved" for _, status in got["audiences"])
        flight = any(state in FLIGHT for _, state, _ in got["notices"])
        self.assertFalse(protect == "protect_complete" and owed, got)
        self.assertFalse(base in TERMINALS and (owed or flight), got)
        self.assertFalse(base == "resolved_pending_proof" and flight, got)

    def test_real_RC_transactions_serialize_both_acquisition_orders(self):
        import threading
        for kind in ("owed", "flight", "complete"):
            for parent_first in (True, False):
                with self.subTest(kind=kind, parent_first=parent_first):
                    setup = self._conn()
                    card = self._card(setup)
                    notice = approval = None
                    if kind == "flight":
                        self._aud(setup, card, "served")
                        notice, approval = self._notice(setup, card, "draft")
                    first, second = self._conn(), self._conn()
                    p1, c1 = self._race_operations(first, card, kind, notice, approval)
                    p2, c2 = self._race_operations(second, card, kind, notice, approval)
                    ready, release = threading.Event(), threading.Event()
                    # Registered after joins below so teardown releases before joining.
                    def hold_first():
                        with first.transaction():
                            (p1 if parent_first else c1)()
                            ready.set()
                            if not release.wait(10):
                                raise AssertionError("first writer release timed out")
                    def finish_second():
                        with second.transaction():
                            (c2 if parent_first else p2)()
                    a, oa = self._thread(hold_first)
                    self.addCleanup(release.set)
                    self.assertTrue(ready.wait(8))
                    b, ob = self._thread(finish_second)
                    self.addCleanup(release.set)
                    progress = self._blocked_or_finished(second, first, ob)
                    release.set()
                    a.join(15); b.join(15)
                    self.assertFalse(a.is_alive() or b.is_alive())
                    got = self._race_record("RC_" + kind + "_" + str(parent_first), card,
                                            {"first": oa, "second": ob}, progress)
                    self.assertNotIn("error", oa)
                    self.assertIsInstance(ob.get("error"), psycopg.IntegrityError)
                    self.assertEqual(ob["error"].diag.constraint_name, HOLD)
                    self.assertEqual(progress, "blocked_by_first")
                    self._assert_consistent(got)

    def test_real_old_repeatable_read_snapshot_requires_parent_version_conflict(self):
        for kind in ("owed", "flight", "complete"):
            with self.subTest(kind=kind):
                setup = self._conn()
                card = self._card(setup)
                notice = approval = None
                if kind == "flight":
                    self._aud(setup, card, "served")
                    notice, approval = self._notice(setup, card, "draft")
                older, fresh = self._conn(), self._conn()
                parent, _ = self._race_operations(older, card, kind, notice, approval)
                _, child = self._race_operations(fresh, card, kind, notice, approval)
                error = None
                try:
                    with older.transaction():
                        older.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
                        older.execute("SELECT protect FROM spine.cards WHERE card_id=%s", (card,)).fetchone()
                        older.execute("SELECT count(*) FROM spine.audiences WHERE card_id=%s", (card,)).fetchone()
                        with fresh.transaction():
                            child()
                        parent()
                except Exception as exc:
                    error = exc
                got = self._race_record("RR_old_snapshot_" + kind, card,
                                        {"older": {"error": error} if error else {"committed": True},
                                         "fresh": {"committed": True}}, "older_snapshot_then_fresh_commit")
                self.assertIsInstance(error, psycopg.errors.SerializationFailure)
                self.assertEqual(error.sqlstate, "40001")
                self._assert_consistent(got)

    def test_serializable_old_snapshot_safely_aborts_without_blind_retry(self):
        setup = self._conn()
        card = self._card(setup)
        older, fresh = self._conn(), self._conn()
        error = None
        try:
            with older.transaction():
                older.execute("SET TRANSACTION ISOLATION LEVEL SERIALIZABLE")
                older.execute("SELECT protect FROM spine.cards WHERE card_id=%s", (card,)).fetchone()
                older.execute("SELECT count(*) FROM spine.audiences WHERE card_id=%s", (card,)).fetchone()
                with fresh.transaction():
                    fresh.execute("SET TRANSACTION ISOLATION LEVEL SERIALIZABLE")
                    self._aud(fresh, card)
                self._end(older, card, "closed_not_campus")
        except Exception as exc:
            error = exc
        got = self._race_record("serializable_old_snapshot", card,
                                {"older": {"error": error} if error else {"committed": True},
                                 "fresh": {"committed": True}}, "older_snapshot_then_fresh_commit")
        self.assertIsInstance(error, psycopg.errors.SerializationFailure)
        self.assertEqual(error.sqlstate, "40001")
        self._assert_consistent(got)

    def test_parent_touch_changes_the_tuple_only_and_preserves_notice_content_seal(self):
        c = self._conn('spine_app')
        card = self._card(c)
        def parent():
            return c.execute('SELECT ctid::text,xmin::text,to_jsonb(c) FROM spine.cards c '
                             'WHERE tenant_id=%s AND card_id=%s', (T1, card)).fetchone()
        initial = parent()
        self._aud(c, card)
        after_audience = parent()
        self.assertNotEqual(initial[:2], after_audience[:2])
        self.assertEqual(initial[2], after_audience[2])
        notice, approval = self._notice(c, card)
        after_notice = parent()
        self.assertNotEqual(after_audience[:2], after_notice[:2])
        self.assertEqual(initial[2], after_notice[2])
        signed = c.execute('SELECT rendering_hash,artifact FROM spine.approvals '
                           'WHERE approval_id=%s', (approval,)).fetchone()
        c.execute("UPDATE spine.notices SET state='dispatching' WHERE notice_id=%s", (notice,))
        self.assertEqual(parent(), after_notice, 'live-to-live needlessly touched the parent')
        # Existing BEFORE content seal must still refuse the original edit;
        # the new serializer must not hide or relax it.
        with self.assertRaises(psycopg.errors.RaiseException) as caught:
            c.execute("UPDATE spine.notices SET instruction='Different fictional words' "
                      'WHERE notice_id=%s', (notice,))
        self.assertNotEqual(caught.exception.diag.constraint_name, HOLD)
        self.assertIn('change to CONTENT', str(caught.exception))
        self.assertEqual(caught.exception.sqlstate, 'P0001')
        self.assertEqual(parent(), after_notice)
        self.assertEqual(c.execute('SELECT rendering_hash,artifact FROM spine.approvals '
                                  'WHERE approval_id=%s', (approval,)).fetchone(), signed)
        self.assertEqual(c.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',
                                   (card,)).fetchone()[0], 0)
        print('STORE_TOUCH', json.dumps({'card_axes_identical': True,
              'real_tuple_versions': [initial[:2], after_audience[:2], after_notice[:2]],
              'live_to_live_untouched': True, 'signed_artifact_identical': True,
              'content_refusal': caught.exception.diag.constraint_name,
              'content_sqlstate': caught.exception.sqlstate}), flush=True)

    def test_old_repeatable_read_child_cannot_miss_a_new_parent_terminal(self):
        for leg in ('owed', 'flight'):
            with self.subTest(leg=leg):
                fresh, older = self._conn(), self._conn('spine_app')
                card = self._card(fresh)
                if leg == 'flight':
                    self._aud(fresh, card, 'served')
                error = None
                try:
                    with older.transaction():
                        older.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ')
                        older.execute('SELECT base FROM spine.cards WHERE card_id=%s', (card,)).fetchone()
                        self._end(fresh, card, 'closed_not_campus')
                        if leg == 'owed':
                            self._aud(older, card)
                        else:
                            self._notice(older, card)
                except psycopg.Error as exc:
                    error = exc
                got = self._race_record('old_rr_child_' + leg, card,
                    {'older': {'error': error} if error else {'committed': True},
                     'fresh': {'committed': True}}, 'older_snapshot_then_parent_commit')
                self.assertIsInstance(error, psycopg.errors.SerializationFailure)
                self._assert_consistent(got)

if __name__ == "__main__":
    unittest.main()
