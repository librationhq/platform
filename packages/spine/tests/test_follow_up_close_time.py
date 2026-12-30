"""When a human Close can take effect.

Each case gets a fresh fictional campus. Observe a wait in PostgreSQL before
and after the public read or clock sample. A timeout is never evidence.
"""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from time import monotonic

from psycopg.conninfo import make_conninfo

from packages.spine import worker
from packages.spine.tests import test_follow_up_names_a_human as campus


T, DESK, READER = campus.T, campus.DISPATCHER, campus.APPROVER
PRIMARY, BACKUP = campus.ONCALL, campus.BACKUP
TASKS = "/api/console/escalations"
PHONE, HALL = "Reached by phone", "Met in the hall"
TIME_DETAIL = (
    "This attempt didn’t close the follow-up. "
    "The closing time would be earlier than activity already recorded."
)


def _post(client, task, reason):
    return client.post(f"{TASKS}/{task}/resolve", json={"reason": reason},
                       follow_redirects=False)


class _Close(campus._Campus):
    def setUp(self):
        super().setUp()
        os.environ["SPINE_DATABASE_URL"] = make_conninfo(
            self._app_dsn(), application_name="close-time", connect_timeout=4,
            options="-c role=spine_app -c lock_timeout=15s -c statement_timeout=20s")
        self.conn.execute("SET statement_timeout = '20s'")
        self.gate = self._app("fixture")
        self.gate.execute("SET lock_timeout = '15s'")
        self.gate.execute("SET statement_timeout = '20s'")
        self.gate.execute("SET idle_in_transaction_session_timeout = '30s'")

    def _now(self):
        return self.gate.execute("SELECT clock_timestamp()").fetchone()[0]

    def _mark(self):
        [(mark,)] = self._q("SELECT max(staging_seq) FROM spine.event_staging "
                            "WHERE tenant_id = %s", (T,))
        self.assertIsNotNone(mark)
        return mark

    def _events(self, mark):
        return self._q("""
            SELECT literal, card_id::text, payload, xmin::text
            FROM spine.event_staging WHERE tenant_id = %s AND staging_seq > %s
            ORDER BY staging_seq
        """, (T, mark))

    def _access(self, event, seat, scope, route, purpose, subjects):
        literal, card, payload, _ = event
        self.assertTrue((literal, card) == ("access.member_view", None))
        self.assertIsNotNone(campus._at(payload["at"]).utcoffset())
        self.assertTrue(payload == {
            "scope": "console." + scope, "route": route, "purpose": purpose,
            "subjects": subjects, "count": sum(map(len, subjects.values())),
            "at": payload["at"], "seat": seat, "_actor": {"type": "human", "ref": seat}})

    def _claim(self, card, item, seat, reason, reply, events, upper):
        self.assertEqual(reply.status_code, 200)
        task, notice = item["task_id"], item["notice_id"]
        [(done, who, why, xid)] = self._q("""
            SELECT resolved_at, resolved_by, resolved_reason, xmin::text
            FROM spine.restore_reach_tasks
            WHERE tenant_id = %s AND task_id = %s AND notice_id = %s AND member_ref = %s
        """, (T, task, notice, item["member_ref"]))
        self.assertTrue(who == seat and why == reason and done <= upper)
        fields = dict(task_id=task, notice_id=notice, member_ref=item["member_ref"],
                      high_need=item["high_need"], resolved_by=seat)
        self.assertTrue(reply.json() == dict(fields, reason=item["reason"],
                                             resolved_at=done.isoformat()))
        closed, viewed = events
        self.assertTrue(closed == ("restore_reach.resolved", card, dict(
            fields, opened_reason=item["reason"], resolved_reason=reason,
            _actor={"type": "human", "ref": seat}), xid))
        self.assertTrue(viewed[3] == xid)
        self._access(viewed, seat, "resolve_escalation",
                     "POST /api/console/escalations/{task_id}/resolve",
                     "resolve a restore-reach task", {"task": [task], "notice": [notice]})
        return done


