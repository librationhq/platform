"""AC-4 — THE EMERGENCY OVERLAY AND THE CONFIRMED HANDOFF: the 32-trace
matrix and the obligations outside it (ruling 242; built to exactly the
published lists, ruling 200).

**THE CRITERION** (`GROUNDWORK.md:272-273`): the emergency-like path
redirects, seals the deflection, and holds the card open until confirmed
handoff. **THE RATIFIED FLOOR** (`exchange/MERGED_FLOORS_PROPOSAL.md:56`):
the product matrix (32) plus the sealed obligations outside it (merge hold
transfer, duplicate handoff receipt, manual-path exhaustion, premature
terminalization, safety-desk failure) plus the D-057 paired leg (FX-2).
**THE LISTS** are `exchange/FLOOR-ENUMERATIONS.md` §AC-4 as the hand
published them on 2026-10-11 (that file is not on `main` at `a2eed0dfb`;
its words are copied here only as the names below).

**THE EIGHT PHASES ARE THE MODEL'S EIGHT NONTERMINAL BASES, by name.** The
published list — `received`, `understanding`, `triage_review`, `triaged`,
`routing_exception`, `active`, `resolved_pending_proof`,
`reopened_for_correction` — is exactly `statespec/model.py`'s twelve
`Base` members less its four `TERMINALS` (`resolved`, `closed_unverified`,
`closed_not_campus`, `merged`), in the enum's own order. Verified, not
asserted: `AC4PublishedLists.test_the_eight_phases_are_the_models_eight`.

**THE FOUR OUTCOMES, AS THE PRODUCT CAN PRODUCE THEM** (`triage/handoff.py`,
the governed performer, driven only through `worker.beat`; the human half
is `POST /api/console/cards/{id}/handoff-confirmed`, `triage/release.py`).
Every campus ratifies one standing artifact (through its route, folded, AFTER
the eight phases are built — see "a finding" below) whose ladder is two
fictional safety-desk rungs, `fictional-safety-desk` (555-0142) then
`fictional-second-desk` (555-0143), and runs the concrete
`GovernedHandoffFake`:
  1. **acknowledgement on first contact** — the first rung accepts in the
     first beat; a named human confirms; the second rung is never tried;
  2. **acknowledgement after retry** — the first rung's store is BUSY for
     the first beat (`test_governed_handoff_races.py`'s C-W19 apparatus: a
     test connection holds its write lock), so the entry gets no answer
     (`manual_required/backend_unavailable`, recovery owed); after the
     10-second lease the performer reconciles by lookup (`not_seen`),
     restores the seam and retries THE SAME RUNG, which accepts; a named
     human confirms. This is the only same-rung retry the product has
     (`_recover`, `_restore`; there is no timed re-send of a rung);
  3. **escalation to the next safety-desk rung** — the first rung refuses;
     at its entry + 60 s the ladder advances (`contact_advanced`) and the
     second rung accepts; a named human confirms;
  4. **unconfirmed handoff beyond the seeded clock** — both rungs refuse
     and no human confirms; the seeded first clock (`first_deadline_seconds`
     = 60, the version-1 settings row) passes, the miss is recorded and
     the on-call human is paged.
The per-campus start cap (`eh_budget`: ten permits per 70 s) is the
product's, and it — not this module — is why outcomes 2-4 take a little
more than a minute each: eight phases re-enter the ladder inside one
window, and two of eight are admitted until the window rolls.

**HOW EACH PHASE IS REACHED — by the product's own transitions, every one;
no card row is written directly.** The card is born at `received` by the
member's `POST /api/reports` with a tripwire text, so its overlay is
`engaged` from birth: the tripwire fires ONLY at intake
(`intake/intake.py`, `overlay = "engaged" if hit`), and no product path
engages the overlay on an existing card (the statespec's
`overlay_engage`/`overlay_reengage` "any state" rows have no other
producer). So the order is the product's, not the brief's: the overlay is
engaged at birth, the base is moved beneath it by the product, and THEN
the deflection is rendered (`POST /api/reports/{id}/deflection-rendered`:
seal + `contact_attempted`) once the card stands in its phase. A web
`engaged` card is not discovered by the performer until it renders
(`_UNDISCOVERED`), which is what lets the base move first.
  * `received` — the report alone.
  * `understanding` — `understand/pipeline.py::enter_understanding`, the
    pipeline's own `u_pipeline_start`.
  * `triage_review` — one `worker.beat` with a stub model whose U3 cannot
    tell the hall from the annex (the journey's `_ambiguous`).
  * `triaged` — the same, then `POST /api/console/cards/{id}/ratify`.
  * `routing_exception` — one beat with a confident stub that names the
    annex, which has no `route_to` edge.
  * `active` — one beat with the living loop's confident stub.
  * `resolved_pending_proof` — the living loop's walk to the gate
    (`test_living_loop.py::_to_the_gate`, reproduced here for two cards):
    approve, dispatch over the fake wire, resolve, assign, acknowledge,
    the CMMS `closed` through `record_poll` (the seam a tracker calls; no
    route), the clock answered, the work attested; then the terminal organ
    with the local authority moves the card to `resolved_pending_proof`
    and HOLDS it there at `guard` on `seal_proof` — the overlay.
  * `reopened_for_correction` — the same, then `POST /api/console/cards/
    {id}/reopen`. Its `prior_terminal` is `resolved_pending_proof`: under a
    live overlay the product can reach no terminal to reopen from.

**THE FIVE OBLIGATIONS, PER TRACE** (the published wording, then what is
measured):
  (a) seal the deflection — exactly one `redirect.deflection_sealed` on the
      card in `spine.events`, its canonical bytes, row hash and chain link
      recomputed (`test_governed_handoff.handoff_chain`), naming the report;
  (b) preserve the base work — the card's tuple, audience slots and
      notices read before the render equal those after the handoff, every
      event sealed on the card before the render is still in the chain
      with the same seq, literal and row hash, and every event sealed on it
      since is of the overlay's or the page lane's families (`redirect.*`,
      `page.*`) — the handoff did no base work;
  (c) survive merge where applicable — `merge` has NO producer on `main`
      (`test_console_holds.py:95`). A NAMED NOT-APPLICABLE: the cell is
      `N/A` only while a scan of every product module outside `statespec/`
      finds no string naming the `merge` action or its `card.merged` seal;
      the day one lands, the scan is RED and this trace is owed;
  (d) block every terminal until `handoff_confirmed` — every terminal exit
      the model allows from the phase (derived, not typed: a walk of the
      statespec's reachable tuples with a live overlay, asking each action
      with the overlay released) is attempted through its production caller
      where one exists (`not-campus` for `early_not_campus`; the terminal
      organ's own hold for `seal_proof`), else through the engine every
      producer rides (`route/apply.py::commit_action`), and each is refused
      with the overlay among its holds; afterwards the card's holds read
      shows the overlay live, and — outcomes 1-3 — after the confirmation it
      no longer does. `reopened_for_correction` ← `resolved_pending_proof`
      has no terminal exit in the model (its return lands on the pending
      antechamber), named as such;
  (e) page on overdue confirmation — the episode's page row and its sealed
      `page.sent` (chain recomputed), asserted exactly as the product's rule
      owes them (`_PAGE_OWED`: manual, or past the first clock): outcome 4
      paged on the clock; outcome 3 paged (its escalation crosses the
      clock); outcome 2 paged (its busy rung made it manual); outcome 1 owed
      nothing and has no page.

**OUTSIDE THE MATRIX** — named traces, each in the class whose clock it
shares:
  * merge hold transfer — `AC4PublishedLists`, NOT-APPLICABLE by the same
    scan, never a vacuous pass;
  * duplicate handoff receipt — `AC4AckOnFirstContact`, test_c. The cited
    `test_overlay_release.py:136` (a second confirmation refused) made a
    trace on a real member's card; on the desk's side the cited
    `test_governed_handoff_races.py:139-140` is NOT a second receipt — it is
    a duplicated JSON key in the ENTRY refused `conflict` — and the receipt
    idempotency the fake keeps is that file's `:89` (replay) and `:153`
    (two concurrent accepts, one receipt). Here: the exact request replayed
    is idempotent, the performer records no second outcome, and the store
    refuses a second receipt on the observed attempt (`eh_attempt_immutable`);
  * manual-path exhaustion — `AC4UnconfirmedPastTheClock`, test_b: both
    rungs refused, the ladder ends `ladder_exhausted`, the card is paged
    (cited: `test_governed_handoff.py:3410`, C-W2) and stays held;
  * premature terminalization — `AC4AckOnFirstContact`, test_d: the
    `test_console_holds.py:716` shape on a real member's card rather than an
    inserted row, plus the store's own CHECK;
  * safety-desk failure — `AC4UnconfirmedPastTheClock`, test_c, on a campus
    of its own: the desk's store answers neither the first entry nor the
    retry after the first clock. What the product does is in
    `triage/handoff.py` and 0127: the first unanswered entry makes the
    episode `manual_required/backend_unavailable` with recovery owed and
    pages the on-call human at once; the clock's miss is recorded; the
    retry is entered once and answered by nothing; nothing is received and
    the card stays held. **A PRODUCT GAP, reported and not asserted:** the
    SECOND unanswered entry is recorded nowhere — 0127's `eh_attempt_guard`
    returns an update identical to the first entry's `unavailable` /
    `accept_result` unchanged, so the episode reads `queued` with its
    outbox `claimed` (printed as `AC4_DESK_FAILURE`). And the product does
    not cascade: an emergency page nobody acknowledges is sealed
    `page.stale_escalated` with `"cascade": "none_configured"`
    (`_page_stale`) after the 30-minute `oncall_page_ack` clock — the only
    witness of that arm is `test_governed_handoff.py`'s
    `acceptance_C_W15c…`, outside default discovery, and it is not run here
    (no clock is overridden in this module);
  * FX-2, the D-057 paired leg — `AC4AckOnFirstContact`, test_b: on each of
    the eight cards, ONE assertion block holds both halves together — the
    governed contact fact entered inside the seeded clock
    (`first_deadline_met`, `entry_at <= first_due_at = origin + 60 s`) AND it
    names the standing artifact whose read is `valid`/`sealed` and whose
    ratification proof precedes it in the chain — where
    `test_governed_handoff.py:3445-3449` and `:713-750` measure each alone.

**A FINDING THE BUILD ORDER CARRIES.** The standing artifact's ratification
proof, `emergency_handoff.artifact_ratified`, is sealed with no card; the
terminal organ exports the whole campus chain; and the verifier refuses an
event no checkpoint covers (`coverage`), which is every card-less event. So
on a campus that has ratified a standing artifact the terminal organ holds
every pending card at `coverage` ("event seq 1 (card None) is covered by no
verified checkpoint") and none reaches `resolved` — measured in this
module's first run, when the artifact was ratified before the build. The
build ratifies after the terminal organ's beat so that `seal_proof`'s hold
is the overlay's (`guard`), and the finding goes to the report.

**ONE DATABASE PER OUTCOME, NOT PER PHASE.** The brief asked for one database
per phase class. The classes share by OUTCOME instead, because the beat is
campus-wide: one 60-second cadence and one start-cap window then serve all
eight phases at once, where eight phase classes would pay them eight times.

**WHAT THIS DOES NOT CLAIM.** Everything runs on the fake: no provider, no
person, no real delivery. The model is a stub. A handoff is "acknowledged"
when the fake's store records an `accepted` receipt and a named human
confirms; nothing here proves a person reached anyone. The stale-page arm
of the safety-desk failure is cited, not run.

Fictional campuses, contacts and 555-01xx endpoints only.
"""
import json
import os
import pathlib
import sqlite3
import sys
import tempfile
import time
import tokenize
import unittest
import uuid
from contextlib import closing, contextmanager
from dataclasses import replace
from functools import lru_cache

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.console.holds import read_holds  # noqa: E402
from packages.spine.route.apply import ActionRefused, commit_action  # noqa: E402
from packages.spine.statespec.model import (  # noqa: E402
    INITIAL, OVERLAY_LIVE, TERMINALS, Base, Overlay, actions)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402
