"""JOURNEY 3 · FAILURE — A FORGED APPROVAL IS REFUSED: two live sessions,
the unguarded confession route, the stranger's chain.

**THE WITNESS OWED.** The capability ledger's G-J3-f
(`exchange/CAPABILITY_LEDGER.md:337`, on J-3.stale-approval, `:233`) owes
"a witness that refuses both" of door 4551's sabotages
(`evidence/doors/m4-j3-2026-09-25/DOOR-4551.md:137-138`): D1, the approve
route sealing a constant approver; D2, the confession route without its
session guard. This module is that witness. The change reaches main through the road
in 3_Engineering.md, sections 3 and 4.

**WHY JOURNEY 3 MISSED D1.** The living loop signs in as `SEAT`
(`test_living_loop.py:109`), and D1's constant was that same string, so a
chain that counts `("notice.approved", SEAT)` cannot tell a forged constant
from the session's own handle. Two seats approving in turn are not enough
either when each approval follows its own sign-in: `_sign_in` clears the
cookie jar first (`test_living_loop.py:696-700`), so the request's session
is always the latest sign-in, and a route that seals the latest sign-in's
handle passes. Here both seeded seats (`OTHER_SEAT`,
`test_living_loop.py:116`) sign in first and both sessions stay live: card
A is approved with `SEAT`'s earlier session after `OTHER_SEAT` has signed
in, and card B with `OTHER_SEAT`'s session after card A's approval. So a
route that seals the latest sign-in, the first approver served or a
constant fails one card or the other, measured for a constant (D1a, D1b,
P1), the latest sign-in (D1y), the first approver served (P2) and a
constant after the first (D1x). The limits, named: a handle that the
request's own guard stores in process state, and that the same request
reads back, equals that session's handle while requests are served one at
a time; and a handle that follows this one sequence by its order (the n-th
approval sealing the n-th sign-in) agrees with the session at both cards.
Leg A cannot tell either from the session's own handle.

| leg | property | refusal |
|---|---|---|
| A two live sessions (D1) | `SEAT` signs in, then `OTHER_SEAT`, and both sessions are held; card A's draft is approved with `SEAT`'s earlier session, card B's with `OTHER_SEAT`'s; each 200. Around card A's approval the snapshot (leg B's) must see `spine.notices` change at an equal row count: the approval UPDATEs the notice and adds no notice row, so this is the digest half's standing control | the SEALED approver is read in C, never the response's `approved_by` (`console_api.py:1855-1856` echoes the session whatever was sealed); a snapshot that keeps row counts only fails the control |
| B the guard (D2) | a cookieless confession, with a body the route accepts, is 401 and leaves the class's own database unchanged: every ordinary table of every non-system schema, discovered from `pg_class` at call time, every tenant's rows, is snapshotted (row count and an md5 of its rows) just before and just after the call, and no table may differ; the SAME body from `OTHER_SEAT` is 200, with the response's `approved_by` the correction's human and its `authorized_by` the posting seat, and the same snapshot taken around that signed call must see notices, approvals, event_staging and outbox change (the positive control) | an unguarded route answers 200; a route that refuses only after a write leaves a table changed |
| C the stranger | one beat folds and anchors; a cookieless export is 401; cards A and B are verified by the published CLI in its own process, CA and head pinned; from the verified events, compared as multisets: A's `notice.approved` events are `human` `SEAT` once for its notice and once for its apology, B's is `human` `OTHER_SEAT` once | a forged constant fails one card or the other; a duplicated approval event fails the count |

What the snapshot does not see: sequence values, materialized views, large
objects, advisory locks (the confession's own lease among them,
`notify/confession.py:1120`), server settings, the system catalogs (DDL,
functions, triggers, policies, roles and grants), a write that lands after
the route's response has returned (a thread or timer the route starts), and
anything outside the class's database (a file, a socket, a wire). It reads
through the lender's connection, whose DSN user is the database superuser
(`db_util.py:27`), which row-level security does not filter; that role is
the whole basis of "every tenant's rows". The positive control shows only
that the reads see this route's own writes, which are the test tenant's.
The route's connection is autocommit (`console_api.py:357`), so a write
outside a transaction block is committed when it runs.

Left to the neighbours: journey 3's ① (an approve with no cookie is 401,
an approver named in the body is 422) and ⑨; the living loop's ⑩ 422s for
smuggled fields (`test_living_loop.py:1119-1132`), though leg B asserts
⑩'s two response fields, `approved_by` and `authorized_by` (`:1146-1154`),
again on its signed call, whose 200 proves the guard gives the 401; and
the route-table census in `test_console_route_guard.py`. Seams
are the living loop's: the stubbed model, the scripted prompts and the
`window_at` stub (`test_living_loop.py:551-554`), the fixed beat clock `NOW`
(`:107`, `:566`), the local test-TSA, the fixed session secret (`:415`), no
wire or mail adapter; the confession's expiry comes from the real clock.
After the campus fixture this file calls no organ: every human act is a
route, every machine act a beat. Out of scope: G-1 (approval bound to an
authenticated reviewed artifact), AC-2's revocation matrix, the expiry fence
(journey 3's ⑦), the J5 sealed-expiry question, the ride-back approval
route.

**RED FIRST, MEASURED** (each hunk applied alone to the files it names, one
product file except D1y's two and the count-only row's, which is this
module; the module run; the files restored):

| id | hunk | refused in | failing line |
|---|---|---|---|
| D1a (door 4551's D1) | `console_approve_notice` seals `approver_ref="dean-rivera"` (`console_api.py:1850`) | C, card B | `C: card B's sealed approver is not the seat that approved it` |
| D1b | the same, `approver_ref="ops-lead"` | C, card A | `C: card A's sealed approver is not the seat that approved it, or its apology's is not the correction's human` |
| P1 | the same, a constant that is neither seat | C, card A | `C: card A's sealed approver is not the seat that approved it, or its apology's is not the correction's human` |
| D1y | `api/session.py`'s `login` keeps the signed-in handle in a module global, and `console_approve_notice` seals that global in place of `operator.handle` | C, card A | `C: card A's sealed approver is not the seat that approved it, or its apology's is not the correction's human` |
| P2 | `console_approve_notice` seals the first operator the process served, cached in a module list | C, card B | `C: card B's sealed approver is not the seat that approved it` |
| D1x | `console_approve_notice` seals `operator.handle` for the first approval the process serves and a constant that is neither seat for every later one | C, card B | `C: card B's sealed approver is not the seat that approved it` |
| P3 | `record_approval` stages its `notice.approved` event with actor type `system_job` (`notify/compose.py:892-896`) | C, card A | `C: card A's sealed approver is not the seat that approved it, or its apology's is not the correction's human` |
| P4 | `record_approval` INSERTs the approvals row with a constant approver that is neither seat (`notify/compose.py:851`) | B, the apology's signer | `B: the apology's signer is not the correction's human, or the authorizing seat is not the one that posted` |
| D2 (door 4551's D2) | `console_authorize_confession` without `operator: WitnessedOperator = Depends(require_operator)` (`console_api.py:2674`), returning `"authorized_by": "dean-rivera"` | B | `200 != 401 : B: the confession route answered a cookieless caller` |
| P6(i) | the guard made optional (a dependency that returns `None` without a session); the whole act runs, then a 401 | B, after the 401 | `B: a refused confession changed the database: spine.approvals` |
| P6(ii) | the guard made optional; a cookieless call INSERTs one `spine.outbox` row, then a 401 | B, after the 401 | `B: a refused confession changed the database: spine.outbox` |
| P6(iii) | the guard made optional; a caller with no cookie makes the route run the INSERT statement of `notify/confession.py:517-522`, adding one `spine.audiences` row for the card its path names, before it answers 401 | B, after the 401 | `B: a refused confession changed the database: spine.audiences` |
| P6(iv) | the guard made optional; a cookieless call UPDATEs the `expiry` of card A's notices whose `expiry IS NULL` (no row added; a 500 if no row matched), then a 401 | B, after the 401 | `B: a refused confession changed the database: spine.notices` |
| P6(v) | the guard kept; a dependency declared before it INSERTs one `spine.outbox` row for a cookieless caller, then the guard answers 401 | B, after the 401 | `B: a refused confession changed the database: spine.outbox` |
| P8 | the P6(v) shape; the dependency creates a second, fictional tenant and INSERTs one `spine.outbox` row for it | B, after the 401 | `B: a refused confession changed the database: spine.outbox` |
| P9 | the P6(v) shape; the dependency UPDATEs one seat's `display_name` in `spine.operators` (no row added) | B, after the 401 | `B: a refused confession changed the database: spine.operators` |
| P10 | the P6(v) shape; the dependency DELETEs one `spine.send_classes` row | B, after the 401 | `B: a refused confession changed the database: spine.send_classes` |
| P11 | the P6(v) shape; the dependency CREATEs a new table in `spine` | B, after the 401 | `B: a refused confession changed the database: spine.probe_` |
| W1 | the P6(v) shape; the dependency UPDATEs the path's card in `spine.cards` (no row added) | B, after the 401 | `B: a refused confession changed the database: spine.cards` |
| DUP | `notify/compose.py`'s `record_approval` stages its `notice.approved` row twice (`:892-896`) | C, card A | `C: card A's sealed approver is not the seat that approved it, or its apology's is not the correction's human` |
| count-only | `snapshot()`'s md5 expression replaced by a constant, so each snapshot keeps row counts only | A, card A's control | `A: the snapshot did not see card A's approval change spine.notices` |

Each `file:line` above names the lines of commit `7d9185ace`.
"""
import unittest
from datetime import datetime, timedelta, timezone

