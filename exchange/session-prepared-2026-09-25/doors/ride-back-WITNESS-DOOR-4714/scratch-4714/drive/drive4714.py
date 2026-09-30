"""Door 4714's scratch driver: drives, on the PRODUCT TIP (no ride-back
product), the fixture states the maker's witnesses build, with the
witnesses' own SQL, on worker 4714's own container. Read-only toward every
tree; writes only its own test database. Not a test of the product."""
import json
import sys
import traceback

WT = sys.argv.pop(1)
sys.path.insert(0, WT)
import unittest  # noqa: E402

from packages.spine.tests.test_verification import T, RideBack  # noqa: E402


def say(*a):
    print("DRIVE", *a, flush=True)


class Drive(RideBack):
    def _try(self, name, fn):
        try:
            v = fn()
            say(name, "OK", v if v is not None else "")
            return v
        except Exception as exc:  # noqa: BLE001
            say(name, "RAISED", type(exc).__name__, str(exc).splitlines()[0][:160])
            traceback.print_exc()
            return exc

    def test_drive(self):
        from packages.spine.route.apply import commit_action
        R, CTRL, ENG, A, K, NF, U, LED = self._walk(
            "reopened", "no", "escalate", "at", "tok", "reask",
            self.UNMATCHED, "e1")
        say("walked", [self._tuple(c["card"]) for c in (R, CTRL, ENG, A, K, NF, U, LED)])

        # ── 1. N5's fixture, verbatim, and 0126's deferred trigger ──────────
        card = CTRL["card"]
        def lone_slot():
            [(owed,)] = self._q("SELECT coalesce(max(audience_idx), -1) + 1 FROM spine.audiences WHERE tenant_id = %s AND card_id = %s", T, card)
            with self.conn.transaction():
                self._q("INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) VALUES (%s, %s, %s)", T, card, owed)
        self._try("N5-negative-control(slot alone on protect_complete)", lone_slot)
        say("N5-negative-control after", self._tuple(card), self._q("SELECT audience_idx, status FROM spine.audiences WHERE tenant_id=%s AND card_id=%s ORDER BY 1", T, card))

        card = R["card"]
        def n5():
            [(owed,)] = self._q("SELECT coalesce(max(audience_idx), -1) + 1 "
                                "FROM spine.audiences WHERE tenant_id = %s AND "
                                "card_id = %s", T, card)
            with self.conn.transaction():
                self._q("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s, %s, %s)", T, card, owed)
                self._q("UPDATE spine.cards SET protect = 'guiding' "
                        "WHERE tenant_id = %s AND card_id = %s", T, card)
            return owed
        self._try("N5-fixture", n5)
        say("N5 tuple", self._tuple(card))
        fx = self._q("SELECT audience_idx, status, discharge_reason, discharged_by FROM spine.audiences WHERE tenant_id=%s AND card_id=%s ORDER BY 1", T, card)
        say("N5 audiences", fx)
        # the store's own engine performing the model's audience_added
        card2 = ENG["card"]
        self._try("engine audience_added", lambda: commit_action(self.conn, T, card2, "audience_added", None, rides="impact.assessed"))
        say("engine tuple", self._tuple(card2))
        en = self._q("SELECT audience_idx, status, discharge_reason, discharged_by FROM spine.audiences WHERE tenant_id=%s AND card_id=%s ORDER BY 1", T, card2)
        say("engine audiences", en)
        say("rows equal (tuple, audiences)", (self._tuple(card), fx) == (self._tuple(card2), en))
        say("engine staged anything new?", [l for l, _p in self._staged(card2)][-3:])
        # beats after the fixture state: every later walk asserts errors == {}
        out = self._beat(); say("beat(no adapter) errors", out["errors"], "handoff", out.get("emergency_handoff", {}).get("discovered"))
        out = self._beat(self._wire()); say("beat(wire) errors", out["errors"])

        # ── 2. W-AT's escalation fixture, and N3's surfaces on it ───────────
        a = A["card"]
        self._q("INSERT INTO spine.escalation_tasks (tenant_id, card_id, "
                "kind) VALUES (%s, %s, 'ride_back_negatives')", T, a)
        self._q("UPDATE spine.cards SET stale_pending = true "
                "WHERE tenant_id = %s AND card_id = %s", T, a)
        [(task,)] = self._q("SELECT task_id::text FROM spine.escalation_tasks WHERE tenant_id=%s AND card_id=%s AND kind='ride_back_negatives' AND resolved_at IS NULL", T, a)
        say("W-AT fixture task", task, "stale_pending", self._q("SELECT stale_pending FROM spine.cards WHERE tenant_id=%s AND card_id=%s", T, a))
        self._sign_in()
        lane = self.client.get("/api/console/stale").json()["tasks"]
        say("stale lane row", [(t["card_id"] == a, t["kind"]) for t in lane if t["task_id"] == task], "keys", sorted(lane[0]) if lane else None)
        holds = self._holds(a)
        say("holds keys", sorted(holds), "open_tasks", [(t.get("task_id") == task, t.get("kind")) for t in holds.get("open_tasks", [])])
        self._q("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s) ON CONFLICT (tenant_id) DO NOTHING",
                T, self.ONCALL)
        out = self._beat(window_at=lambda _now: "after_hours")
        say("after-hours beat errors", out["errors"], "page", out.get("page"))
        say("page row for task", self._q("SELECT card_id::text, contact_ref FROM spine.pages "
                    "WHERE tenant_id = %s AND subject_kind = "
                    "'escalation_task' AND subject_id = %s", T, task) == [(a, self.ONCALL)])
        self._sign_in()
        r = self.client.post(f"/api/console/stale/{task}/resolve", json={
            "reason": "the facilities lead walked the entrance with the "
                      "reporter's report in hand"})
        say("resolve", r.status_code, "stale_pending", self._q("SELECT stale_pending FROM spine.cards WHERE tenant_id=%s AND card_id=%s", T, a))

        # ── 3. W-TOK's resolve fixture ─────────────────────────────────────
        k = K["card"]
        self._try("W-TOK resolve->in_progress", lambda: self._q("UPDATE spine.cards SET resolve = 'in_progress' WHERE tenant_id = %s AND card_id = %s", T, k))
        say("W-TOK mid", self._tuple(k))
        self._try("W-TOK resolve->work_done", lambda: self._q("UPDATE spine.cards SET resolve = 'work_done' WHERE tenant_id = %s AND card_id = %s", T, k))
        say("W-TOK after", self._tuple(k))

        # ── 4. the next fix by the product's own road, on a card reopened by
        # the same fixture write a NO's edge performs on the row ───────────
        nf = NF["card"]
        self._q("UPDATE spine.cards SET resolve = 'in_progress' WHERE tenant_id = %s AND card_id = %s", T, nf)
        say("work orders before", self._q("SELECT state FROM spine.work_orders WHERE tenant_id=%s AND card_id=%s ORDER BY created_at", T, nf))
        self._try("_next_fix", lambda: self._next_fix(nf))
        say("work orders after", self._q("SELECT state FROM spine.work_orders WHERE tenant_id=%s AND card_id=%s ORDER BY created_at", T, nf), "tuple", self._tuple(nf))

        # ── 5. W-WHO's ruling-137 row ──────────────────────────────────────
        u = U["card"]
        say("W-WHO provenance", self._q("SELECT provenance->>'endpoint_matched' FROM spine.reports WHERE tenant_id = %s AND card_id = %s", T, u))
        from datetime import timedelta
        self._try("W-WHO roster write", lambda: self._q("INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s, %s, 'sms', %s, 'sis.contacts', %s, %s)", T,
                self.SLOTS[self.UNMATCHED][2], U["phone"],
                self.STORY - timedelta(hours=1), self.STORY))
        from packages.spine.notify.send import _signed_audience
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_count, harm_correction, inclusion_traces FROM spine.impact_snapshots WHERE tenant_id=%s AND card_id=%s ORDER BY created_at", (T, u))
            snaps = cur.fetchall()
            ordinary = [s for s in snaps if not s[1]]
            traces = ordinary[-1][2]
            traces = json.loads(traces) if isinstance(traces, str) else traces
            signed, members, withdrawn = _signed_audience(cur, tenant_id=T, traces=traces)
            cur.execute("SELECT count(*) FROM spine.member_contacts WHERE tenant_id=%s AND member_ref = ANY(%s) AND channel='sms' AND superseded_at IS NULL AND NOT opted_out AND endpoint=%s", (T, members, U["phone"]))
            live = cur.fetchone()[0]
        say("W-WHO term10 inputs: newest ordinary recipient_count", ordinary[-1][0], "members", members, "live sms == reporter_ref", live,
            "reporter_ref == phone", self._q("SELECT reporter_ref = %s, source_channel, shield_level FROM spine.reports WHERE tenant_id=%s AND card_id=%s", U["phone"], T, u))

        # ── 6. N1's ledger read shape ──────────────────────────────────────
        self._sign_in()
        r = self.client.get(f"/api/console/cards/{LED['card']}/ledger")
        body = r.json()
        say("ledger", r.status_code, "keys", sorted(body) if isinstance(body, dict) else type(body).__name__,
            "entry keys", sorted(body["entries"][0]) if isinstance(body, dict) and body.get("entries") else None)

        # ── 7. a fresh walk after all of the above (every beat errors == {})
        self._try("walk after fixtures", lambda: len(self._walk("words")))
        # ── 8. informational: a proof beat over the campus holding N5's
        # fixture-built state (C4 of the window's-end unit builds it too)
        out = self._beat(self._wire(), proof=True)
        say("proof beat errors", out["errors"], "terminal", json.dumps(out.get("terminal"), default=str)[:700])


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0], "Drive.test_drive"], verbosity=2)