from packages.spine.tests import test_living_loop as living  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth)
from packages.spine.understand.pipeline import enter_understanding  # noqa: E402

T1 = db_util.TENANT
SEAT, NOW = living.SEAT, living.NOW
HALL, ANNEX = living.HALL, living.ANNEX
LADDER = (gh.CUTC_DESK, gh.CUTC_SECOND)
#: The published lists (`exchange/FLOOR-ENUMERATIONS.md` §AC-4), by name.
PHASES = ("received", "understanding", "triage_review", "triaged",
          "routing_exception", "active", "resolved_pending_proof",
          "reopened_for_correction")
OUTCOMES = ("ack_first_contact", "ack_after_retry", "escalated_next_rung",
            "unconfirmed_past_clock")
#: The terminal exits the model allows from each phase once the overlay is
#: released — typed here so a change to the model is a visible red, and
#: checked against the statespec's own walk (`_model_exits`).
EXITS = {
    "received": {"early_not_campus", "merge"},
    "understanding": {"early_not_campus", "merge"},
    "triage_review": {"early_not_campus", "merge"},
    "triaged": {"early_not_campus", "merge"},
    "routing_exception": {"merge"},
    "active": {"late_not_campus", "merge", "close_unverified"},
    "resolved_pending_proof": {"seal_proof"},
    #: ← resolved_pending_proof, the only prior a live-overlay card can have.
    "reopened_for_correction": set(),
}
#: The 32-row table, filled by the four matrix classes, printed at the end.
ROWS = []
PROBE = {"reason": "AC-4 probe: a terminal attempted under a live hold",
         "_actor": {"type": "human", "ref": SEAT}}


def _ambiguous(step):
    """U3 cannot tell the hall from the annex (the journey's `_ambiguous`)."""
    answer = living._confident(step)
    if step == "u3":
        answer["candidates"] = [
            {"entity_ref": HALL, "rank": 1, "score": 0.55},
            {"entity_ref": ANNEX, "rank": 2, "score": 0.50}]
    return answer


def _annexed(step):
    """A confident answer naming the annex, which no `route_to` edge leaves."""
    answer = living._confident(step)
    if step == "u3":
        answer["candidates"] = [
            {"entity_ref": ANNEX, "rank": 1, "score": 0.95},
            {"entity_ref": HALL, "rank": 2, "score": 0.20}]
    return answer


