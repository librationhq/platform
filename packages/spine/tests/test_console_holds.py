"""THE LAST MILE · arc 1 — THE LOOP CLOSES.

FOUNDER RULING (in council, 2026-08-29): **"close the loop before deploying
it."**

**THE FINDING THIS FILE EXISTS TO KEEP CURED.** `api/console_api.py` carried
it in its own words: *"No emergency card in this platform's history has ever
reached a terminal."* `statespec/model.py::terminals_unblocked` has FOUR
clauses and every one of them had a performer somewhere and a button nowhere:

  * the overlay hold — `triage/release.py::confirm_handoff`, a route since
    M5a, and NOTHING under `web/src` ever called it;
  * `obligations_met` — `protect.obligation_discharged`, ratified in 0002,
    given columns and a CHECK by 0003, and **performed by nothing at all**;
  * `live_notice` — `notify/lifecycle.py::resolve_notice`, written at D6,
    ZERO non-test callers, no route;
  * `stale_pending` — `escalation.py::resolve_stale_task`, a route since
    floor 4's engine, and NOTHING under `web/src` ever called it.

**WHAT IS HELD HERE:**

  1. the HOLDS read is GATED, names nothing to a cookieless caller, and
     reports all four clauses truthfully — including the two that are
     ONLY visible here (the overlay axis and the audience slots reach no
     other console read);
  2. THE DISCHARGE, the act that never existed: it seals
     `protect.obligation_discharged` and FOLDS CLEAN into the permanent
     chain as a HUMAN act naming the session's operator — staging is not
     the record, the CHAIN is (`test_overlay_release.py`'s law);
  3. a SECOND discharge refuses 409, and an audience a notice already
     SERVED is never re-spelled as one a human excused — §5.9's two
     endings are two different facts and the store refuses to blur them;
     **and, since 2026-08-30 (the door's F1), a discharge over a slot whose
     notice is still IN FLIGHT refuses too, in the store's own voice and
     naming the honest act.** `status='unserved'` conflates "nobody was
     ever told" with "a notice is standing to them right now", and the
     seal is permanent: the door drove `DISCHARGE over a LIVE, DISPATCHED
     notice -> 200` on the first cut of this arc;
  4. **resolving a notice ENDS ITS AUDIENCE TOO** — `model.py::_serve`,
     which the statespec has always declared and no writer performed.
     Without it, clearing hold 3 left hold 2 standing forever and the only
     way out would have been a false discharge over people a notice
     really reached;
  5. a body that tries to name the human → 422 with nothing written, and
     the guard is asserted STRUCTURALLY (a route that merely happens to
     401 today could be un-guarded by an edit no behavioural test sees);
  6. a missing id and a rival campus's id are ONE flat 404, held EQUAL —
     a gate narrows WHO may walk the id space, it does not make an
     enumeration oracle acceptable to whoever gets through;
  7. an UNSET tenant GUC REFUSES rather than reading the calm empty;
  8. **THE LOOP CLOSES** — the whole arc in one witness. An emergency card
     carrying all four holds is refused a terminal; each hold is released
     by a named human through its own door; and then, and only then, the
     card reaches `closed_not_campus`. Driven against the tree, this test
     is RED at HEAD~ on the discharge leg alone, because that door did not
     exist;
  9. **AND THE VACUITY, PINNED** — two of the four holds are ADVISORY: the
     store enforces the overlay (0003's I2) and the stale axis (0115) and
     enforces NEITHER the discharge law over `spine.audiences` (I1) nor
     terminals-clean over `spine.notices` (I5). Driven: a card carrying an
     unserved audience and a live notice reaches `closed_not_campus` with a
     200, and the holds read still reports both against the closed card.
     Disclosed, not fixed — the brief ruled it so, and the CHECKs are a
     migration with a ruling attached;
  10. **THE PROTECT AXIS MOVES (D-6, 2026-09-24)** — when the LAST owed
     audience ends through its console door (one discharged, one served by
     a resolve, no notice left in flight), the card's `protect` column reads
     `protect_complete`, and two last endings at the same moment still get
     there; a REJECTED draft ends only the draft, and the column still reads
     `guiding` over an audience still owed;
  11. **THE REMAINING LAWS (U11f, door 4450)** — a DISCHARGE that ends the
     last obligation completes the track itself; a RECALL that lands the last
     notice out of flight over ended obligations completes it too (every
     ending evaluates); and a serving end moves only an (active, guiding)
     card, never one routed-but-unestimated, in triage, or reopened;
  12. **THE REOPEN (U11g, door 4463 A1)** — §5.9's reopen row gets its
     performer and its door: a resolved card reopens in the session's name,
     keeping what 0003's I3 needs for the return, and the door refuses the
     family's four ways plus the store's own (a card outside the row's
     From-column), writing nothing.

**WHAT THIS FILE DELIBERATELY DOES NOT CLAIM, and the report says it
louder.** Releasing every hold on an `active` card still leaves it with no
act to fire: of the ~~five~~ **SIX** terminal-committing actions the
statespec declares, exactly ONE has a production caller
(`early_not_campus`). `late_not_campus`, `merge`, `close_unverified`,
`seal_proof` **and `reterminalize`** have none, and `resolved` is
~~unreachable BY CONSTRUCTION (0003's `resolved_requires_verified`)~~
**unreachable because nothing advances the axes it needs**.
**Stale, corrected 2026-09-30 (maker 4721, words only; doors 4720 and
4722): four of the six now have a production caller — `early_not_campus`
as above, and the terminal organ's (`worker.py::_terminal`) `seal_proof`
(U11e, 2026-09-24) and `reterminalize` (U11i, 2026-09-24), and, from
2026-09-30, `close_unverified` for a card at `work_done` whose newest
ride-back ask lapsed (U-CU). `late_not_campus` and `merge` still have none, and
`resolved` is reached: the terminal organ seals it over a verified
export.**

**BOTH CORRECTIONS ARE THE DOOR'S (F8, F9; 2026-08-30), old words kept
because HOW each slipped is the lesson.**

*The count.* Five is what a text census over the name
`terminals_unblocked` answers, and that census is what was run.
`reterminalize` carries the gate **INLINED** — `obligations_met(s) and not
live_notice(s) and not s.stale_pending and (s.prior_terminal not in
TERMINALS or s.overlay not in OVERLAY_LIVE)` — so it never spells the
function's name and a grep for the name cannot see it. Re-derived by
reading `statespec/model.py::actions` rather than grepping it: five call
`terminals_unblocked` (`early_not_campus`, `late_not_campus`, `merge`,
`seal_proof`, `close_unverified`) and `reterminalize` inlines it. Six. It
has no caller either, so the CONCLUSION survives; the count did not.

*The mechanism.* 0003's CHECK reads `base NOT IN
('resolved_pending_proof','resolved') OR (resolve = 'verified_resolved'
AND protect = 'protect_complete')` — which makes `resolved`
**CONDITIONALLY** reachable, not unreachable. What actually makes it
unreachable is that **~~no production writer ever advances `cards.resolve` or
`cards.protect`~~ ~~no production writer advances `cards.protect`~~ (struck
2026-09-24, D-6 — see the paragraph below), and ~~exactly
ONE advances `cards.resolve`, by exactly ONE edge~~ **two advance
`cards.resolve`, by two edges** (amended 2026-09-01, the
G-18 ③ arc, per this header's own F8/F9 convention — old words kept:
`assign/store.py::acknowledge` fires `resolve_ack`, `owner_assigned →
acknowledged`, through `commit_action`'s one-axis `expect_resolve=`;
~~`resolve_start`, `resolve_work_done` and `resolve_verified` still have no
caller~~ **re-amended 2026-09-02, arc 2: `resolve_start` (`acknowledged →
in_progress`) is fired by `workorder/store.py::record_poll` on a recorded
foreign `in_progress`, and by `acknowledge` when that status came first;
~~`resolve_work_done` and `resolve_verified` still have no caller~~
re-amended the same day, arc 3: `resolve_work_done` (`in_progress →
work_done`) is fired by `record_poll` on a recorded foreign `closed`, and
by `acknowledge` when their close came first (arc 3b, the same day);
~~`resolve_verified` still has no caller~~ re-amended the same day, arc
4a: `resolve_verified` (`work_done → verified_resolved`) is fired by
`verification.py::attest_verification`, a named operator's attestation
— §5.4's floor class — through the same one-axis `expect_resolve=`**, so
~~the CONCLUSION survives on the PROTECT leg alone — `resolved` stays
unreachable because nothing advances `cards.protect`~~ (struck 2026-09-24,
D-6)): the
~~only two writers of those columns~~ **writers of those columns — still
those two** (`route/apply.py::commit_action` and `walk.py`) both write
`after.resolve.value` / `after.protect.value` recomputed from
`CardState(base=…)` with every other axis at its DEFAULT ~~, so they can only
ever write `none`/`none` unless an action's own effect moves them — and the
actions whose effects do have no callers~~ **(the resolve edge above adds
the caller-ASSERTED resolve to that fiction, CAS-checked, nothing read), so
past ~~`acknowledged`~~ ~~`work_done`~~ **`verified_resolved`** they can
still only write what a
caller-less effect would**. The CHECK is the THIRD line of
defence, and crediting it was crediting the wrong layer, which is the exact
mistake `console_api.py` and `triage/ratify.py` each already have a
struck-through paragraph about.

**Re-amended 2026-09-24, D-6 (U11d), by this header's own convention —
`cards.protect` MOVES now.** `notify/draft.py::assess_and_draft` advances
`impact_assessing → impact_estimated → guiding` by the statespec's own
`impact_estimated_{k}aud` and `guide` effects, a compare-and-swap riding the
assessment's already-staged `impact.assessed`; `notify/lifecycle.py::
complete_protect` commits `protect_complete` under THE PROTECT-DISCHARGE
LAW, the clauses read from the real `spine.audiences` / `spine.notices` rows
inside its compare-and-swap, and `_end_notice` runs it ~~whenever a notice's
honest end serves an audience~~ **after EVERY notice ending, and
`protect.py::discharge_audience` after every discharge (U11f, leg 11)** (leg
10). Those are two writers of `cards.protect` besides the two named above,
whose "still those two" now holds of `cards.resolve` alone. **A third since
U11f: `notify/confession.py::compose_and_approve_confession` reopens a
completed track to `guiding` as it seats the confession's owed slot (the
statespec's ~~`impact_expanded`~~ `audience_added`, renamed 2026-09-24 by
U11f-b, which seals no word of its own and rides the mint's
`impact.assessed`; a presumed ruling, SR-7).** So both tracks
can now reach what 0003's CHECK asks, and `resolved` stays unreachable for
a narrower reason: no production caller commits `resolve_pending_proof` or
`seal_proof`. **Stale, corrected 2026-09-30 (maker 4721, words only): the
terminal organ (`worker.py::_terminal`, U11e) commits both, over an export
verified against the pinned authority, and `resolved` is reached; since
2026-09-30 it also commits `close_unverified` for a card at `work_done`
whose newest ride-back ask lapsed (U-CU).**

Leg 8 therefore closes the loop for a TRIAGE-stage card — which is exactly
the card the finding named — and the rest is the founder's ruling, not this
arc's build.

The campus is this file's OWN (`…fa`, unclaimed across `packages/spine/tests`
when this was written — grep the family before borrowing it), its rival
`…fb`, its seat minted 0092's way (bcrypt via pgcrypto, never a plaintext
column).
"""
import inspect
import os
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api.console_api import (  # noqa: E402
    DischargeIn, ReopenIn, ResolveNoticeIn, console_card_holds,
    console_discharge_audience, console_reopen_for_correction,
    console_resolve_notice)