class _Wait(_Close):
    def _wait(self, job, blocker, statement, *, name="close-time", may_refuse=False):
        deadline = monotonic() + 5
        while monotonic() < deadline:
            if job.done():
                result = job.result()
                if may_refuse and result.status_code == 403:
                    return None
                self.fail("operation finished before the required lock wait")
            rows = self._q("""
                SELECT pid, xact_start, query_start FROM pg_stat_activity
                WHERE datname = current_database() AND usename = %s
                  AND application_name = %s AND state = 'active'
                  AND wait_event_type = 'Lock'
                  AND pg_blocking_pids(pid) = ARRAY[%s]::integer[]
                  AND strpos(query, %s) > 0
            """, (self.login, name, blocker, statement))
            if len(rows) == 1:
                return rows[0]
        self.fail("missing direct wait on " + statement)


class _OpenRead(_Wait):
    def _facts(self, reader, card, notice, tasks):
        reply = reader.get(f"/api/console/cards/{card}/late-disposition",
                           follow_redirects=False)
        self.assertEqual(reply.status_code, 200)
        body = reply.json()
        rows = body["last_inch"]
        self.assertTrue(body["card_id"] == card and len(rows) == len(tasks)
                        and all(r["notice_id"] == notice for r in rows))
        facts = {r["task_id"]: r for r in rows}
        self.assertTrue(set(facts) == set(tasks))
        return facts

    def _read_while_open(self, tags):
        self.roster(DESK, DESK)
        card, notice, members = self.two_people(tags)
        self.end_and_sweep(self.gate)
        owed = self.owed(notice, DESK)
        self.assertTrue(set(owed) == set(members))
        tasks = [owed[m]["task_id"] for m in members]
        self.assertEqual(len(set(tasks)), len(tags))
        holdings = [self.holdings(t) for t in tasks]
        for member, [holding] in zip(members, holdings):
            item = owed[member]
            self.assertTrue(item["held_by"] == holding["holder_ref"] == DESK
                            and item["holding_id"] == holding["holding_id"]
                            and holding["ended_at"] is None
                            and campus._at(item["ack_due"]) == holding["ack_deadline"])

        # Concurrent requests by one holder use distinct signed-in browsers.
        clients = [self.client(DESK)]
        if len(tasks) == 2:
            self.clients.pop(DESK)
            clients.append(self.client(DESK))
        reader = self.client(READER)
        mark = self._mark()
        jobs, waits = [], []
        reasons = (PHONE, HALL)
        statements = ("spine.restore_reach_tasks", "spine.notices")
        # Hold only the first task. The second POST, if present, must
        # wait directly on the first POST for the common notice.
        with ThreadPoolExecutor(max_workers=len(tasks)) as pool:
            with self.gate.transaction():
                locked = self.gate.execute("""
                    SELECT 1 FROM spine.restore_reach_tasks
                    WHERE tenant_id = %s AND notice_id = %s AND task_id = %s
                      AND resolved_at IS NULL FOR NO KEY UPDATE
                """, (T, notice, tasks[0])).fetchone()
                self.assertTrue(locked == (1,))
                blocker = self.gate.info.backend_pid
                for i, task in enumerate(tasks):
                    job = pool.submit(_post, clients[i], task, reasons[i])
                    waiting = self._wait(job, blocker, statements[i])
                    jobs.append(job)
                    waits.append((blocker, waiting))
                    blocker = waiting[0]
                before = self._now()
                opened = self._facts(reader, card, notice, tasks)
                self.assertTrue(all(f["evidence"] == "open" and
                                    f["resolved_at"] is f["resolved_by"] is None
                                    for f in opened.values()))
                sample = self._now()
                for i, (blocker, waiting) in enumerate(waits):
                    self.assertTrue(waiting[1] <= waiting[2] < before <= sample)
                    self.assertTrue(self._wait(jobs[i], blocker, statements[i]) == waiting)
            replies = [job.result(timeout=25) for job in jobs]

        upper = self._now()
        after = self._facts(reader, card, notice, tasks)
        self.assertTrue([self.holdings(t) for t in tasks] == holdings)
        if len(tasks) == 2:
            self.assertTrue(set(tasks).isdisjoint(self.lane(DESK)))
        events = self._events(mark)
        self.assertEqual(len(events), 2 + 2 * len(tasks))
        for event in (events[0], events[-1]):
            self._access(event, READER, "late_disposition",
                         "GET /api/console/cards/{card_id}/late-disposition",
                         "read one card's disposition facts",
                         {"card": [card], "notice": [notice], "task": sorted(tasks)})
        for i, task in enumerate(tasks):
            done = self._claim(card, owed[members[i]], DESK, reasons[i], replies[i],
                               events[1 + 2 * i:3 + 2 * i], upper)
            fact = after[task]
            self.assertTrue(campus._at(fact["resolved_at"]) == done
                            and fact == dict(opened[task], evidence="human_claim",
                                             resolved_by=DESK, resolved_at=fact["resolved_at"]))
        # The single POST waited for the task. In the sibling case test
        # the second POST independently of when the first sampled its time.
        return before, sample, campus._at(after[tasks[-1]]["resolved_at"])