def _mind(answers):
    return worker.Understanding(
        call=lambda step, prompt, on_progress: answers(step),
        prompts_for=living._scripted_prompt,
        model_for=lambda step: ("stub-model", "v0"),
        taxonomy_release="issue-taxonomy/v0",
        window_at=lambda now: "business_hours",
        health=DbProviderHealth(
            lambda: psycopg.connect(db_util.DSN, autocommit=True)))


def _beat(case, *, answers=None, adapter=None, ca=None,
          claimant="fictional-ac4-build"):
    """One beat of the real worker. Every beat anchors under the one local
    authority (`sign`), so the terminal organ's export can verify and its
    hold is the overlay's, never the proof's."""
    out = worker.beat(case.conn, tenant_id=T1,
                      adapter=adapter if adapter is not None
                      else living.FakeWire(),
                      understanding=_mind(answers) if answers else None,
                      sign=case.sign, now=NOW, claimant=claimant,
                      trusted_ca_pem=ca)
    case.assertEqual(out["errors"], {}, out)
    return out


@contextmanager
def _desk_silent(path):
    """C-W19's apparatus (`test_governed_handoff_races.py::_busy_beat`): a
    test connection holds the fake store's write lock, so the desk's lookups
    still read (WAL) and its accept cannot begin — an entry nobody answers."""
    holder = sqlite3.connect(path, isolation_level=None, timeout=0.1)
    try:
        holder.execute("BEGIN IMMEDIATE")
        yield
    finally:
        holder.close()


def _fake(case, refused=()):
    """`test_governed_handoff.cutc_fake`, except the store lives as long as
    the CLASS: the outside-matrix traces read the matrix's own receipts."""
    from packages.spine.triage.handoff_fake import (
        GovernedHandoffFake, initialize_fake_store)
    tmp = tempfile.TemporaryDirectory(prefix="fictional-ac4-handoff-")
    type(case).addClassCleanup(tmp.cleanup)
    store = str(uuid.uuid4())
    path = initialize_fake_store(pathlib.Path(tmp.name).resolve(),
                                 store_uuid=store,
                                 refused_contact_refs=tuple(refused))
    return path, GovernedHandoffFake(path, store_uuid=store)


def _report(case):
    """A member's web report that trips the tripwire: (report, card)."""
    label = uuid.uuid4().hex.translate(str.maketrans("0123456789",
                                                     "ghijklmnop"))
    r = case.client.post("/api/reports", json={
        "content_text": "There is a fire near Loop Hall " + label})
    case.assertEqual(r.status_code, 200, r.text)
    body = r.json()
    case.assertEqual((body["disposition"], body["emergency_redirect"]),
                     ("admitted", True), r.text)
    return body["report_id"], body["card_id"]


def _row(case, sql, *args):
    return case.conn.execute(sql, args).fetchone()


def _tuple(case, card):
    return _row(case, "SELECT base, overlay FROM spine.cards WHERE "
                "tenant_id = %s AND card_id = %s", T1, card)


def _base_work(case, card):
    """Everything the handoff must not touch, read off the rows."""
    c = case.conn
    return {
        "tuple": _row(case, "SELECT base, resolve, protect, prior_terminal, "
                      "stale_pending FROM spine.cards WHERE tenant_id = %s "
                      "AND card_id = %s", T1, card),
        "audiences": c.execute(
            "SELECT audience_idx, status FROM spine.audiences WHERE "
            "tenant_id = %s AND card_id = %s ORDER BY audience_idx",
            (T1, card)).fetchall(),
        "notices": c.execute(
            "SELECT notice_id::text, state FROM spine.notices WHERE "
            "tenant_id = %s AND card_id = %s ORDER BY notice_id",
            (T1, card)).fetchall(),
        "events": c.execute(
            "SELECT seq, literal, encode(row_hash, 'hex') FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s ORDER BY seq",
            (T1, card)).fetchall()}


@lru_cache(maxsize=None)
def _model_exits():
    """Every terminal exit the statespec allows from each nonterminal base
    (and prior), asked of every reachable tuple with a LIVE overlay as if
    the overlay were released: the actions a confirmation would unblock."""
    # ponytail: the explorer's default bounds (one audience, one notice);
    # widen `actions()`'s bounds if a terminal guard ever reads a count.
    acts = actions()
    seen, stack, exits = set(), [INITIAL], {}
    while stack:
        s = stack.pop()
        if s in seen:
            continue
        seen.add(s)
        if s.overlay in OVERLAY_LIVE and s.base not in TERMINALS:
            freed = replace(s, overlay=Overlay.HANDOFF_CONFIRMED)
            key = (s.base.value,
                   s.prior_terminal.value if s.prior_terminal else None)
            exits.setdefault(key, set())
            for a in acts:
                if (not a.overlay_axis and a.guard(freed)
                        and a.effect(freed).base in TERMINALS):
                    exits[key].add(a.name)
        for a in acts:
            if a.guard(s):
                t = a.effect(s)
                if t not in seen:
                    stack.append(t)
    return exits


@lru_cache(maxsize=None)
def _merge_producers():
    """Every string token naming the `merge` action or its `card.merged`
    seal in a product module outside the statespec (the model that
    DECLARES it). Empty means merge has no producer — the fact that makes
    (c) and the merge hold transfer NOT-APPLICABLE rather than passed."""
    # ponytail: a string-token scan — a producer that reaches the action
    # through a constant or a `REFINEMENT` lookup is not seen; an `ast` walk
    # of every `commit_action` call's action argument if one ever does.
    root = pathlib.Path(__file__).resolve().parents[1]
    found = []
    for path in sorted(root.rglob("*.py")):
        rel = path.relative_to(root)
        if rel.parts[0] in ("tests", "statespec"):
            continue
        with open(path, "rb") as f:
            for tok in tokenize.tokenize(f.readline):
                if tok.type == tokenize.STRING and tok.string.strip(
                        "rbuRBU").strip("'\"") in ("merge", "card.merged"):
                    found.append(f"{rel}:{tok.start[0]}")
    return found


def _print_table():
    seen = {(r["phase"], r["outcome"]): r for r in ROWS}
    head = ("phase", "outcome", "(a) deflection sealed",
            "(b) base work preserved", "(c) survive merge",
            "(d) terminals blocked", "(e) page on overdue")
    lines = [" | ".join(head)]
    for outcome in OUTCOMES:
        for phase in PHASES:
            r = seen.get((phase, outcome))
            cells = ([r.get(k, "NOT RUN") for k in "abcde"] if r
                     else ["MISSING"] * 5)
            lines.append(" | ".join([phase, outcome, *cells]))
    print("\nAC4_MATRIX (32 traces = 8 phases x 4 outcomes)\n"
          + "\n".join(lines), flush=True)


def tearDownModule():
    _print_table()