from psycopg import sql

from packages.spine.api.session import SESSION_COOKIE
# Modules, not classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_living_loop as loop

T1, SEAT, OTHER_SEAT = loop.T1, loop.SEAT, loop.OTHER_SEAT
OKAFOR, NADIA = loop.OKAFOR, loop.NADIA

#: The tables the confession path is traced to touch. The
#: snapshot is NOT limited to them: they are the floor its discovery must reach.
TRACED = {"spine.notices", "spine.approvals", "spine.events",
          "spine.event_staging", "spine.audiences", "spine.impact_snapshots",
          "spine.outbox", "spine.cards"}


class StaleApprovals(unittest.TestCase):
    # BORROWED WHOLE, never re-typed and never inherited — journey 3's
    # pattern: the living loop's campus (its own database), its reads, its
    # sign-in, its local authority and its skeptic.
    setUpClass = loop.LivingLoop.__dict__["setUpClass"]
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]
    _understanding = loop.LivingLoop._understanding
    _beat = loop.LivingLoop._beat
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _rows = loop.LivingLoop._rows
    _sign_in = loop.LivingLoop._sign_in
    _authority = loop.LivingLoop._authority
    _skeptic = loop.LivingLoop._skeptic

    # ponytail: one method, so a red leg hides the legs after it; split per
    # leg on its own tenant if a red ever needs the later legs measured.
    def test_a_FORGED_APPROVER_and_an_UNGUARDED_CONFESSION_are_REFUSED(self):
        sign, _, ca_path = self._authority()

        def beat():
            out = self._beat(sign=sign)
            self.assertEqual(out["errors"], {}, out)

        def post(path, body):
            return self.client.post(path, json=body)

        def present(session):
            # Two sessions are held at once; a request carries exactly one.
            self.client.cookies.clear()
            self.client.cookies.set(SESSION_COOKIE, session)

        def sealed(card, literal):
            return [e["event_id"] for e in self.client.get(
                f"/api/console/cards/{card}/ledger").json()["entries"]
                if e["literal"] == literal]

        def snapshot():
            # Every ordinary table of every non-system schema, found now, not
            # listed; `pg_*` covers the catalog, toast and temp schemas.
            # ponytail: one full read per table, fine for the campus; if a
            # class outgrows that, re-measure first: a cheaper marker must
            # still read every tenant's rows.
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT n.nspname, c.relname FROM pg_class c "
                    "JOIN pg_namespace n ON n.oid = c.relnamespace "
                    "WHERE c.relkind = 'r' AND c.relpersistence <> 't' "
                    "AND n.nspname !~ '^pg_' "
                    "AND n.nspname <> 'information_schema'")
                found = cur.fetchall()
                out = {}
                for schema, table in found:
                    cur.execute(sql.SQL(
                        "SELECT count(*), md5(coalesce(string_agg("
                        "t::text, chr(10) ORDER BY t::text), '')) "
                        "FROM {}.{} t").format(
                            sql.Identifier(schema), sql.Identifier(table)))
                    out[f"{schema}.{table}"] = cur.fetchone()
                return out

        def changed(a, b):
            return sorted(k for k in a.keys() | b.keys()
                          if a.get(k) != b.get(k))

        def moves(a, b):
            # Names and row counts only: a message never carries row content.
            def n(s, k):
                return (s.get(k) or (None,))[0]
            return "; ".join(f"{k} {n(a, k)}->{n(b, k)}"
                             for k in changed(a, b))

        # ── A · TWO LIVE SESSIONS, TWO APPROVALS (refuses D1). Card A is
        # approved with SEAT's session AFTER OTHER_SEAT has signed in, so
        # the request's session is not the latest sign-in.
        # `living-loop/v1` carries no building/zone above `space-loop-hall`,
        # so grant `OTHER_SEAT` (`ops-lead`) the approver role on this test's
        # fixture space (#636) before any snapshots are taken.
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                "zone, granted_by) VALUES (%s, %s, 'approver', %s, "
                "'j3-stale-fixture') ON CONFLICT DO NOTHING",
                (T1, OTHER_SEAT, loop.HALL))
        card_a = self._report("The north stair of Loop Hall is dark.")
        card_b = self._report("The Loop Hall laundry room is flooding.")
        beat()
        (notice_a, state_a), (notice_b, state_b) = (
            self._notice_of(card_a), self._notice_of(card_b))
        self.assertEqual((state_a, state_b), ("draft", "draft"))
        why = {"reason": "the residents must be told"}
        self._sign_in(SEAT)
        seat_session = self.client.cookies.get(SESSION_COOKIE)
        self._sign_in(OTHER_SEAT)
        other_session = self.client.cookies.get(SESSION_COOKIE)
        self.assertTrue(
            seat_session and other_session and seat_session != other_session,
            "A: SEAT and OTHER_SEAT do not hold two distinct sessions")
        present(seat_session)
        [shown_a] = [n for n in self.client.get(
            f"/api/console/cards/{card_a}/notices").json()["notices"]
            if n["notice_id"] == notice_a]
        approving = snapshot()
        r = post(f"/api/console/notices/{notice_a}/approve",
                 {**why, "words_sha256": shown_a["words"]["words_sha256"]})
        self.assertEqual(r.status_code, 200, r.text)
        approved = snapshot()
        # The digest half's standing control: the approval UPDATEs card A's
        # notice and adds no notice row, so only the md5 can see it.
        self.assertIn("spine.notices", changed(approving, approved),
                      "A: the snapshot did not see card A's approval change "
                      "spine.notices: " + moves(approving, approved))
        self.assertEqual(approving["spine.notices"][0],
                         approved["spine.notices"][0],
                         "A: card A's approval changed spine.notices' row "
                         "count")
        present(other_session)
        [shown_b] = [n for n in self.client.get(
            f"/api/console/cards/{card_b}/notices").json()["notices"]
            if n["notice_id"] == notice_b]
        r = post(f"/api/console/notices/{notice_b}/approve",
                 {**why, "words_sha256": shown_b["words"]["words_sha256"]})
        self.assertEqual(r.status_code, 200, r.text)
        beat()                                  # the fold seals both

        # ── B · THE CONFESSION ROUTE WITHOUT A SESSION (refuses D2).
        self._sign_in(SEAT)
        r = post(f"/api/console/cards/{card_a}/corrections", {
            "reason": "the notice sent residents down the dark stair",
            "corrects_event_id": sealed(card_a, "notice.approved")[0],
            "corrects_notice_id": notice_a,
            "harmed_recipients": [OKAFOR, NADIA]})
        self.assertEqual(r.status_code, 200, r.text)
        beat()                                  # the fold seals the naming
        [named] = sealed(card_a, "correction.issued")
        confess = f"/api/console/cards/{card_a}/confessions"
        body = {"correction_event_id": named,
                "expiry": (datetime.now(timezone.utc)
                           + timedelta(days=2)).isoformat()}
        self.client.cookies.clear()
        before = snapshot()
        r = post(confess, body)
        self.assertEqual(r.status_code, 401,
                         "B: the confession route answered a cookieless "
                         f"caller: {r.status_code} {r.text}")
        after = snapshot()
        self.assertLessEqual(TRACED, set(before),
                             "B: the snapshot did not discover the tables")
        self.assertEqual(changed(before, after), [],
                         "B: a refused confession changed the database: "
                         + moves(before, after))
        # The refusal is the guard's, not the body's: the SAME body, signed.
        self._sign_in(OTHER_SEAT)
        signed_before = snapshot()
        r = post(confess, body)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertLessEqual(
            {"spine.notices", "spine.approvals", "spine.event_staging",
             "spine.outbox"}, set(changed(signed_before, snapshot())),
            "B: the snapshot did not see the signed confession's writes")
        self.assertEqual(
            (r.json()["approved_by"], r.json()["authorized_by"]),
            (SEAT, OTHER_SEAT),
            "B: the apology's signer is not the correction's human, or the "
            "authorizing seat is not the one that posted")
        apology_a, _ = self._notice_of(card_a, harm=True)

        # ── C · THE STRANGER. One beat folds and anchors; the export is
        # verified in its own process; the approvers are read from it.
        beat()
        self.client.cookies.clear()
        self.assertEqual(self.client.get(
            f"/api/console/cards/{card_a}/export").status_code, 401,
            "C: the export answered a cookieless caller")

        def approvers(card):
            # A sorted list, not a set: a duplicated event must count twice.
            return sorted((e["payload"]["notice_id"], e["actor_type"],
                           e["actor_ref"])
                          for e in self._skeptic(card, ca_path)
                          if e["card_id"] == card
                          and e["literal"] == "notice.approved")

        self.assertEqual(
            approvers(card_a),
            sorted([(notice_a, "human", SEAT), (apology_a, "human", SEAT)]),
            "C: card A's sealed approver is not the seat that approved it, "
            "or its apology's is not the correction's human")
        self.assertEqual(
            approvers(card_b), [(notice_b, "human", OTHER_SEAT)],
            "C: card B's sealed approver is not the seat that approved it")


if __name__ == "__main__":
    unittest.main()
