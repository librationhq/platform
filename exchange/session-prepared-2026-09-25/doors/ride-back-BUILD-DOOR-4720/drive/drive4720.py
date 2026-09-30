"""Door 4720's drive of the ride-back story through the product's own
routes and the worker's own beat, on the RideBack campus (fictional; its
numbers are 555-01xx). Prints what each reader shows. Scratch only; never
committed. Run from the tree root:
  env -C <wt> SPINE_TEST_WORKER=4720 python3 -B <this file>"""
import json
import sys
import unittest

import packages.spine.tests.test_verification as tv


def show(label, value):
    if not isinstance(value, str):
        value = json.dumps(value, default=str, indent=None)
    print(f"--- {label}\n{value[:1600]}", flush=True)


class Story(tv.RideBack):
    def test_story(self):
        [c] = self._walk("no")
        card, phone = c["card"], c["phone"]
        show("1. the report (texted) walked to work_done; the tuple",
             self._tuple(card))
        self._sign_in()
        q = self.client.get("/api/console/queue").json()
        rows = [r for r in q.get("rows", q.get("cards", [])) if
                r.get("card_id") == card] if isinstance(q, dict) else q
        show("2. queue row for the card", rows)
        show("2. holds read before any ask", self._holds(card))
        r = self._attest(card)
        show("2. operator tries to attest", (r.status_code, r.json()))
        self._sign_in()
        r = self._approve(card)
        show("3. operator approves the ask", (r.status_code, r.json()))
        show("3. holds read after approval", self._holds(card)["ride_back"])
        wire = self._wire()
        out = self._beat(wire)
        show("4. beat report (lifecycle, dispatch)",
             {"lifecycle": out["lifecycle"], "dispatch": out["dispatch"],
              "errors": out["errors"]})
        show("4. the text on the fake wire", [s for s in wire.sent
                                              if s[0] == phone])
        [ask] = self._asks(card)
        token = ask["page_token"]
        page = self.client.get(f"/n/{token}")
        show("5. the page, status and headers",
             (page.status_code, {h: page.headers.get(h) for h in
                                 ("content-type",) + tuple(self.HEADERS)}))
        show("5. the page's HTML, whole", page.text)
        read = self._page(page.text)
        show("5. the page as a person reads it (words in order)", read.words)
        show("5. buttons", read.buttons)
        others = page.text
        for f, _l in read.buttons:
            others = others.replace(f, "")
        show("5. token outside the three formactions?", token in others
             or token.replace("-", "") in others)
        r = self.client.post(f"/n/{token}/no")
        show("6. the reporter answers No: status", r.status_code)
        show("6. the thank-you, as read", self._page(r.text).words)
        show("6. tuple after the No", self._tuple(card))
        show("6. holds read after the No", self._holds(card))
        led = self.client.get(f"/api/console/cards/{card}/ledger").json()
        show("6. ledger entries (tail)", led["entries"][-4:]
             if isinstance(led, dict) and "entries" in led else led)
        out = self._beat()
        show("6. beat report after the No (lifecycle)", out["lifecycle"])
        r = self._attest(card)
        show("6. operator tries to attest after the No",
             (r.status_code, r.json()))
        self._sign_in()
        r = self._approve(card)
        show("6. operator tries to re-ask before the fix",
             (r.status_code, r.json()))
        q = self.client.get("/api/console/queue").json()
        rows = [r for r in q.get("rows", q.get("cards", [])) if
                r.get("card_id") == card] if isinstance(q, dict) else q
        show("6. queue row after the No", rows)
        r = self.client.get(f"/n/{token}")
        show("6. the spent link by GET", (r.status_code, r.text))
        r = self.client.get(f"/api/reports/{c['report']}")
        show("6. the reporter's own report read", (r.status_code, r.text))
        # ── the next fix: organ 9 drafts, a named human closes it `done`
        self._next_fix(card)
        show("7. tuple after the next fix", self._tuple(card))
        show("7. holds read after the next fix", self._holds(card))
        r = self._attest(card)
        show("7. operator tries to attest after the fix",
             (r.status_code, r.json()))
        self._sign_in()
        r = self._approve(card)
        show("8. the re-ask approved", (r.status_code, r.json()))
        wire = self._wire()
        out = self._beat(wire)
        show("8. the second text", [s for s in wire.sent if s[0] == phone])
        asks = self._asks(card)
        show("8. every ask on the card (state, answer, why)",
             [(a["state"], a["answer"], a["why"]) for a in asks])
        new = asks[-1]["page_token"]
        show("8. old token vs new token differ", new != token)
        r = self.client.post(f"/n/{new}/yes")
        show("9. the reporter answers Yes: status", r.status_code)
        show("9. tuple after the Yes", self._tuple(card))
        show("9. holds ride_back after the Yes", self._holds(card)["ride_back"])
        show("9. staged verification.* in order",
             [(lit, p.get("answer"), p.get("negatives"),
               p.get("_actor", {}).get("ref"))
              for lit, p in self._staged(card)
              if lit.startswith("verification.")])

    def test_zy_lapsed(self):
        """Approve and attest over a LAPSED newest ask (errata §1.5a step 4;
        unwitnessed in U-RP, door 4714 A7): both refused."""
        from datetime import timedelta
        [c] = self._walk("lapse")
        now = self._now()
        ask = self._fixture_ask(c, "sent", created_at=now - timedelta(hours=73),
                                window_ends_at=now - timedelta(minutes=1),
                                provider_ref="SM-fixture", wire="fake")
        out = self._beat()
        show("12. beat over a sent ask past its window (lifecycle)", out["lifecycle"])
        show("12. the ask after the beat", [(a["state"], a["why"]) for a in self._asks(c["card"])])
        self._sign_in()
        r = self._approve(c["card"])
        show("12. approve over a lapsed newest ask", (r.status_code, r.json()))
        r = self._attest(c["card"])
        show("12. attest over a lapsed newest ask", (r.status_code, r.json()))
        show("12. holds read over a lapsed ask", self._holds(c["card"])["ride_back"])

    def test_zz_probe(self):
        """After the story (same campus): the per-beat cost of the two
        ride-back calls, and the ask row's trigger, each refusal in a
        rolled-back transaction."""
        import time
        import psycopg
        from packages.spine import ride_back
        from packages.spine.tests import db_util
        n = self._q("SELECT count(*) FROM spine.ride_back_asks")[0][0]
        cards = self._q("SELECT count(*) FROM spine.cards WHERE base = 'active'")[0][0]
        for label, fn in (
                ("housekeep", lambda: ride_back.housekeep(
                    self.conn, tenant_id=tv.T)),
                ("send_due", lambda: ride_back.send_due(
                    self.conn, tenant_id=tv.T, adapter=self._wire(),
                    claimant="door-4720-probe", limit=10))):
            fn()
            t0 = time.perf_counter()
            for _ in range(20):
                out = fn()
            ms = (time.perf_counter() - t0) / 20 * 1000
            show(f"10. {label}: mean ms per call over 20 "
                 f"(asks on campus {n}, active cards {cards})",
                 (round(ms, 2), out))
        # 13. ruling 123's question: what the answer route gives a holder
        # of a member's ids (report, card, approval, ask ids as tokens).
        ref = self._refusal()
        ids = self._q(
            "SELECT a.report_id::text, a.card_id::text, a.approval_id::text, "
            "a.ask_id::text FROM spine.ride_back_asks a ORDER BY a.created_at "
            "LIMIT 1")[0]
        for label, i in zip(("report_id", "card_id", "approval_id", "ask_id"), ids):
            p = self.client.post(f"/n/{i}/no")
            show(f"13. POST /n/<{label}>/no equals the unknown-token bytes",
                 (p.status_code, p.content, dict(p.headers)) == ref)
        p = self.client.post("/n/not-a-uuid/no")
        g = self.client.get("/n/not-a-uuid")
        show("13. non-UUID token: POST and GET", ((p.status_code, p.text[:120]),
                                                   (g.status_code, g.text[:120])))
        show("13. the unknown-token reference", (ref[0], ref[1]))
        [(ask, token)] = self._q(
            "SELECT ask_id::text, page_token::text FROM spine.ride_back_asks "
            "ORDER BY created_at DESC LIMIT 1")
        probes = [
            ("DELETE one ask", "DELETE FROM spine.ride_back_asks WHERE ask_id = %s", (ask,)),
            ("UPDATE its page_token", "UPDATE spine.ride_back_asks SET page_token = gen_random_uuid() WHERE ask_id = %s", (ask,)),
            ("UPDATE answered -> sent", "UPDATE spine.ride_back_asks SET state = 'sent', answer = NULL WHERE ask_id = %s", (ask,)),
            ("UPDATE its answer yes -> no", "UPDATE spine.ride_back_asks SET answer = 'no' WHERE ask_id = %s", (ask,)),
            ("TRUNCATE the ask table", "TRUNCATE spine.ride_back_asks", ()),
            ("TRUNCATE reports CASCADE (reaches asks)", "TRUNCATE spine.reports CASCADE", ()),
        ]
        for label, sql, args in probes:
            with psycopg.connect(db_util.DSN) as c:
                try:
                    with c.cursor() as cur:
                        cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tv.T,))
                        cur.execute(sql, args)
                    verdict = "ADMITTED"
                except Exception as e:  # noqa: BLE001
                    verdict = f"REFUSED {type(e).__name__}: {str(e).splitlines()[0][:120]}"
                c.rollback()
            show(f"11. trigger probe: {label}", verdict)


if __name__ == "__main__":
    res = unittest.TextTestRunner(verbosity=2).run(
        unittest.TestSuite([Story("test_story"), Story("test_zy_lapsed"), Story("test_zz_probe")]))
    sys.exit(0 if res.wasSuccessful() else 1)