class AC4PublishedLists(unittest.TestCase):
    """The lists against the model, and the merge hold transfer — no database."""

    def test_the_eight_phases_are_the_models_eight(self):
        """Failure mode: the matrix walks a list that is not the model's
        nonterminal set (a phase missed, a terminal walked as a phase)."""
        self.assertEqual(
            PHASES, tuple(b.value for b in Base if b not in TERMINALS),
            "the published eight are not the statespec's eight nonterminal "
            "bases, in its own order")
        self.assertEqual(len(PHASES) * len(OUTCOMES), 32)

    def test_the_terminal_exits_are_the_models(self):
        """Failure mode: (d) attempts a hand-typed list of terminals that has
        drifted from the model — a terminal exit no trace attempts."""
        derived = _model_exits()
        for phase in PHASES:
            prior = ("resolved_pending_proof"
                     if phase == "reopened_for_correction" else None)
            self.assertEqual(EXITS[phase], derived.get((phase, prior), set()),
                             phase)

    def test_MERGE_HOLD_TRANSFER_is_NOT_APPLICABLE_because_merge_has_no_producer(
            self):
        """The sealed lane's `merge hold transfer` (§5.9: a hold "survives
        merged (via transfer)"). NOT APPLICABLE, named: `merge` has no
        production caller on `main` (`test_console_holds.py:95`), so no card
        can be merged and no hold can transfer. This is not a pass. It holds
        only while (1) the scan finds no product module naming the action or
        its seal and (2) the statespec still declares `merge`, gated by the
        live overlay. The day a producer lands, (1) is RED and the trace is
        owed."""
        self.assertEqual(_merge_producers(), [],
                         "a product module now names `merge` or "
                         "`card.merged`: a merge producer may exist, and the "
                         "merge hold transfer trace is OWED, not N/A")
        merge = next(a for a in actions() if a.name == "merge")
        live = replace(INITIAL, overlay=Overlay.CONTACT_ATTEMPTED)
        self.assertFalse(merge.guard(live),
                         "the model lets a card with a live overlay merge")
        self.assertTrue(merge.guard(replace(
            INITIAL, overlay=Overlay.HANDOFF_CONFIRMED)))