class CloseWaitingOnTask(_OpenRead):
    def test_holder_close_follows_open_read_while_task_locked(self):
        before, sample, done = self._read_while_open(("x",))
        self.assertTrue(done >= before, "CLOSE_PREDATES_OPEN_READ_UNDER_TASK_LOCK")
        self.assertTrue(done >= sample, "CLOSE_PREDATES_TASK_RELEASE_BOUND")


class FollowUpEffectiveTime(_OpenRead):
    def test_resolution_waiting_for_sibling_follows_open_card_read(self):
        _, sample, done = self._read_while_open(("a", "b"))
        self.assertTrue(done >= sample, "resolution predates the open read and notice lock")


class HandoverMeetsClose(_Wait):
    def _overlap(self, sweep, client, task, holding):
        blocker, pid = self.gate.info.backend_pid, sweep.info.backend_pid
        update = "UPDATE spine.last_inch_holders"
        with ThreadPoolExecutor(max_workers=2) as pool:
            with self.gate.transaction():
                row = self.gate.execute("""
                    SELECT 1 FROM spine.last_inch_holders
                    WHERE tenant_id = %s AND task_id = %s AND holding_id = %s
                      AND ended_at IS NULL FOR NO KEY UPDATE
                """, (T, task, holding)).fetchone()
                self.assertTrue(row == (1,))
                handover = pool.submit(worker._sweep, sweep, tenant_id=T, now=campus.NOW)
                first = self._wait(handover, blocker, update, name="handover")
                self.assertTrue(first[0] == pid)
                # The backup is not yet the holder when it submits. Permit
                # an early authority refusal. Success requires a notice wait.
                close = pool.submit(_post, client, task, HALL)
                second = self._wait(close, pid, "spine.notices", may_refuse=True)
                sample = self._now()
                self.assertTrue(self._wait(handover, blocker, update, name="handover") == first)
                if second is not None:
                    self.assertTrue(second[1] <= second[2] < sample)
                    self.assertTrue(self._wait(close, pid, "spine.notices") == second)
            handover.result(timeout=25)
            reply = close.result(timeout=25)
        return sample, reply

    def test_close_waiting_for_handover_follows_assignment_or_is_refused(self):
        sweep = self._app("handover")
        sweep.execute("SET lock_timeout = '15s'")
        sweep.execute("SET statement_timeout = '20s'")
        self._seat(PRIMARY, "Own On-Call")
        self._seat(BACKUP, "Own Backup")
        self.roster(READER, PRIMARY, BACKUP)
        card, notice, [member] = self.two_people(("x",))
        self.end_and_sweep(sweep)
        client = self.client(BACKUP)
        self.leave(PRIMARY)
        [item] = self.get(TASKS, BACKUP)["escalations"]
        task = item["task_id"]
        [prior] = self.holdings(task)
        due = campus._at(item["opened_at"]) + timedelta(minutes=prior["ack_window_minutes"])
        self.assertTrue(item["notice_id"] == notice and item["member_ref"] == member
                        and item["held_by"] is None and prior["holder_ref"] == PRIMARY
                        and prior["ended_at"] is None
                        and prior["ack_deadline"] == campus._at(item["ack_due"]) == due)
        [(version,)] = self._q("""
            SELECT xmin::text FROM spine.restore_reach_tasks
            WHERE tenant_id = %s AND task_id = %s AND resolved_at IS NULL
        """, (T, task))
        mark = self._mark()
        sample, reply = self._overlap(sweep, client, task, prior["holding_id"])
        upper = self._now()
        old, new = self.holdings(task)
        self.assertTrue(old == dict(prior, ended_at=old["ended_at"], ended_reason="holder_left")
                        and old["assigned_at"] <= old["ended_at"] <= new["assigned_at"])
        self.assertTrue(new["from_holding"] == old["holding_id"] and new["ended_at"] is None
                        and new["holder_ref"] == BACKUP and new["basis"] == "on_call_backup"
                        and new["ack_deadline"] == due and sample <= new["assigned_at"] <= upper)
        events = self._events(mark)
        if reply.status_code == 403:
            [row] = self._q("""
                SELECT resolved_at, resolved_by, resolved_reason, xmin::text
                FROM spine.restore_reach_tasks
                WHERE tenant_id = %s AND task_id = %s AND notice_id = %s
            """, (T, task, notice))
            self.assertTrue(row == (None, None, None, version) and not events)
            self.assertTrue(self.lane(BACKUP)[task]["holding_id"] == new["holding_id"])
            return
        done = self._claim(card, item, BACKUP, HALL, reply, events, upper)
        self.assertTrue(done >= new["assigned_at"], "CLOSE_PREDATES_BACKUP_ASSIGNMENT")


