"""Door 4720's drive of U-CU's story (the window's end) through the
product's own routes and the worker's beat, on RideBackWindowsEnd's campus
(fictional, 555-01xx). A lapsed ask is a fixture row born past its window,
as C1's is (no clock override). Scratch only. Run from the tree root:
  env -C <wt> SPINE_TEST_WORKER=4720 PYTHONPATH=<wt> python3 -B <this>"""
import json
import sys
import unittest

import packages.spine.tests.test_verification as tv


def show(label, value):
    if not isinstance(value, str):
        value = json.dumps(value, default=str)
    print(f"--- {label}\n{value[:1400]}", flush=True)


def qrow(self, card):
    q = self.client.get("/api/console/queue").json()
    return [{k: r[k] for k in ("base", "resolve", "protect", "stale_pending")}
            for r in q["rows"] if r["card_id"] == card], q.get("total")


class StoryCU(tv.RideBackWindowsEnd):
    def test_story(self):
        [c] = self._walk("c1")
        card = c["card"]
        ask = self._silent(c)
        show("1. a sent ask born past its window (fixture); ask", [(a["state"], a["window_ends_at"]) for a in self._asks(card)])
        out = self._beat()
        show("2. beat, no adapter: lifecycle", out["lifecycle"])
        self._sign_in()
        show("2. holds read (ride_back, unserved, open_tasks)", {k: self._holds(card)[k] for k in ("ride_back", "unserved", "open_tasks")})
        show("2. queue row", qrow(self, card))
        r = self._attest(card)
        show("2. attest", (r.status_code, r.json()))
        self._sign_in()
        r = self._approve(card)
        show("2. approve", (r.status_code, r.json()))
        [a] = self._asks(card)
        g = self.client.get(f"/n/{a['page_token']}")
        show("2. the reporter's old link, GET", (g.status_code, g.text))
        self._answer_clocks([card])
        out = self._beat(proof=True)
        show("3. proof beat: terminal", out["terminal"])
        show("3. tuple", self._tuple(card))
        show("3. staged verification.unobtainable", self._unobtainable(card))
        self._sign_in()
        h = self._holds(card)
        show("4. holds read after the close", h)
        show("4. queue row after the close", qrow(self, card))
        led = self.client.get(f"/api/console/cards/{card}/ledger").json()
        show("4. ledger tail", [(e["literal"], e["actor_type"], e["actor_ref"], e["payload_keys"]) for e in led["entries"][-3:]])
        r = self._attest(card)
        show("4. attest after the close", (r.status_code, r.json()))
        self._sign_in()
        r = self._approve(card)
        show("4. approve after the close", (r.status_code, r.json()))
        r = self.client.get(f"/api/reports/{c['report']}")
        show("4. the reporter's own report read", (r.status_code, r.text))

    def test_story_guard(self):
        """A lapsed card whose escalation clock is open: held at guard, and
        the named human's answer is the lever."""
        [c] = self._walk("c2")
        card = c["card"]
        self._silent(c)
        self._beat()
        self._q("INSERT INTO spine.escalation_tasks (tenant_id, card_id, kind) "
                "VALUES (%s, %s, 'ride_back_negatives')", tv.T, card)
        self._q("UPDATE spine.cards SET stale_pending = true WHERE tenant_id = %s "
                "AND card_id = %s", tv.T, card)
        out = self._beat(proof=True)
        show("5. lapsed card with an open task: terminal.held for it",
             [x for x in out["terminal"]["held"] if x["card_id"] == card])
        show("5. tuple", self._tuple(card))
        self._sign_in()
        [task] = [t["task_id"] for t in self.client.get("/api/console/stale").json()["tasks"] if t["card_id"] == card]
        r = self.client.post(f"/api/console/stale/{task}/resolve", json={"reason": "the facilities lead answered the clock"})
        show("5. the named human answers the task", r.status_code)
        out = self._beat(proof=True)
        show("5. next proof beat: terminal (closed?)", {k: v for k, v in out["terminal"].items() if k != "held"})
        show("5. tuple", self._tuple(card))


if __name__ == "__main__":
    res = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(
        [StoryCU("test_story"), StoryCU("test_story_guard")]))
    sys.exit(0 if res.wasSuccessful() else 1)