class _Matrix:
    """The eight-phase build and the per-trace obligations, shared by the
    four outcome classes. Not a TestCase: each outcome class builds its own
    database and campus in its own `setUpClass`."""

    OUTCOME = None
    _sign_in = living.LivingLoop._sign_in

    def _authority(self):
        """`test_living_loop.py::_authority`, except the local authority
        lives as long as the CLASS (the later traces beat under it too)."""
        from packages.spine.tests.test_proof_export import _generate_local_tsa
        tsa = tempfile.TemporaryDirectory(prefix="fictional-ac4-tsa-")
        type(self).addClassCleanup(tsa.cleanup)
        _generate_local_tsa(tsa.name)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa.name})
        with open(os.path.join(tsa.name, "ca.crt"), "rb") as f:
            return sign, f.read()

    # ── the campus ──────────────────────────────────────────────────────
    @classmethod
    def _campus(cls):
        """The living loop's campus (`prepare_living_campus`), its on-call
        seat (C-W15's fixture row; no route configures on-call), and nothing
        else. The standing artifact is ratified in the test, through its
        route, after the graph release it binds is in place."""
        living.prepare_living_campus(cls)
        cls.conn.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, 'fictional-ac4-oncall')", (T1,))

    # ── the build: eight cards, one per phase ───────────────────────────
    def _build_phases(self):
        """Each card by the product's own transitions; returns
        {phase: (report, card)}. Cards that a later understanding beat
        would carry on are born only after the last such beat."""
        cls = type(self)
        sign, cls.ca = self._authority()
        cls.sign = staticmethod(sign)  # a function on a class would bind
        made = {}
        made["routing_exception"] = _report(self)
        _beat(self, answers=_annexed)
        made["active"] = _report(self)
        made["resolved_pending_proof"] = _report(self)
        made["reopened_for_correction"] = _report(self)
        _beat(self, answers=living._confident)
        self._to_the_gate([made["resolved_pending_proof"][1],
                           made["reopened_for_correction"][1]])
        self.terminal_held = _beat(self, ca=self.ca)["terminal"]
        self._sign_in()
        reopened = self.client.post(
            f"/api/console/cards/{made['reopened_for_correction'][1]}/reopen",
            json={"reason": "AC-4: a harm found while the proof was sealing"})
        self.assertEqual(reopened.status_code, 200, reopened.text)
        made["triage_review"] = _report(self)
        made["triaged"] = _report(self)
        _beat(self, answers=_ambiguous)
        self._sign_in()
        ratified = self.client.post(
            f"/api/console/cards/{made['triaged'][1]}/ratify", json={
                "issue_class": "utility.electric_power", "entity_ref": HALL,
                "urgency": "urgent", "safety_adjacent": True,
                "reason": "AC-4: the desk reads the hall as the place"})
        self.assertEqual(ratified.status_code, 200, ratified.text)
        made["understanding"] = _report(self)
        enter_understanding(self.conn, tenant_id=T1,
                            card_id=made["understanding"][1])
        made["received"] = _report(self)
        got = {phase: _tuple(self, card) for phase, (_, card) in made.items()}
        self.assertEqual(got, {p: (p, "engaged") for p in PHASES},
                         "FIXTURE: a phase was not reached by the product")
        return made

    def _to_the_gate(self, cards):
        """`test_living_loop.py::_to_the_gate`'s walk, for these cards at
        once: every human act a route; the CMMS close through `record_poll`."""
        from packages.spine.workorder.contract import PollResult
        from packages.spine.workorder.store import record_poll
        notices = {}
        for card in cards:
            row = _row(self, "SELECT notice_id::text FROM spine.notices "
                       "WHERE tenant_id = %s AND card_id = %s", T1, card)
            self.assertIsNotNone(row, f"FIXTURE: no notice drafted on {card}")
            notices[card] = row[0]
        self._sign_in()
        for notice in notices.values():
            r = self.client.post(f"/api/console/notices/{notice}/approve",
                                 json={"reason": "the hall must be told"})
            self.assertEqual(r.status_code, 200, r.text)
        _beat(self)
        for card, notice in notices.items():
            r = self.client.post(f"/api/console/notices/{notice}/resolve",
                                 json={"reason": "the fire is out"})
            self.assertEqual(r.status_code, 200, r.text)
            r = self.client.post(f"/api/console/cards/{card}/assign",
                                 json={"assignee_ref": SEAT,
                                       "ack_minutes": 30})
            self.assertEqual(r.status_code, 200, r.text)
            r = self.client.post(
                f"/api/console/assignments/{r.json()['assignment_id']}"
                "/acknowledge", json={})
            self.assertEqual(r.status_code, 200, r.text)
            (wo_id,) = _row(self, "SELECT wo_id::text FROM spine.work_orders "
                            "WHERE tenant_id = %s AND card_id = %s",
                            T1, card)
            record_poll(self.conn, tenant_id=T1, wo_id=wo_id,
                        result=PollResult(their_ref=wo_id, status="closed"))
        for task in self.client.get("/api/console/stale").json()["tasks"]:
            if task["card_id"] in cards:
                r = self.client.post(
                    f"/api/console/stale/{task['task_id']}/resolve",
                    json={"reason": "assigned and acknowledged at the seat"})
                self.assertEqual(r.status_code, 200, r.text)
        for card in cards:
            r = self.client.post(
                f"/api/console/cards/{card}/attest-verification", json={
                    "reason_code":
                        "effect_requires_instrumented_or_regulated_test",
                    "evidence": "the alarm panel was tested and reads clear",
                    "override_reason": "proven on the panel, not by asking"})
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(
                _row(self, "SELECT base, resolve, protect FROM spine.cards "
                     "WHERE tenant_id = %s AND card_id = %s", T1, card),
                ("active", "verified_resolved", "protect_complete"),
                "FIXTURE: the walk did not reach the gate")

    def _render_all(self, made):
        """The standing artifact ratified through its route (and folded), then
        the deflection rendered on every card standing in its phase, then
        folded; returns {phase: base work before the handoff}.

        RATIFIED HERE, AFTER THE BUILD, AND THAT ORDER IS A FINDING: the
        ratification proof `emergency_handoff.artifact_ratified` is sealed
        with no card, the export is the whole campus chain, and the verifier
        refuses a card-less event (`coverage`), so on a campus that has
        ratified a standing artifact the terminal organ holds every pending
        card at `coverage` and none can reach `resolved` (measured in this
        module's first run). Ratifying first would hide the overlay's own
        hold on `seal_proof` behind that one."""
        gh.cutc_ratify(self, contacts=LADDER)
        for phase, (report, card) in made.items():
            r = self.client.post(f"/api/reports/{report}/deflection-rendered")
            self.assertEqual((r.status_code, r.json()),
                             (200, {"sealed": True, "already_sealed": False}),
                             phase)
        fold_staging(self.conn, tenant_id=T1)
        return {phase: _base_work(self, card)
                for phase, (_, card) in made.items()}

    # ── the five obligations ────────────────────────────────────────────
    def _cell(self, row, key, check):
        with self.subTest(phase=row["phase"], outcome=row["outcome"],
                          obligation=key):
            row[key] = "FAIL"
            row[key] = check() or "PASS"

    def _a_sealed(self, report, card):
        rows = gh.handoff_chain(self, "redirect.deflection_sealed", card=card)
        self.assertEqual(len(rows), 1, "the deflection was sealed twice")
        self.assertEqual(rows[0][2:5], (
            "system_job", "member_web_surface",
            {"surface": "member_web", "report_ref": report}))
        return "PASS (1 seal, chain verified)"

    def _b_preserved(self, before, card):
        after = _base_work(self, card)
        for key in ("tuple", "audiences", "notices"):
            self.assertEqual(after[key], before[key], key)
        self.assertEqual(after["events"][:len(before["events"])],
                         before["events"], "a seal before the render moved")
        since = sorted({lit for _, lit, _ in after["events"][
            len(before["events"]):]})
        self.assertEqual([lit for lit in since if not
                          lit.startswith(("redirect.", "page."))], [],
                         f"the handoff did base work: {since}")

    def _c_merge(self, phase):
        self.assertEqual(_merge_producers(), [],
                         "a merge producer may now exist: (c) is OWED")
        if "merge" in EXITS[phase]:
            return "N/A (merge has no producer; test_console_holds.py:95)"
        return "N/A (no producer; the model allows no merge from here)"

    def _d_refused(self, phase, card):
        """Every terminal exit the model allows from the phase, attempted
        under the live overlay: refused, the overlay among the holds."""
        self._sign_in()
        for action in sorted(EXITS[phase]):
            if action == "early_not_campus":
                r = self.client.post(f"/api/console/cards/{card}/not-campus",
                                     json={"reason": PROBE["reason"]})
                self.assertEqual(r.status_code, 409, r.text)
                self.assertIn("emergency overlay is still live",
                              r.json()["detail"])
            else:
                with self.assertRaises(ActionRefused, msg=action) as got:
                    commit_action(self.conn, T1, card, action, dict(PROBE))
                self.assertIn("overlay", got.exception.holds, action)
        if phase == "resolved_pending_proof":
            # THE PRODUCER'S OWN REFUSAL: the terminal organ, with the
            # local authority, held this card at `guard` on `seal_proof`.
            self.assertIn({"card_id": card, "layer": "guard",
                           "detail": "seal_proof"},
                          self.terminal_held["held"], self.terminal_held)
        if phase == "reopened_for_correction":
            self.assertEqual(_row(self, "SELECT prior_terminal FROM "
                                  "spine.cards WHERE tenant_id = %s AND "
                                  "card_id = %s", T1, card)[0],
                             "resolved_pending_proof")
        holds = read_holds(self.conn, tenant_id=T1, card_id=card)
        self.assertIn(holds.overlay, holds.live_overlays)
        self.assertEqual(_tuple(self, card)[0], phase, "a terminal committed")
        if not EXITS[phase]:
            return ("N/A (model: no terminal exit from reopened_for_"
                    "correction <- resolved_pending_proof); hold live")
        return f"PASS ({len(EXITS[phase])} refused)"

    def _released(self, card):
        holds = read_holds(self.conn, tenant_id=T1, card_id=card)
        self.assertEqual(holds.overlay, "handoff_confirmed")
        self.assertNotIn(holds.overlay, holds.live_overlays)

    def _e_paged(self, card, owed):
        episode = gh.cutc_episode(self, card)
        pages = [p for p in gh.cutc_pages(self) if p["card_id"] == card]
        if not owed:
            self.assertEqual((pages, episode["page_id"]), ([], None))
            return "PASS (not owed: confirmed inside the clock; no page)"
        self.assertEqual(len(pages), 1, pages)
        self.assertEqual((pages[0]["subject_id"], episode["page_id"],
                          episode["page_status"]),
                         (episode["episode_id"], pages[0]["page_id"],
                          "recorded_seam"))
        sealed = gh.handoff_chain(self, "page.sent", card=card)
        self.assertEqual([r[4]["page_id"] for r in sealed],
                         [pages[0]["page_id"]])
        return f"PASS (paged, sealed: {owed})"

    def _confirm(self, card, episode=True):
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/handoff-confirmed",
                             json=gh.CUTC_CONFIRM)
        self.assertEqual(r.status_code, 200, r.text)
        if episode:
            self.assertEqual(gh.cutc_episode(self, card)["phase"],
                             "human_confirmed")

    def _until(self, fake, claimant, done, what, bound=150):
        """Beat until `done()` (a read of the rows) holds; the bound is a
        failure that says so. The waits are the product's own: the 60-s
        cadence and the start cap's 70-s window."""
        deadline = time.monotonic() + bound
        outs = []
        while time.monotonic() < deadline:
            outs.append(gh.cutc_organ(_beat(self, adapter=fake,
                                            claimant=claimant)))
            if done():
                return outs
            time.sleep(2)
        self.fail(f"bound reached: {what} did not hold within {bound} s; "
                  f"organ reports {outs[-3:]}")

    def _attempts(self, card):
        return [(a["contact_index"], a["status"], a["outcome"])
                for a in gh.cutc_attempts(self, card)]

    # ── the matrix, for this class's outcome ────────────────────────────
    # ponytail: one method per outcome, so a red in the build hides the eight
    # traces after it (the journey's own note); split per phase, each on its
    # own campus, only if a red ever needs the rest measured in the same run.
    def _run_matrix(self):
        started = time.monotonic()
        made = self._build_phases()
        built = time.monotonic()
        before = self._render_all(made)
        rows = {phase: {"phase": phase, "outcome": self.OUTCOME}
                for phase in PHASES}
        ROWS.extend(rows[p] for p in PHASES)
        cls = type(self)
        cls.made, cls.rows = made, rows
        owed = self._drive(made)
        for phase in PHASES:
            report, card = made[phase]
            row = rows[phase]
            self._cell(row, "a", lambda: self._a_sealed(report, card))
            self._cell(row, "b", lambda: self._b_preserved(before[phase],
                                                           card))
            self._cell(row, "c", lambda: self._c_merge(phase))
            self._cell(row, "e", lambda: self._e_paged(card, owed))
        print(f"AC4_WALL {self.OUTCOME}: build {built - started:.1f}s, "
              f"handoff and obligations {time.monotonic() - built:.1f}s",
              flush=True)

    def _d_all(self, made):
        for phase in PHASES:
            self._cell(self.rows[phase], "d",
                       lambda: self._d_refused(phase, made[phase][1]))