class _TimeConflict(_Close):
    def _record(self, task):
        return self._q("""
            SELECT t.xmin::text, to_jsonb(t), h.xmin::text, to_jsonb(h)
            FROM spine.restore_reach_tasks t
            JOIN spine.last_inch_holders h USING (tenant_id, task_id)
            WHERE t.tenant_id = %s AND t.task_id = %s
            ORDER BY h.assigned_at, h.holding_id
        """, (T, task))

    def _counts(self):
        [row] = self._q("""
            SELECT count(*), (SELECT count(*) FROM spine.events WHERE tenant_id = %s)
            FROM spine.event_staging WHERE tenant_id = %s
        """, (T, T))
        return row

    def _refusal_and_control(self, card, notice, members, owed, ahead, control_reason):
        member, other = members
        self.assertTrue(set(owed) == set(members))
        blocked, valid = owed[member]["task_id"], owed[other]["task_id"]
        self.assertTrue(blocked != valid and all(
            item["held_by"] == DESK and item["holding_id"] for item in owed.values()))
        holder = self.client(DESK)
        before = self._record(blocked), self._record(valid)
        self.assertTrue(all(before))
        for record in before:
            task = record[0][1]
            self.assertTrue(task["resolved_at"] is task["resolved_by"] is None
                            and task["resolved_reason"] is None)
        mark, counts = self._mark(), self._counts()
        start = self._now()
        self.assertTrue(campus._at(owed[other]["held_since"]) <= start < ahead
                        and all(campus._at(item["opened_at"]) <= start for item in owed.values()))
        refused = _post(holder, blocked, PHONE)
        self.assertTrue(start <= self._now() < ahead)
        self.assertTrue((self._record(blocked), self._record(valid)) == before)
        self.assertEqual(refused.status_code, 409)
        self.assertTrue(refused.headers["content-type"].split(";")[0] == "application/json")
        self.assertTrue(all(value not in refused.text for value in (member, other, PHONE)))
        # Check staging before a subsequent GET creates its own access record.
        self.assertTrue(not self._events(mark) and self._counts() == counts)
        self.assertTrue(self.owed(notice, DESK) == owed)

        mark = self._mark()
        reply = _post(holder, valid, control_reason)
        self._claim(card, owed[other], DESK, control_reason, reply, self._events(mark), self._now())
        self.assertTrue(self._record(blocked) == before[0])
        self.assertTrue([r[2:] for r in self._record(valid)] == [r[2:] for r in before[1]])
        self.assertTrue(self.owed(notice, DESK) == {member: owed[member]})

        # Check exact wording after the control. Reject duplicate detail keys.
        fields = json.loads(refused.content, object_pairs_hook=list)
        self.assertTrue(fields == [("detail", TIME_DETAIL)], "CLOSE_TIME_DETAIL")