from packages.spine.api.session import require_operator  # noqa: E402
from packages.spine.console.holds import read_holds  # noqa: E402
from packages.spine.statespec.model import NOTICE_IN_FLIGHT  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

TENANT = "00000000-0000-4000-8000-0000000000fa"
RIVAL = "00000000-0000-4000-8000-0000000000fb"
HANDLE = "dean-rivera"
#: The seeded sandbox password (migration 0092, documented there in the open).
PW = "meridian-sandbox"
DISCHARGE = "protect.obligation_discharged"


class Holds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = TENANT
        # A FIXED signing secret (the test_console_approve.py protocol) —
        # unset, session.py signs with an ephemeral per-process key.
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'last-mile','Last Mile College',true)",
                (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s,%s,'Dean Rivera',"
                "crypt(%s,gen_salt('bf')))", (TENANT, HANDLE, PW))
        cls.rival = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.rival.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'last-mile-rival','Last Mile Rival "
                "College',true)", (RIVAL,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (RIVAL,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        cls.rival.close()

    # ── fixtures ─────────────────────────────────────────────────────────
    def _card(self, *, conn=None, tenant=TENANT, base="triaged",
              overlay="none", stale=False, protect="none", resolve="none"):
        with (conn or self.conn).cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, overlay, "
                "stale_pending, protect, resolve) VALUES (%s,%s,%s,%s,%s,%s) "
                "RETURNING card_id",
                (tenant, base, overlay, stale, protect, resolve))
            return str(cur.fetchone()[0])

    def _protect(self, card_id):
        """The moved axis itself — `spine.cards.protect`, which the holds
        read does not carry (its four clauses are facts, never a verdict)."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT protect FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (TENANT, card_id))
            return cur.fetchone()[0]

    def _audience(self, card_id, idx=0, *, conn=None, tenant=TENANT):
        with (conn or self.conn).cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, "
                "audience_idx) VALUES (%s,%s,%s)", (tenant, card_id, idx))
        return idx

    def _live_notice(self, card_id, idx=0, *, conn=None, tenant=TENANT,
                     state="notice_active"):
        """One notice IN FLIGHT, `notice_active` by default — the state the
        triad's own CHECKs demand a full triad for:
        `approval_before_flight` (0004) needs the approval,
        `expiry_in_flight` (0006) needs the clock. Built rather than faked,
        because a fixture that dodged either CHECK would be witnessing a row
        the store cannot hold.

        `state=` takes any of `NOTICE_IN_FLIGHT`'s three (the F1 witness
        drives all of them); the triad is built for every one of them, so
        no in-flight state is witnessed on a row the store would refuse."""
        c = conn or self.conn
        with c.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s,%s,%s,'the wing is dark','\\x00'::bytea,"
                "'{}'::jsonb) RETURNING approval_id",
                (tenant, card_id, HANDLE))
            approval = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, "
                "audience_idx, state, owner_ref, approval_id, expiry) "
                "VALUES (%s,%s,%s,%s,'facilities-day',%s,"
                "now() + interval '2 days') RETURNING notice_id",
                (tenant, card_id, idx, state, approval))
            return str(cur.fetchone()[0])

    def _task(self, card_id, *, kind="waiting_card", conn=None,
              tenant=TENANT):
        """One OPEN escalation, and the card's axis with it — `_open`'s own
        pair (`escalation.py`): the task and `stale_pending` move together
        or floor 4's wall is not the wall it claims to be."""
        c = conn or self.conn
        with c.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.escalation_tasks (tenant_id, card_id, "
                "kind) VALUES (%s,%s,%s) RETURNING task_id",
                (tenant, card_id, kind))
            task = str(cur.fetchone()[0])
            cur.execute("UPDATE spine.cards SET stale_pending = true WHERE "
                        "tenant_id = %s AND card_id = %s", (tenant, card_id))
            return task

    def _sign_in(self):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": HANDLE, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _holds(self, card_id):
        r = self.client.get(f"/api/console/cards/{card_id}/holds")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _audience_row(self, card_id, idx=0):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT status, discharge_reason, discharged_by FROM "
                "spine.audiences WHERE tenant_id = %s AND card_id = %s "
                "AND audience_idx = %s", (TENANT, card_id, idx))
            return cur.fetchone()

    def _sealed(self, card_id, literal):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT actor_type, actor_ref, payload FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = %s",
                (TENANT, card_id, literal))
            return cur.fetchall()

    def _staged(self, card_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s",
                        (TENANT, card_id))
            return [r[0] for r in cur.fetchall()]

    def _fold_clean(self):
        fold_staging(self.conn, tenant_id=TENANT)
        with self.conn.cursor() as cur:
            cur.execute("SELECT reason FROM spine.staging_quarantine WHERE "
                        "tenant_id = %s", (TENANT,))
            self.assertEqual(
                cur.fetchall(), [],
                "a seal this arc staged QUARANTINED at the fold — the act "
                "answered 200 and the permanent chain kept no record of it, "
                "which is the M5a corpse exactly")

    # ── 1 · the read ─────────────────────────────────────────────────────
    def test_the_HOLDS_read_is_GATED_and_the_refusal_NAMES_NOTHING(self):
        card = self._card()
        self.client.cookies.clear()
        r = self.client.get(f"/api/console/cards/{card}/holds")
        self.assertEqual(r.status_code, 401, r.text)
        self.assertIn("no witnessed session", r.json()["detail"])
        self.assertNotIn(card, r.text,
                         "the 401 echoes the card id back — a cookieless "
                         "caller learns which ids exist")

    def test_a_card_with_NO_holds_reports_four_empty_answers(self):
        """§7.1's calm, and it must be a real answer rather than a blank:
        the surface tells an operator the card is free, which is a claim
        this read has to actually make."""
        self._sign_in()
        card = self._card()
        got = self._holds(card)
        self.assertEqual(got["overlay"], "none")
        self.assertEqual((got["unserved"], got["in_flight"],
                          got["open_tasks"]), ([], [], []))

    # ── 2 · the discharge, the act that never existed ────────────────────
    def test_the_DISCHARGE_seals_a_HUMAN_act_and_REACHES_THE_CHAIN(self):
        self._sign_in()
        card = self._card()
        self._audience(card)
        r = self.client.post(
            f"/api/console/cards/{card}/audiences/0/discharge",
            json={"reason": "the wing was empty for the whole window"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(
            self._audience_row(card),
            ("discharged", "the wing was empty for the whole window",
             HANDLE))
        self.assertEqual(self._staged(card), [DISCHARGE])
        self._fold_clean()
        sealed = self._sealed(card, DISCHARGE)
        self.assertEqual(len(sealed), 1)
        actor_type, actor_ref, payload = sealed[0]
        self.assertEqual((actor_type, actor_ref), ("human", HANDLE),
                         "a discharge sealed with no human behind it — a "
                         "campus deciding anonymously that it owed someone "
                         "nothing")
        # ARCHITECTURE §5.9's three fields, and the envelope's actor never
        # enters the sealed payload (`proof/verify.py` recomputes from the
        # two columns; one extra key makes a lawful chain read broken).
        self.assertEqual(sorted(payload),
                         ["audience_ref", "ratified_by", "reason"])
        self.assertEqual(payload["ratified_by"], HANDLE)
        self.assertEqual(payload["audience_ref"], "0")
        self.assertEqual(self._holds(card)["unserved"], [],
                         "the hold did not clear — the act wrote a row the "
                         "read cannot see")

    def test_a_SECOND_discharge_refuses_and_a_SERVED_audience_is_never_RE_SPELLED(self):
        self._sign_in()
        card = self._card()
        self._audience(card)
        body = {"reason": "nobody in the building"}
        url = f"/api/console/cards/{card}/audiences/0/discharge"
        self.assertEqual(self.client.post(url, json=body).status_code, 200)
        second = self.client.post(url, json=body)
        self.assertEqual(second.status_code, 409, second.text)
        self.assertIn("discharged", second.json()["detail"])

        served = self._card()
        self._audience(served)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.audiences SET status = 'served' WHERE "
                        "tenant_id = %s AND card_id = %s", (TENANT, served))
        r = self.client.post(
            f"/api/console/cards/{served}/audiences/0/discharge", json=body)
        self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(self._audience_row(served)[0], "served",
                         "an audience a notice SERVED was re-spelled as one "
                         "a human excused — §5.9's two endings blurred to "
                         "make a card close")
        self.assertEqual(self._staged(served), [])

    # ── 3 · the notice ending, and its audience with it ──────────────────
    def test_resolving_a_notice_ENDS_ITS_AUDIENCE_TOO(self):
        """`model.py::_serve` — declared by the statespec since 0002's
        vocabulary and performed by nothing until 2026-08-30. Without it,
        clearing the third hold leaves the SECOND standing forever."""
        self._sign_in()
        card = self._card()
        self._audience(card)
        notice = self._live_notice(card)
        self.assertEqual(len(self._holds(card)["in_flight"]), 1)
        r = self.client.post(f"/api/console/notices/{notice}/resolve",
                             json={"reason": "the water is back on"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["state"], "notice_resolved")
        self.assertEqual(self._audience_row(card)[0], "served",
                         "the notice ended and its audience did not — the "
                         "card can never close, and the only way out would "
                         "be a FALSE discharge over people it really "
                         "reached")
        got = self._holds(card)
        self.assertEqual((got["in_flight"], got["unserved"]), ([], []))
        self._fold_clean()
        self.assertEqual(
            [a for a, _r, _p in self._sealed(card, "notice.resolved")],
            ["human"])

    def test_a_DISCHARGED_audience_is_never_downgraded_by_a_notice_ending(self):
        """The serve write's one guard, driven: a named human's own ruling
        outranks the machine's bookkeeping, in both directions.

        **THE ORDER OF THE FIXTURE IS THE POINT, and it was the other way
        round until 2026-08-30.** The first cut discharged the audience
        while a `notice_active` notice stood on the same slot — the exact
        shape the door's F1 named as a permanent false seal, and this file
        was staging it as SETUP. Since the CAS carries its in-flight
        predicate that discharge refuses, so the fixture now builds the
        lawful order: the slot is discharged while nothing is in flight,
        and a notice is drafted onto it AFTERWARDS. Nothing in the store
        forbids that, and it is the only remaining way a `_serve` write can
        ever meet a `discharged` row — which is precisely the collision
        this test exists to hold.
        """
        self._sign_in()
        card = self._card()
        self._audience(card)
        r = self.client.post(
            f"/api/console/cards/{card}/audiences/0/discharge",
            json={"reason": "the notice was for a wing we do not own"})
        self.assertEqual(r.status_code, 200, r.text)
        notice = self._live_notice(card)
        r = self.client.post(f"/api/console/notices/{notice}/resolve",
                             json={"reason": "withdrawn upstream"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._audience_row(card)[0], "discharged")

    def test_a_DISCHARGE_over_a_LIVE_NOTICE_REFUSES_and_NAMES_THE_HONEST_ACT(
            self):
        """**THE DOOR'S F1, PINNED — a permanent false seal was reachable.**

        Driven on the first cut of this arc: `DISCHARGE over a LIVE,
        DISPATCHED notice -> 200`, the row sealed
        `('discharged','we never told them', <operator>)` while the notice
        still stood at `notice_active`. The CAS anchored on
        `status = 'unserved'`, and the SERVED half fires only on
        `_SERVES = {notice_resolved, expired}` — so for the WHOLE live
        window the row reads `unserved` and the word means two different
        things at once. ARCHITECTURE §5.9's G-1 draws the line the column
        does not: *"a DISPATCHED audience receives a `corrected` final
        update…; an UN-SERVED audience is discharged only by the ratifying
        human's per-audience seal."*

        Held over ALL THREE in-flight states, from the statespec's own
        `NOTICE_IN_FLIGHT` rather than a list written here — a widened axis
        must reach this witness on the day it widens.

        **AND THE REFUSAL SAYS WHAT TO DO INSTEAD.** A store that refuses
        without naming the lawful act at 2 AM has moved the dead end, not
        closed it: the honest act on a live notice is to RESOLVE it, whose
        ending serves this audience through `_serve` and clears clause 2
        and clause 3 together.
        """
        self._sign_in()
        for state in sorted(n.value for n in NOTICE_IN_FLIGHT):
            with self.subTest(notice_state=state):
                card = self._card()
                self._audience(card)
                self._live_notice(card, state=state)
                r = self.client.post(
                    f"/api/console/cards/{card}/audiences/0/discharge",
                    json={"reason": "we never told them"})
                self.assertEqual(r.status_code, 409, r.text)
                detail = r.json()["detail"]
                self.assertIn(state, detail)
                self.assertIn("RESOLVE THE NOTICE", detail,
                              "the refusal does not name the honest act — a "
                              "wall an operator cannot get past is the dead "
                              "end this lane exists to end")
                self.assertEqual(
                    self._audience_row(card),
                    ("unserved", None, None),
                    "a discharge landed over a notice that is standing to "
                    "these people right now — a PERMANENT record that this "
                    "campus never told them, sealed while it was telling "
                    "them")
                self.assertEqual(self._staged(card), [],
                                 "the act refused and staged a literal "
                                 "anyway — the chain would carry a seal the "
                                 "store never made")

    def test_the_IN_FLIGHT_refusal_is_PER_SLOT_and_the_honest_act_CLEARS_BOTH(
            self):
        """The predicate is the STORE's mirror of what the surface shows,
        and both are per-audience: a live notice on slot 1 says nothing
        about slot 0, and `console/holds.py` names which slot each notice
        stands on for exactly this reason.

        The second half is the sentence the refusal makes: resolving the
        notice is not a detour around the discharge, it is the act that
        ends the obligation truthfully — clause 3 and clause 2 close
        together, and the audience row reads `served`, not `discharged`.
        """
        self._sign_in()
        card = self._card()
        self._audience(card, 0)
        self._audience(card, 1)
        notice = self._live_notice(card, 1)
        r = self.client.post(
            f"/api/console/cards/{card}/audiences/0/discharge",
            json={"reason": "slot 0 was never in scope"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._audience_row(card, 0)[0], "discharged")
        self.assertEqual(self._audience_row(card, 1)[0], "unserved",
                         "one slot's discharge reached another slot's row")
        r = self.client.post(f"/api/console/notices/{notice}/resolve",
                             json={"reason": "the water is back on"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._audience_row(card, 1)[0], "served")
        got = self._holds(card)
        self.assertEqual((got["unserved"], got["in_flight"]), ([], []),
                         "the act the refusal names did not clear both "
                         "holds — then the refusal is pointing nowhere")

    def test_ONE_of_TWO_notices_on_a_slot_serves_the_audience_and_clause_3_STILL_HOLDS(self):
        """**THE SERVE WRITE IS PER-NOTICE, because `model.py::_serve` is** —
        it sets `audiences[notices[i].audience] = SERVED` for the notice that
        ended, and says nothing about a sibling. `notify/draft.py` states in
        its own voice that a second `assess_and_draft` "drafts a second
        notice on slot 0", so two live notices on one audience is a shape the
        store really makes.

        Ending one therefore clears clause 2 while the sibling still holds
        clause 3 — and the card stays open on the sibling, not on the
        obligation. Pinned because the alternative reading (hold the audience
        unserved until the LAST notice on it ends) is a plausible-looking
        change that would put this file's code ahead of the statespec, and
        the statespec is the authority."""
        self._sign_in()
        card = self._card(base="triage_review")
        self._audience(card)
        first = self._live_notice(card)
        self._live_notice(card)
        r = self.client.post(f"/api/console/notices/{first}/resolve",
                             json={"reason": "the first matter is over"})
        self.assertEqual(r.status_code, 200, r.text)
        got = self._holds(card)
        self.assertEqual(got["unserved"], [],
                         "the ended notice did not serve its audience")
        self.assertEqual(len(got["in_flight"]), 1,
                         "the sibling notice stopped holding clause 3 — one "
                         "notice ending must never end another")

    def test_the_notice_resolve_refuses_a_notice_that_is_not_ACTIVE(self):
        self._sign_in()
        card = self._card()
        self._audience(card)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, "
                "audience_idx, state, owner_ref) VALUES "
                "(%s,%s,0,'draft','facilities-day') RETURNING notice_id",
                (TENANT, card))
            draft = str(cur.fetchone()[0])
        r = self.client.post(f"/api/console/notices/{draft}/resolve",
                             json={"reason": "too early"})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("notice_active", r.json()["detail"])
        self.assertEqual(self._audience_row(card)[0], "unserved")

    # ── 4 · the guards ───────────────────────────────────────────────────
    def test_a_body_that_names_the_human_is_REFUSED_and_nothing_is_written(
            self):
        self._sign_in()
        card = self._card()
        self._audience(card)
        r = self.client.post(
            f"/api/console/cards/{card}/audiences/0/discharge",
            json={"reason": "ok", "ratified_by": "ghost-in-the-body"})
        self.assertEqual(r.status_code, 422, r.text)
        self.assertEqual(self._audience_row(card)[0], "unserved")
        self.assertEqual(self._staged(card), [])

    def test_BOTH_new_acts_and_the_read_are_behind_the_ACTING_PLANE_GUARD(
            self):
        """STRUCTURAL, not behavioural — `test_console_approve.py`'s law: a
        route that merely happens to 401 today could be un-guarded by an
        edit no behavioural test would catch."""
        for fn in (console_card_holds, console_discharge_audience,
                   console_resolve_notice):
            with self.subTest(route=fn.__name__):
                sig = inspect.signature(fn)
                self.assertIs(sig.parameters["operator"].default.dependency,
                              require_operator)
        for model in (DischargeIn, ResolveNoticeIn):
            with self.subTest(model=model.__name__):
                self.assertEqual(model.model_config.get("extra"), "forbid",
                                 "the body does not FORBID extras — a "
                                 "smuggled ratifier would be silently "
                                 "dropped on the act whose whole meaning "
                                 "is WHO ruled")
        self.assertEqual(
            [p for p in inspect.signature(console_discharge_audience)
             .parameters if "ratif" in p or "actor" in p], [],
            "the handler has a parameter a caller could bind a ratifier to")

    def test_the_new_doors_refuse_FLAT_with_no_enumeration_oracle(self):
        self._sign_in()
        absent = str(uuid.uuid4())
        theirs = self._card(conn=self.rival, tenant=RIVAL)
        self._audience(theirs, conn=self.rival, tenant=RIVAL)
        body = {"reason": "not mine to end"}
        a = self.client.post(
            f"/api/console/cards/{absent}/audiences/0/discharge", json=body)
        b = self.client.post(
            f"/api/console/cards/{theirs}/audiences/0/discharge", json=body)
        self.assertEqual((a.status_code, b.status_code), (404, 404),
                         f"{a.text} / {b.text}")
        self.assertEqual(a.json()["detail"], b.json()["detail"],
                         "absent and cross-campus answer DIFFERENTLY — an "
                         "enumeration oracle")
        ra = self.client.get(f"/api/console/cards/{absent}/holds")
        rb = self.client.get(f"/api/console/cards/{theirs}/holds")
        self.assertEqual((ra.status_code, rb.status_code), (404, 404))
        self.assertEqual(ra.json()["detail"], rb.json()["detail"])
        with self.rival.cursor() as cur:
            cur.execute("SELECT status FROM spine.audiences WHERE "
                        "tenant_id = %s AND card_id = %s", (RIVAL, theirs))
            self.assertEqual(cur.fetchone()[0], "unserved",
                             "this seat's act reached across the campus wall")

    def test_an_UNSET_session_tenant_REFUSES_rather_than_reading_EMPTY(self):
        """The silent-zero law: a card's holds reported as "none" about the
        wrong campus is the zero-rows-as-good-news failure that can actually
        happen on this path (the app connects as a superuser, so RLS does
        not bind and the WHERE clause is the whole belt)."""
        card = self._card()
        bare = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            with self.assertRaises(ValueError) as caught:
                read_holds(bare, tenant_id=TENANT, card_id=card)
            self.assertIn("app.tenant_id", str(caught.exception))
        finally:
            bare.close()

    # ── 5 · THE LOOP CLOSES ──────────────────────────────────────────────
    def test_THE_LOOP_CLOSES(self):
        """**THE WHOLE ARC, IN ONE WITNESS.** An emergency card carrying all
        four holds cannot reach a terminal; a named human releases each one
        through its own door; and then it can.

        Driven at HEAD~: RED at the discharge leg, because
        `POST …/audiences/{idx}/discharge` did not exist and neither did the
        writer behind it. The other three doors existed and two of them had
        no button anywhere in `web/src`."""
        self._sign_in()
        card = self._card(base="triage_review", overlay="contact_attempted")
        self._audience(card)
        notice = self._live_notice(card)
        task = self._task(card)
        # FOLDED (ruling 99's deletion batch) from
        # `test_console_holds.Holds.test_the_read_reports_ALL_FOUR_holds`: the
        # read BEFORE any release carries all four holds as facts — the
        # overlay (and the set the statespec blocks on), the owed slot, the
        # live notice and the open task — and NO `base` (which terminals a
        # human may reach is the founder's ruling, not this read's).
        held = self._holds(card)
        self.assertEqual(held["card_id"], card)
        self.assertEqual(held["overlay"], "contact_attempted")
        self.assertNotIn("base", held)
        self.assertIn(held["overlay"], held["live_overlays"],
                      "the read does not carry the set the statespec blocks "
                      "on, so the surface would have to keep its own copy")
        self.assertEqual(held["unserved"],
                         [{"audience_idx": 0, "status": "unserved"}])
        self.assertEqual([n["notice_id"] for n in held["in_flight"]], [notice])
        self.assertEqual([t["task_id"] for t in held["open_tasks"]], [task])
        dispose = f"/api/console/cards/{card}/not-campus"
        why = {"reason": "the address is the city's, not the campus's"}

        # THE WALL, first — and it is the STORE's, not the statespec's:
        # `commit_action` evaluates `early_not_campus`'s own
        # `terminals_unblocked` clause against a default-axes fiction, so
        # 0003's `overlay_blocks_terminals` CHECK is what actually refuses.
        blocked = self.client.post(dispose, json=why)
        self.assertEqual(blocked.status_code, 409, blocked.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE card_id = %s",
                        (card,))
            self.assertEqual(cur.fetchone()[0], "triage_review")

        # HOLD 1 — the overlay, released by the named human (M5a's act, a
        # route since 2026-08-27 and reachable from no surface until now).
        r = self.client.post(f"/api/console/cards/{card}/handoff-confirmed",
                             json={"reason": "she reached 911 on the line"})
        self.assertEqual(r.status_code, 200, r.text)

        # HOLD 3 — the notice, ended; its AUDIENCE ends with it, which is
        # what also clears HOLD 2 on this card.
        r = self.client.post(f"/api/console/notices/{notice}/resolve",
                             json={"reason": "the outage is over"})
        self.assertEqual(r.status_code, 200, r.text)

        # HOLD 4 — the clock, answered.
        r = self.client.post(f"/api/console/stale/{task}/resolve",
                             json={"reason": "the desk picked it up at 07:00"})
        self.assertEqual(r.status_code, 200, r.text)

        got = self._holds(card)
        self.assertEqual(
            (got["overlay"], got["unserved"], got["in_flight"],
             got["open_tasks"]),
            ("handoff_confirmed", [], [], []),
            "a hold survived its own release act")

        # AND NOW IT CLOSES.
        done = self.client.post(dispose, json=why)
        self.assertEqual(done.status_code, 200, done.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, stale_pending FROM spine.cards WHERE "
                        "card_id = %s", (card,))
            self.assertEqual(cur.fetchone(), ("closed_not_campus", False))
        self._fold_clean()

    def test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM(self):
        """**THE VACUITY, PINNED RATHER THAN DESCRIBED — and it is the
        loudest thing this arc found.**

        `route/apply.py::commit_action` builds `CardState(base=Base(base_now))`
        with every other axis at its DEFAULT, so a guard clause reading
        `overlay`, `audiences`, `notices` or `stale_pending` "is evaluated
        against a fiction and passes vacuously" — its own docstring's words.
        The DATABASE is therefore the only enforcement layer, and it enforces
        exactly TWO of `terminals_unblocked`'s four clauses: 0003's
        `overlay_blocks_terminals` and 0115's `stale_blocks_terminals`. The
        I1 leg (the discharge law over `spine.audiences`) and the I5 leg
        (terminals-clean over `spine.notices`) have **NO DB CONSTRAINT AT
        ALL**.

        So a card carrying an UNSERVED audience and a LIVE notice — two of
        the four holds `Holds.tsx` names, with the same weight as the other
        two — reaches a terminal today with nothing refusing. Driven here, so
        the fact is a red line in a suite rather than a paragraph nobody
        re-reads, and so the day a `0124` adds those CHECKs is a deliberate,
        visible change to this assertion rather than a silent one.

        **WHAT THIS ARC DID AND DID NOT DO ABOUT IT.** It did not fix it —
        adding the two CHECKs is a migration with a ruling attached (every
        card already past them would have to be reconciled), and the brief
        ruled it disclose-not-fix. What it DID do is make the columns those
        CHECKs would read finally MOVE: `spine.audiences.status` had no
        writer in this platform's history until `protect.py` and
        `_end_notice`'s serve write, so an I1 CHECK was unwritable before
        this arc and is writable after it.

        **2026-09-24 (R-1, door 4471 A3): INVERTED, as the assertion's own
        message asked.** The engine hydrates the real card under its lock,
        so the statespec's `terminals_unblocked` refuses this card by its
        owed audience and its live notice — no CHECK was added. The test
        keeps its name so the record shows one witness changing its verdict,
        not one deleted and another born.
        """
        self._sign_in()
        card = self._card(base="triage_review")
        self._audience(card)
        self._live_notice(card)
        got = self._holds(card)
        self.assertEqual(len(got["unserved"]), 1)
        self.assertEqual(len(got["in_flight"]), 1)
        r = self.client.post(f"/api/console/cards/{card}/not-campus",
                             json={"reason": "the city's road, not ours"})
        # ~~self.assertEqual(r.status_code, 200, "GOOD NEWS AND A SURPRISE:
        # the store now refuses a terminal over an unserved audience or a
        # live notice. If a 0124 added those CHECKs, this assertion is the
        # one to invert — deliberately, …")~~ — INVERTED 2026-09-24 (R-1,
        # door 4471 A3), deliberately and as that message asked: the engine
        # now reads the real card under its lock, so `early_not_campus`'s
        # own `terminals_unblocked` refuses here. No CHECK was added; the
        # refusal is the statespec's, at the one engine every mover rides.
        self.assertEqual(
            r.status_code, 409,
            "the engine let a card reach a terminal over an OWED audience "
            f"and a LIVE notice — the vacuity is back: {r.text[:300]}")
        detail = r.json()["detail"]
        self.assertIn("1 audience(s) still owed", detail)
        self.assertIn("1 notice(s) in flight", detail)
        self.assertNotIn("the city's road", detail,
                         "the refusal echoed the operator's reason")
        with self.conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE card_id = %s",
                        (card,))
            self.assertEqual(cur.fetchone()[0], "triage_review")
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s AND "
                        "literal = 'report.dispositioned'", (TENANT, card))
            self.assertEqual(cur.fetchone()[0], 0,
                             "a refused disposition sealed its word")
        # AND THE HOLDS STAND ON AN OPEN CARD — the two the store never
        # enforced now hold it as the other two always did.
        after = self._holds(card)
        self.assertEqual((len(after["unserved"]), len(after["in_flight"])),
                         (1, 1))

    def test_a_card_still_holding_ONE_of_the_four_is_still_REFUSED(self):
        """The negative control, without which leg 8 proves only that the
        happy path works. The stale clock alone — floor 4's wall (0115's
        `stale_blocks_terminals`) — is enough to keep a card open."""
        self._sign_in()
        card = self._card(base="triage_review")
        self._task(card)
        r = self.client.post(f"/api/console/cards/{card}/not-campus",
                             json={"reason": "not ours"})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("escalation", r.json()["detail"])
        # FOLDED 2026-09-25 (the deletion batch; INV-4541 §2.4, σ 042):
        # `test_route.RouteSealAndStateTest.test_the_card_MOVE_and_its_EVENT_are_atomic`
        # asserted that a refused engine act stages NO event; its one σ (a
        # refusal swallowed) reddens this test too, and the no-event leg
        # lives here now, on this card's refused terminal.
        self.assertEqual(self._staged(card), [],
                         "a REFUSED act staged an event — the record now "
                         "claims a move that did not happen")

    # ── 6 · THE PROTECT AXIS MOVES (D-6) ─────────────────────────────────
    def test_the_LAST_obligation_ending_moves_the_PROTECT_AXIS_to_protect_complete(
            self):
        """Leg 10's positive half, through the console's own doors, one
        clause of the law at a time. A guiding card owes two audiences, and
        slot 1 has TWO live notices. Slot 0 is DISCHARGED by the named human:
        the axis holds. Slot 1's first notice is RESOLVED, which serves it —
        every audience has now ended — but its sibling is still in flight, and
        the axis still holds. The sibling resolves: `protect_complete`. The
        law read a human's discharge, a notice's honest end and a live
        notice, and sealed nothing of its own — `protect_complete` is
        INTERNAL, the acts are its record."""
        self._sign_in()
        card = self._card(base="active", protect="guiding")
        self._audience(card, 0)
        self._audience(card, 1)
        first = self._live_notice(card, 1)
        sibling = self._live_notice(card, 1)
        r = self.client.post(
            f"/api/console/cards/{card}/audiences/0/discharge",
            json={"reason": "the east wing was empty the whole week"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._protect(card), "guiding",
                         "the track completed while slot 1 was still owed")
        r = self.client.post(f"/api/console/notices/{first}/resolve",
                             json={"reason": "the east lift is back"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._audience_row(card, 1)[0], "served")
        self.assertEqual(self._protect(card), "guiding",
                         "the track completed with a notice still in flight "
                         "— §5.9: guiding holds while any notice is live")
        r = self.client.post(f"/api/console/notices/{sibling}/resolve",
                             json={"reason": "the west lift is back"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._protect(card), "protect_complete",
                         "every obligation ended — one discharged, one "
                         "served — nothing is in flight, and the protect "
                         "track did not move")
        got = self._holds(card)
        self.assertEqual((got["unserved"], got["in_flight"]), ([], []))
        self.assertEqual(
            sorted(self._staged(card)),
            sorted([DISCHARGE, "notice.resolved", "notice.resolved"]),
            "completion sealed a word of its own")

    def test_the_LAST_TWO_obligations_ending_AT_ONCE_still_complete_the_track(
            self):
        """The race `complete_protect`'s card lock closes. Two named humans
        resolve the notices on a card's two owed slots at the same moment.
        Each act serves its own slot and evaluates the law before either
        commits — each sees the OTHER's notice still live, so neither may
        complete. Unserialized, both commit and the card rests at `guiding`
        with every obligation ended and nothing left to re-run the law: a
        strand. The wrapper below makes that interleaving certain (each act
        evaluates, then waits for the other before committing); the lock
        makes the second evaluation wait for the first commit instead, and
        the wait is released by the barrier's timeout."""
        import threading

        from packages.spine.notify import lifecycle
        card = self._card(base="active", protect="guiding")
        self._audience(card, 0)
        self._audience(card, 1)
        notices = [self._live_notice(card, 0), self._live_notice(card, 1)]
        real = lifecycle.complete_protect
        gate = threading.Barrier(2, timeout=3)

        def evaluate_then_meet(cur, **kw):
            moved = real(cur, **kw)
            try:
                gate.wait()
            except threading.BrokenBarrierError:
                pass  # the lock held the other act out: the serialized case
            return moved

        errors = []

        def end(notice_id):
            try:
                with psycopg.connect(db_util.DSN, autocommit=True) as c:
                    with c.cursor() as cur:
                        cur.execute("SELECT set_config('app.tenant_id',%s,"
                                    "false)", (TENANT,))
                    lifecycle.resolve_notice(
                        c, tenant_id=TENANT, notice_id=notice_id,
                        actor_ref=HANDLE, reason="the outage is over")
            except Exception as e:  # noqa: BLE001 — surfaced below
                errors.append(e)

        lifecycle.complete_protect = evaluate_then_meet
        try:
            threads = [threading.Thread(target=end, args=(n,))
                       for n in notices]
            for t in threads:
                t.start()
            for t in threads:
                t.join(30)
        finally:
            lifecycle.complete_protect = real
        self.assertEqual(errors, [])
        self.assertEqual([self._audience_row(card, i)[0] for i in (0, 1)],
                         ["served", "served"])
        self.assertEqual(self._protect(card), "protect_complete",
                         "two acts ended the last two obligations at once "
                         "and the track stranded at guiding, law met")

    def test_a_REJECTED_draft_leaves_the_obligation_OWED_and_the_axis_GUIDING(
            self):
        """Leg 10's other half, FX-1's shape through the console: the
        approver refuses the only draft. That ends the DRAFT (§5.9 B-4) and
        nothing else — the audience is still owed, the holds read still names
        it, and the protect axis still reads `guiding`."""
        self._sign_in()
        card = self._card(base="active", protect="guiding")
        self._audience(card)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, "
                "audience_idx, state, owner_ref) VALUES "
                "(%s,%s,0,'draft','facilities-day') RETURNING notice_id",
                (TENANT, card))
            draft = str(cur.fetchone()[0])
        r = self.client.post(f"/api/console/notices/{draft}/reject",
                             json={"reason": "the draft names the wrong wing"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._protect(card), "guiding",
                         "FX-1 RE-MINTED: a refused draft completed the "
                         "protect track over people nobody told")
        self.assertEqual(self._audience_row(card)[0], "unserved")
        self.assertEqual([a["audience_idx"] for a in
                          self._holds(card)["unserved"]], [0])

    # ── 7 · THE REMAINING LAWS (U11f, door 4450) ─────────────────────────
    def test_the_DISCHARGE_that_ends_the_LAST_obligation_completes_the_track(
            self):
        """Door 4450 A3, driven. Slot 0 is SERVED by its notice's honest end
        while slot 1 is still owed, so the axis holds. Then a named human
        DISCHARGES slot 1 — the act that makes the law true — and the
        discharge runs the law in its own transaction: `protect_complete`.
        Before U11f the card rested at `guiding` with every obligation ended
        and nothing left to re-run the law."""
        self._sign_in()
        card = self._card(base="active", protect="guiding")
        self._audience(card, 0)
        self._audience(card, 1)
        notice = self._live_notice(card, 0)
        r = self.client.post(f"/api/console/notices/{notice}/resolve",
                             json={"reason": "the east lift is back"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._protect(card), "guiding",
                         "the track completed while slot 1 was still owed")
        r = self.client.post(
            f"/api/console/cards/{card}/audiences/1/discharge",
            json={"reason": "the west wing was empty the whole week"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual([self._audience_row(card, i)[0] for i in (0, 1)],
                         ["served", "discharged"])
        self.assertEqual(self._protect(card), "protect_complete",
                         "the discharge ended the card's LAST obligation "
                         "and the protect track did not move")

    def test_a_RECALL_that_lands_the_LAST_notice_out_of_flight_completes_the_track(
            self):
        """Door 4450 A4, probe K's shape: the law can turn true on an act
        that serves nobody. Slot 1 is discharged; slot 0 carries a flown
        notice AND an approved one. The flown one resolves — slot 0 served,
        every obligation ended — but the approved one is still in flight, so
        the axis holds. A named human RECALLS the approved one (approved →
        withdrawn): nothing is owed, nothing flies, and the recall is the act
        that must evaluate. Before U11f only `_SERVES` evaluated, and the card
        stranded at `guiding` with the law met."""
        self._sign_in()
        card = self._card(base="active", protect="guiding")
        self._audience(card, 0)
        self._audience(card, 1)
        r = self.client.post(
            f"/api/console/cards/{card}/audiences/1/discharge",
            json={"reason": "the west wing was empty the whole week"})
        self.assertEqual(r.status_code, 200, r.text)
        flown = self._live_notice(card, 0)
        approved = self._live_notice(card, 0, state="approved")
        r = self.client.post(f"/api/console/notices/{flown}/resolve",
                             json={"reason": "the east lift is back"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._audience_row(card, 0)[0], "served")
        self.assertEqual(self._protect(card), "guiding",
                         "§5.9: guiding holds while any notice is live")
        r = self.client.post(f"/api/console/notices/{approved}/withdraw",
                             json={"reason": "recalled before it flew"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._protect(card), "protect_complete",
                         "the recall took the last notice out of flight "
                         "over ended obligations and the track stranded "
                         "at guiding, law met")

    def test_a_SERVING_end_moves_ONLY_an_ACTIVE_GUIDING_card(self):
        """Door 4450 A5 (ii): `complete_protect`'s compare-and-swap is the
        statespec's own edge, (active, guiding) → protect_complete. A serving
        end that meets the law on a card anywhere else — routed but not yet
        estimated, still in triage, or reopened for correction — serves the
        audience and leaves the protect axis exactly where it stood."""
        from packages.spine.notify.lifecycle import resolve_notice
        for base, protect, prior in (
                ("active", "impact_assessing", None),
                ("triaged", "none", None),
                ("reopened_for_correction", "guiding", "closed_not_campus")):
            with self.subTest(base=base, protect=protect):
                with self.conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.cards (tenant_id, base, protect, "
                        "prior_terminal) VALUES (%s,%s,%s,%s) "
                        "RETURNING card_id", (TENANT, base, protect, prior))
                    card = str(cur.fetchone()[0])
                self._audience(card, 0)
                notice = self._live_notice(card, 0)
                resolve_notice(self.conn, tenant_id=TENANT, notice_id=notice,
                               actor_ref=HANDLE, reason="the outage is over")
                self.assertEqual(self._audience_row(card)[0], "served")
                self.assertEqual(self._protect(card), protect,
                                 f"a serving end moved a {base} card's "
                                 f"protect axis off {protect}")


    # ── 12 · THE REOPEN (U11g, door 4463 A1) ─────────────────────────────
    def _resolved(self, *, conn=None, tenant=TENANT):
        """Written directly: no production writer commits
        `resolve_pending_proof` or `seal_proof` yet (U11e's organ), and
        0003's I3 demands verified work and a completed track."""
        return self._card(conn=conn, tenant=tenant, base="resolved",
                          resolve="verified_resolved",
                          protect="protect_complete")

    def _state(self, card_id, *, conn=None, tenant=TENANT):
        with (conn or self.conn).cursor() as cur:
            cur.execute("SELECT base, prior_terminal, resolve, protect FROM "
                        "spine.cards WHERE tenant_id = %s AND card_id = %s",
                        (tenant, card_id))
            return cur.fetchone()

    def test_the_REOPEN_door_reopens_a_RESOLVED_card_in_the_SESSIONS_name(
            self):
        """§5.9's reopen row, performed: the base moves, the prior terminal
        is kept, `verified_resolved` and `protect_complete` stay where 0003's
        I3 needs them for the return, and `card.reopened` FOLDS into the
        chain as a HUMAN act naming the session's operator."""
        self._sign_in()
        card = self._resolved()
        why = "the notice sent residents toward the closed stair"
        r = self.client.post(f"/api/console/cards/{card}/reopen",
                             json={"reason": why})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json(), {
            "card_id": card, "base": "reopened_for_correction",
            "prior_terminal": "resolved", "reopened_by": HANDLE})
        self.assertEqual(self._state(card),
                         ("reopened_for_correction", "resolved",
                          "verified_resolved", "protect_complete"))
        self.assertEqual(self._staged(card), ["card.reopened"])
        self._fold_clean()
        self.assertEqual(self._sealed(card, "card.reopened"),
                         [("human", HANDLE,
                           {"prior_terminal": "resolved", "reason": why})])

    def test_the_REOPEN_door_refuses_401_422_404_FLAT_409_writing_nothing(
            self):
        """The family's four refusals, and the store's own: a card outside
        the reopen row's From-column (`triaged` here) is 409 in the store's
        sentence; an absent id and a rival campus's resolved card are ONE
        flat 404; nothing moves and nothing stages on any of them."""
        card = self._resolved()
        triaged = self._card()
        theirs = self._resolved(conn=self.rival, tenant=RIVAL)
        body = {"reason": "found after it closed"}
        self.client.cookies.clear()
        r = self.client.post(f"/api/console/cards/{card}/reopen", json=body)
        self.assertEqual(r.status_code, 401, r.text)
        self._sign_in()
        for bad in ({"reason": "ok", "reopened_by": "ghost-in-the-body"},
                    {"reason": "   "}, {"reason": "two\nlines"}, {}):
            with self.subTest(body=bad):
                r = self.client.post(f"/api/console/cards/{card}/reopen",
                                     json=bad)
                self.assertEqual(r.status_code, 422, r.text)
        a = self.client.post(f"/api/console/cards/{uuid.uuid4()}/reopen",
                             json=body)
        b = self.client.post(f"/api/console/cards/{theirs}/reopen", json=body)
        self.assertEqual((a.status_code, b.status_code), (404, 404),
                         f"{a.text} / {b.text}")
        self.assertEqual(a.json()["detail"], b.json()["detail"],
                         "absent and cross-campus answer DIFFERENTLY — an "
                         "enumeration oracle")
        r = self.client.post(f"/api/console/cards/{triaged}/reopen",
                             json=body)
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("reopens for correction only from",
                      r.json()["detail"])
        self.assertEqual(self._state(card)[0], "resolved")
        self.assertEqual(self._state(triaged)[0], "triaged")
        self.assertEqual(self._state(theirs, conn=self.rival,
                                     tenant=RIVAL)[0], "resolved",
                         "this seat's act reached across the campus wall")
        self.assertEqual(self._staged(card) + self._staged(triaged), [])
        self.assertIs(inspect.signature(console_reopen_for_correction)
                      .parameters["operator"].default.dependency,
                      require_operator)
        self.assertEqual(ReopenIn.model_config.get("extra"), "forbid")

    def test_the_HOLDS_read_counts_human_recorded_attempts_per_card(self):
        """#941: `read_holds` / `GET /api/console/cards/{id}/holds` returns
        `attempt_count` = 0 before any human-recorded attempt, 1 after the
        first, 2 after a repeated attempt at `contact_attempted`, stays 2
        after `fold_staging` marks those rows folded, ignores another card's
        attempts, and ignores non-`human_recorded` `redirect.contact_attempted`
        rows."""
        self._sign_in()
        card = self._card(overlay="engaged")
        other = self._card(overlay="engaged")
        with self.conn.cursor() as cur:
            for cid in (card, other):
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, verification_tier, content_text, "
                    "provenance, intake_priority) VALUES (%s, %s, "
                    "'member_sms', 'unverified', 'Fictional texted fixture', "
                    "'{}', 'tripwire_lexicon')", (TENANT, cid))
        r0 = self.client.get(f"/api/console/cards/{card}/holds")
        self.assertEqual(r0.status_code, 200, r0.text)
        self.assertEqual((r0.json()["overlay"], r0.json()["attempt_count"]),
                         ("engaged", 0))

        first = self.client.post(
            f"/api/console/cards/{card}/contact-attempted",
            json={"reason": "first call from campus desk; no answer"})
        self.assertEqual(first.status_code, 200, first.text)
        r1 = self.client.get(f"/api/console/cards/{card}/holds")
        self.assertEqual(r1.status_code, 200, r1.text)
        self.assertEqual((r1.json()["overlay"], r1.json()["attempt_count"]),
                         ("contact_attempted", 1))

        second = self.client.post(
            f"/api/console/cards/{card}/contact-attempted",
            json={"reason": "second call from campus desk; left voicemail"})
        self.assertEqual(second.status_code, 200, second.text)
        r2 = self.client.get(f"/api/console/cards/{card}/holds")
        self.assertEqual(r2.status_code, 200, r2.text)
        self.assertEqual((r2.json()["overlay"], r2.json()["attempt_count"]),
                         ("contact_attempted", 2))

        self._fold_clean()
        r_folded = self.client.get(f"/api/console/cards/{card}/holds")
        self.assertEqual(r_folded.status_code, 200, r_folded.text)
        self.assertEqual(r_folded.json()["attempt_count"], 2)

        # Cross-card isolation and variant filtering: another card starts at 0,
        # and a non-human_recorded `redirect.contact_attempted` row does not
        # increment `attempt_count`.
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, folded) VALUES (%s, %s, "
                "'redirect.contact_attempted', '{\"surface\":\"member_web\"}', "
                "true)", (TENANT, other))
        self.assertEqual(
            read_holds(self.conn, tenant_id=TENANT, card_id=other).attempt_count,
            0)


if __name__ == "__main__":
    unittest.main()