class AC4AckOnFirstContact(_Matrix, unittest.TestCase):
    """Outcome 1 — the first rung accepts in the first beat."""

    OUTCOME = "ack_first_contact"

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls._campus()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _drive(self, made):
        cards = [card for _, card in made.values()]
        self.path, self.fake = _fake(self)
        type(self).fake_path, type(self).fake_obj = self.path, self.fake
        _beat(self, adapter=self.fake, claimant="fictional-ac4-first")
        for card in cards:
            self.assertEqual(self._attempts(card), [(0, "observed", "accepted")])
            self.assertEqual(gh.cutc_episode(self, card)["phase"],
                             "awaiting_human")
        self._d_all(made)
        for card in cards:
            self._confirm(card)
            self._released(card)
        fold_staging(self.conn, tenant_id=T1)
        self.assertEqual(gh.cutc_store(self.path, T1)[1], {"accepted": 8},
                         "a second rung was tried after a first-contact ack")
        return None

    def test_a_the_eight_phases_on_FIRST_CONTACT(self):
        self._run_matrix()

    def test_b_FX2_FIRES_INSIDE_THE_SEEDED_CLOCK_and_SEALS_A_VALID_STANDING_ARTIFACT(
            self):
        """FX-2, the D-057 paired leg, both halves in ONE trace per card.

        Failure modes: a handoff that fires late is credited as on time; a
        handoff that fires on time names an artifact that is not the valid,
        sealed standing authority (or one whose proof is not yet in the
        chain). Measured apart, each half can pass while the pair fails."""
        made = getattr(type(self), "made", None)
        self.assertIsNotNone(made, "test_a did not build the eight phases")
        head = _row(self, "SELECT artifact_id::text FROM "
                    "spine.emergency_handoff_heads WHERE tenant_id = %s",
                    T1)[0]
        gh.handoff_login(self)
        read = self.client.get(
            f"/api/console/emergency-handoff/artifacts/{head}").json()
        proof = gh.handoff_chain(self, "emergency_handoff.artifact_ratified",
                                 artifact=head)
        for phase, (_, card) in made.items():
            with self.subTest(phase=phase):
                [fact] = [r for r in gh.handoff_chain(
                    self, "redirect.contact_attempted", card=card)
                    if r[4].get("variant") == "governed_staff_fake"]
                payload = fact[4]
                origin, due, met = _row(
                    self, "SELECT h.origin_at, h.first_due_at, "
                    "a.entry_at <= h.first_due_at FROM spine.emergency_"
                    "handoffs h JOIN spine.emergency_handoff_attempts a ON "
                    "(a.tenant_id, a.episode_id) = (h.tenant_id, "
                    "h.episode_id) WHERE h.tenant_id = %s AND h.card_id = %s",
                    T1, card)
                self.assertEqual(
                    (payload["variant"], payload["first_deadline_met"], met,
                     (due - origin).total_seconds(),
                     payload["artifact_id"], payload["artifact_sha256"],
                     read["effective_status"], read["proof_status"],
                     len(proof), proof[0][0] < fact[0]),
                    ("governed_staff_fake", True, True, 60.0,
                     head, read["artifact_sha256"], "valid", "sealed",
                     1, True))

    def test_c_a_DUPLICATE_HANDOFF_RECEIPT_is_refused_or_idempotent(self):
        """The sealed lane's `duplicate receipt`, on the human's side and the
        desk's. Failure modes: a second confirmation re-seals (two
        `redirect.handoff_confirmed`); a replayed desk receipt is recorded as
        a second outcome or a second contact; the store accepts a second
        receipt on an observed attempt."""
        made = getattr(type(self), "made", None)
        self.assertIsNotNone(made, "test_a did not build the eight phases")
        _, card = made["received"]
        self._sign_in()
        again = self.client.post(
            f"/api/console/cards/{card}/handoff-confirmed",
            json={"reason": "a second named human, the same handoff"})
        self.assertEqual(again.status_code, 409, again.text)
        self.assertIn("handoff_confirmed", again.json()["detail"])
        fold_staging(self.conn, tenant_id=T1)
        self.assertEqual(len(gh.handoff_chain(
            self, "redirect.handoff_confirmed", card=card)), 1)
        self.assertEqual(gh.cutc_operations(self, card).count(
            "human_confirmed"), 1)
        # the desk's side: the exact request replayed to the fake's store
        [attempt] = gh.cutc_attempts(self, card)
        with closing(sqlite3.connect(type(self).fake_path)) as store:
            request, receipt = store.execute(
                "SELECT request, receipt FROM receipts WHERE attempt_id = ?",
                (attempt["attempt_id"],)).fetchone()
        receipt = json.loads(receipt)
        entry = dict(receipt["entry"])
        entry.pop("backend_decided_at")
        replay = type(self).fake_obj.accept(bytes(request),
                                            entry=gh.handoff_bytes(entry))
        self.assertEqual((replay.status, replay.replay, replay.receipt),
                         ("accepted", True, receipt))
        _beat(self, adapter=type(self).fake_obj, claimant="fictional-ac4-dup")
        [after] = gh.cutc_attempts(self, card)
        self.assertEqual((after["status"], after["receipt_sha256"]),
                         ("observed", attempt["receipt_sha256"]))
        self.assertEqual(len(gh.cutc_governed(self, card)), 1)
        receipts, calls = gh.cutc_store(type(self).fake_path, T1)
        self.assertEqual((len([r for r in receipts if r["request"]["attempt_id"]
                               == attempt["attempt_id"]]), calls.get("replay")),
                         (1, 1))
        # a SECOND, different receipt for the observed attempt (a refusal
        # probe: it raises, so it writes nothing)
        with gh.handoff_named(self, "eh_attempt_immutable"):
            self.conn.execute(
                "UPDATE spine.emergency_handoff_attempts SET receipt_snapshot "
                "= jsonb_set(receipt_snapshot, '{outcome}', '\"refused\"') "
                "WHERE tenant_id = %s AND attempt_id = %s",
                (T1, attempt["attempt_id"]))

    def test_d_PREMATURE_TERMINALIZATION_is_refused_until_the_human_confirms(
            self):
        """The `test_console_holds.py:716` shape on a real member's card.
        Failure modes: a terminal commits while the overlay is `engaged` or
        `contact_attempted`; the refusal names some other hold; the store's
        own CHECK is gone behind the engine; a confirmed card still cannot
        close (a hold that never releases is its own failure)."""
        report, card = _report(self)
        self._sign_in()
        dispose = f"/api/console/cards/{card}/not-campus"
        for overlay in ("engaged", "contact_attempted"):
            if overlay == "contact_attempted":
                r = self.client.post(
                    f"/api/reports/{report}/deflection-rendered")
                self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(_tuple(self, card), ("received", overlay))
            r = self.client.post(dispose, json={"reason": PROBE["reason"]})
            self.assertEqual(r.status_code, 409, r.text)
            self.assertIn("emergency overlay is still live",
                          r.json()["detail"])
            with self.assertRaises(ActionRefused) as got:
                commit_action(self.conn, T1, card, "early_not_campus",
                              dict(PROBE))
            self.assertEqual(got.exception.holds, ("overlay",))
            with self.assertRaises(psycopg.errors.CheckViolation) as wall:
                self.conn.execute(
                    "UPDATE spine.cards SET base = 'closed_not_campus' "
                    "WHERE tenant_id = %s AND card_id = %s", (T1, card))
            self.assertEqual(wall.exception.diag.constraint_name,
                             "overlay_blocks_terminals")
        self._confirm(card, episode=False)
        r = self.client.post(dispose, json={"reason": "the city's building"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(_tuple(self, card),
                         ("closed_not_campus", "handoff_confirmed"))
        fold_staging(self.conn, tenant_id=T1)
        [confirmed] = gh.handoff_chain(self, "redirect.handoff_confirmed",
                                       card=card)
        [disposed] = gh.handoff_chain(self, "report.dispositioned", card=card)
        self.assertLess(confirmed[0], disposed[0])


class AC4AckAfterRetry(_Matrix, unittest.TestCase):
    """Outcome 2 — the first rung's store does not answer the first entry;
    the same rung is retried after reconciliation and accepts."""

    OUTCOME = "ack_after_retry"

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls._campus()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _drive(self, made):
        cards = [card for _, card in made.values()]
        path, fake = _fake(self)
        with _desk_silent(path):
            _beat(self, adapter=fake, claimant="fictional-ac4-retry")
        for card in cards:
            episode = gh.cutc_episode(self, card)
            self.assertEqual(
                (episode["phase"], episode["manual_reason"],
                 episode["recovery_pending"],
                 [(a["contact_index"], a["status"], a["actual_result_kind"],
                   a["outbox"]["state"]) for a in gh.cutc_attempts(self, card)]),
                ("manual_required", "backend_unavailable", True,
                 [(0, "prepared", "unavailable", "reconcile")]))
        self.assertEqual(gh.cutc_store(path, T1), ([], {}))
        self._d_all(made)
        gh.cutc_leases_expired(self)
        self._until(fake, "fictional-ac4-retry",
                    lambda: all(self._attempts(c) == [(0, "observed",
                                                       "accepted")]
                                for c in cards),
                    "every card's first rung accepted on its retry")
        receipts, calls = gh.cutc_store(path, T1)
        self.assertEqual((sorted(r["entry"]["lease_generation"]
                                 for r in receipts), calls),
                         ([2] * 8, {"accepted": 8}))
        for card in cards:
            ops = gh.cutc_operations(self, card)
            for op in ("recovery_completed", "seam_restored",
                       "lease_reclaimed"):
                self.assertIn(op, ops, card)
            self._confirm(card)
            self._released(card)
        fold_staging(self.conn, tenant_id=T1)
        return "the busy rung made the episode manual"

    def test_a_the_eight_phases_ACKNOWLEDGED_AFTER_RETRY(self):
        self._run_matrix()


class AC4EscalatedToTheNextRung(_Matrix, unittest.TestCase):
    """Outcome 3 — the first rung refuses; the ladder advances on its
    cadence and the second rung accepts."""

    OUTCOME = "escalated_next_rung"

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls._campus()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _drive(self, made):
        cards = [card for _, card in made.values()]
        path, fake = _fake(self, refused=(gh.CUTC_DESK["contact_ref"],))
        _beat(self, adapter=fake, claimant="fictional-ac4-ladder")
        for card in cards:
            self.assertEqual(self._attempts(card), [(0, "observed", "refused")])
        self._d_all(made)
        for card in cards:
            gh.cutc_after_entry(self, gh.cutc_attempts(self, card)[0]
                                ["attempt_id"])
        self._until(fake, "fictional-ac4-ladder",
                    lambda: all(self._attempts(c) == [
                        (0, "observed", "refused"), (1, "observed",
                                                     "accepted")]
                                for c in cards),
                    "every card's second rung accepted")
        self.assertEqual(gh.cutc_store(path, T1)[1],
                         {"refused": 8, "accepted": 8})
        for card in cards:
            self.assertEqual([f["data"]["new_index"] for f in
                              gh.cutc_facts(self, card)
                              if f["operation"] == "contact_advanced"], [1])
            self._confirm(card)
            self._released(card)
        fold_staging(self.conn, tenant_id=T1)
        return "the escalation crossed the first clock"

    def test_a_the_eight_phases_ESCALATED_TO_THE_NEXT_RUNG(self):
        self._run_matrix()


class AC4UnconfirmedPastTheClock(_Matrix, unittest.TestCase):
    """Outcome 4 — no rung accepts and no human confirms; the seeded clock
    passes. Also the manual-path exhaustion and the safety-desk failure,
    which share its clock."""

    OUTCOME = "unconfirmed_past_clock"
    _second_tenant = gh.GovernedHandoffCutBRemaining._second_tenant

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls._campus()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _desk_down_begins(self):
        """The safety-desk failure's own campus (C-W2's second-campus copy of
        the seed graph and seat): one card, its desk's store busy for the
        first beat. Finished by test_c, after the shared clock."""
        campus = self._second_tenant()
        with gh.cutc_on(self, campus):
            self.conn.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, 'fictional-ac4-desk-oncall')", (campus,))
            gh.cutc_ratify(self, contacts=LADDER)
            _, card = gh.cutc_card(self)
            path, fake = _fake(self)
            with _desk_silent(path):
                first = gh.cutc_organ(gh.cutc_beat(self, fake,
                                                   "fictional-ac4-desk"))
            episode = gh.cutc_episode(self, card)
        type(self).desk = (campus, card, path, fake, first, (
            episode["phase"], episode["manual_reason"],
            episode["recovery_pending"], episode["page_status"]))

    def _drive(self, made):
        self._desk_down_begins()
        cards = [card for _, card in made.values()]
        path, fake = _fake(self, refused=tuple(
            c["contact_ref"] for c in LADDER))
        type(self).fake_path, type(self).fake_obj = path, fake
        _beat(self, adapter=fake, claimant="fictional-ac4-clock")
        for card in cards:
            self.assertEqual(self._attempts(card), [(0, "observed", "refused")])
            self.assertEqual(gh.cutc_pages(self), [],
                             "a page before the clock was owed")
        gh.cutc_until(self, "SELECT bool_and(clock_timestamp() > first_due_at "
                      "AND clock_timestamp() > (SELECT max(entry_at) + "
                      "interval '60 seconds' FROM spine.emergency_handoff_"
                      "attempts a WHERE a.tenant_id = h.tenant_id)) FROM "
                      "spine.emergency_handoffs h WHERE tenant_id = %s",
                      (T1,), 90, "the seeded first clock on every card")
        self._until(fake, "fictional-ac4-clock",
                    lambda: all(self._attempts(c) == [
                        (0, "observed", "refused"), (1, "observed",
                                                     "refused")]
                                for c in cards),
                    "every card's second rung tried")
        fold_staging(self.conn, tenant_id=T1)
        for card in cards:
            episode = gh.cutc_episode(self, card)
            self.assertIsNotNone(episode["first_deadline_missed_at"])
            self.assertNotEqual(episode["phase"], "human_confirmed")
            self.assertEqual(gh.cutc_operations(self, card).count(
                "deadline_missed"), 1)
        self._d_all(made)
        return "the seeded clock passed unconfirmed"

    def test_a_the_eight_phases_UNCONFIRMED_PAST_THE_CLOCK(self):
        self._run_matrix()

    def test_b_MANUAL_PATH_EXHAUSTION_ends_the_ladder_and_the_card_stays_paged_and_held(
            self):
        """The sealed lane's `manual exhaustion` (C-W2,
        `test_governed_handoff.py:3410`, made a trace on all eight phases).
        Failure modes: the ladder never ends, ends before its last rung, or
        ends and releases the hold or leaves the episode unpaged. Under the
        seeded 60/60 clocks the page is always owed by the first clock
        before the ladder can exhaust (one page per subject ever,
        `page_one_per_subject`); exhaustion keeps it, it does not add one."""
        made = getattr(type(self), "made", None)
        self.assertIsNotNone(made, "test_a did not build the eight phases")
        cards = [card for _, card in made.values()]
        for card in cards:
            gh.cutc_after_entry(self, gh.cutc_attempts(self, card)[1]
                                ["attempt_id"])
        _beat(self, adapter=type(self).fake_obj, claimant="fictional-ac4-out")
        fold_staging(self.conn, tenant_id=T1)
        self.assertEqual(gh.cutc_store(type(self).fake_path, T1)[1],
                         {"refused": 16})
        for phase, (_, card) in made.items():
            with self.subTest(phase=phase):
                episode = gh.cutc_episode(self, card)
                self.assertEqual((episode["phase"], episode["manual_reason"],
                                  episode["page_status"]),
                                 ("manual_required", "ladder_exhausted",
                                  "recorded_seam"))
                self.assertEqual(len(gh.handoff_chain(self, "page.sent",
                                                      card=card)), 1)
                self.assertEqual(_tuple(self, card), (phase,
                                                      "contact_attempted"))
                if EXITS[phase]:
                    action = sorted(EXITS[phase])[-1]
                    with self.assertRaises(ActionRefused) as got:
                        commit_action(self.conn, T1, card, action,
                                      dict(PROBE))
                    self.assertIn("overlay", got.exception.holds)

    def test_c_SAFETY_DESK_FAILURE_pages_records_the_miss_and_holds(self):
        """The sealed lane's `desk failure`: the safety desk's own store does
        not answer the first entry, nor the retry after the first clock.
        Failure modes: the silence is read as delivered or as `not entered`
        and re-sent blind; nobody is paged; the clock's miss is not recorded;
        something is received; the hold releases.

        **ASSERTED:** the first unanswered entry makes the episode
        `manual_required/backend_unavailable` with recovery owed and pages
        the on-call human at once; the retry after the clock is entered once
        and answered by nothing; the clock's miss is recorded once; no
        receipt, no governed contact fact, one page ever; the card held.

        **NOT ASSERTED — A PRODUCT GAP, reported, not invented:** after the
        SECOND unanswered entry the episode does not go manual again. The
        fence writes the same `actual_result_kind='unavailable'` /
        `accept_result` the first entry wrote (`triage/handoff.py`, `_enter`),
        and 0127's `eh_attempt_guard` returns a row NOT DISTINCT from the old
        one unchanged (`IF NEW IS NOT DISTINCT FROM OLD THEN RETURN NEW`), so
        the repeat is recorded nowhere: the episode reads as its restore left
        it, and the outbox stays `claimed` until its lease expires. The state
        is printed (`AC4_DESK_FAILURE`) for the report, never asserted.
        The stale-page arm (`page.stale_escalated`, `cascade:
        none_configured`) needs the 30-minute ack clock and is cited, not run
        (module docstring)."""
        desk = getattr(type(self), "desk", None)
        self.assertIsNotNone(desk, "test_a did not begin the desk failure")
        campus, card, path, fake, first, after_first = desk
        self.assertEqual(after_first, ("manual_required", "backend_unavailable",
                                       True, "recorded_seam"),
                         "the first unanswered entry was not made manual "
                         "and paged")
        self.assertEqual((first["entered"], first["unknown"],
                          first["pages"]["sent"]), (1, 1, 1), first)
        with gh.cutc_on(self, campus):
            gh.cutc_until(self, "SELECT clock_timestamp() > first_due_at "
                          "FROM spine.emergency_handoffs WHERE tenant_id = %s "
                          "AND card_id = %s", (campus, card), 90,
                          "the desk failure's first clock")
            gh.cutc_leases_expired(self, [campus])
            with _desk_silent(path):
                second = gh.cutc_organ(gh.cutc_beat(self, fake,
                                                    "fictional-ac4-desk"))
            fold_staging(self.conn, tenant_id=campus)
            episode = gh.cutc_episode(self, card)
            attempts = gh.cutc_attempts(self, card)
            print("AC4_DESK_FAILURE after the second unanswered entry: "
                  + json.dumps({
                      "episode": [episode["phase"], episode["manual_reason"],
                                  episode["recovery_pending"]],
                      "attempts": [[a["contact_index"], a["status"],
                                    a["actual_result_kind"],
                                    a["outbox"]["state"],
                                    a["outbox"]["lease_generation"]]
                                   for a in attempts],
                      "organ": {k: second[k] for k in (
                          "recovered", "restored", "claimed", "entered",
                          "unknown", "deadline_missed", "manual")}}),
                  flush=True)
            self.assertEqual((second["entered"], second["unknown"],
                              second["accepted"], second["refused"]),
                             (1, 1, 0, 0), second)
            self.assertIsNotNone(episode["first_deadline_missed_at"])
            ops = gh.cutc_operations(self, card)
            self.assertEqual(ops.count("deadline_missed"), 1, ops)
            self.assertEqual([(a["contact_index"], a["status"])
                              for a in attempts], [(0, "prepared")])
            self.assertEqual(gh.cutc_store(path, campus), ([], {}))
            self.assertEqual(gh.cutc_governed(self, card), [])
            self.assertEqual(len(gh.handoff_chain(self, "page.sent",
                                                  card=card)), 1)
            self.assertEqual(episode["page_status"], "recorded_seam")
            self.assertEqual(self.conn.execute(
                "SELECT base, overlay FROM spine.cards WHERE tenant_id = %s "
                "AND card_id = %s", (campus, card)).fetchone(),
                ("received", "contact_attempted"))
            with self.assertRaises(ActionRefused) as got:
                commit_action(self.conn, campus, card, "early_not_campus",
                              dict(PROBE))
            self.assertEqual(got.exception.holds, ("overlay",))

if __name__ == "__main__":
    unittest.main()