class FollowUpClockReversal(_TimeConflict):
    def test_holder_cannot_close_before_their_own_assignment(self):
        self._seat(PRIMARY, "Own On-Call")
        self.roster(DESK, PRIMARY, DESK)
        card, notice, members = self.two_people()
        self.end_and_sweep(self.gate)
        member = members[0]
        initial = self.owed(notice, DESK)[member]
        task = initial["task_id"]
        self.assertTrue(initial["held_by"] == PRIMARY)
        self.leave(PRIMARY)
        # First transfer on a fast clock. The worker transfers the sibling
        # on today's clock. Neither action resets the original deadline.
        with self.gate.transaction():
            [(since,)] = self.gate.execute("""
                UPDATE spine.last_inch_holders
                SET ended_at = now() + interval '1 day', ended_reason = 'holder_left'
                WHERE tenant_id = %s AND task_id = %s AND holder_ref = %s
                  AND ended_at IS NULL
                RETURNING ended_at
            """, (T, task, PRIMARY)).fetchall()
            self.gate.execute("""
                INSERT INTO spine.last_inch_holders
                    (tenant_id, task_id, holder_ref, basis, assigned_at,
                     ack_window_minutes, window_source, window_policy,
                     ack_deadline, from_holding)
                SELECT tenant_id, task_id, %s, 'on_call_backup', ended_at,
                       ack_window_minutes, window_source, window_policy,
                       ack_deadline, holding_id
                FROM spine.last_inch_holders
                WHERE tenant_id = %s AND task_id = %s AND ended_at = %s
            """, (DESK, T, task, since))
        self.beat(self.gate)
        owed = self.owed(notice, DESK)
        prior, current = self.holdings(task)
        self.assertTrue(owed[member]["task_id"] == task
                        and prior["holding_id"] == initial["holding_id"] == current["from_holding"]
                        and current["holding_id"] == owed[member]["holding_id"]
                        and current["ack_deadline"] == prior["ack_deadline"]
                        and campus._at(owed[member]["held_since"]) == since)
        self._refusal_and_control(card, notice, members, owed, since, HALL)


class CloseExplainsTime(_TimeConflict):
    def test_time_conflict_keeps_the_task_open_and_explains_the_refusal(self):
        self.roster(DESK, DESK)
        card, notice, members = self.two_people()
        self.end_and_sweep(self.gate)
        initial = self.owed(notice, DESK)[members[0]]
        # A stored fixture condition only. The schema already allows this
        # single acknowledgement. No acceptance endpoint is exercised.
        [(ahead,)] = self._q("""
            UPDATE spine.last_inch_holders
            SET acked_by = holder_ref, acked_at = clock_timestamp() + interval '1 day'
            WHERE tenant_id = %s AND task_id = %s AND holding_id = %s
              AND holder_ref = %s AND ended_at IS NULL AND acked_at IS NULL
            RETURNING acked_at
        """, (T, initial["task_id"], initial["holding_id"], DESK))
        owed = self.owed(notice, DESK)
        self.assertTrue(owed[members[0]]["holding_id"] == initial["holding_id"])
        now = self._now()
        for item in owed.values():
            self.assertEqual(len(self._record(item["task_id"])), 1)
            self.assertTrue(campus._at(item["held_since"]) <= now)
        self._refusal_and_control(card, notice, members, owed, ahead, PHONE)
