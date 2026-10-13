"""AC-15 — THE WORST-NIGHT COMPOSITION TRACE, built to exactly the published list.

**THE MANDATE.** Ruling 242 builds the trace; ruling 200 binds it to "exactly
the published list". The list is `exchange/FLOOR-ENUMERATIONS.md` §AC-15 (the
founder lane's `:104`, published by the hand under ruling 257): ELEVEN named
perturbations, SIXTEEN invariant assertions, THREE interleavings. The ratified
row is `exchange/MERGED_FLOORS_PROPOSAL.md:67` ("3 deterministic boundary
interleavings ... × 16 explicit invariant assertions = 48/48, zero waived");
the incident is GROUNDWORK.md's AC-15 (the multi-week synthetic incident traced
through §5.9 with every cure armed). The sealed lane's 120 randomized replays
in three kill-window strata are SEALED — PENDING and are NOT built here.

**WHAT 48 COUNTS, defined because 3 × 11 × 16 is not 48.** One named
assertion per (interleaving × invariant): 3 × 16. A slot is MEASURED when, in
that interleaving, its helper examined at least one real subject after a
perturbation that has a producer on main (or failed while doing so). A slot is
NOT-APPLICABLE BY CITATION when every perturbation that could exercise it has
no producer on main — and then its check is a LIVE one, never a vacuous pass:
the production tree (`packages/spine`, outside `tests/` and `statespec/`) is
scanned for the literal a producer would seal and must hold none, the literal
must stand in the closed table (`spine.event_literals`), and the trace's own
record must carry zero of it. The day a producer lands, that check goes RED and
the slot must be measured. The module prints its tally last:
"48 named assertions: N measured, M not-applicable by citation".

**THE THREE INTERLEAVINGS.** Each perturbation that has a producer is injected
relative to the guard that has to bite it, by a wrapper around the production
function that IS that guard, inside a real worker beat: BEFORE — the
perturbation commits before the guard reads; AT — it commits after the guard's
read and before its decision lands; AFTER — it commits once the guard's act has
returned. One database per interleaving; the three classes are independent.

| perturbation | the guard | BEFORE / AT / AFTER |
|---|---|---|
| model brownout | the durable provider breaker's open boundary (`BREAKER["min_samples"]` failures) | min_samples−1 / min_samples / min_samples+1 failures recorded before the card's pass |
| mid-incident graph release | routing's read of the release in force (`route/resolve.py::_release_in_force`, inside the `ratified` organ) | ratified before that read / after the read, before routing commits / after the organ routed and drafted |
| SIS incident | the send's resolution of the SIGNED audience (`notify/send.py::run_send` at the mint, `_drive_queued` at the drive) | the mirror poisoned before the mint / between mint and drive / after the send |
| elevated CMMS push | the work-order organ's elevated read (`worker.py::_draft_work_orders` set read and its `_card_is_elevated` belt) | elevated before the set read / between the set read and the belt / after the draft returns |
| late guidance harm | the terminal commit (`worker.py::_terminal`) | the harm correction posted before the terminal beat / inside it, after the fold, before the organ reads / after the card resolved |

The trace's order is causal, not the list's: the brownout parks the incident's
card for a named human, whose ratification is carried by the `ratified` organ
across the graph release; the poisoned SIS mirror meets the send; a second,
elevated report meets the work-order organ; and the harm is found at the
terminal. Every perturbation of the list is named at its place in the run.

**NOT APPLICABLE ON MAIN, each by its citation and the literal looked for**
(confirmed by this maker's own grep, recorded in its report, and re-checked
live by `_not_applicable` on every run):

  * duplicate merge — `card.merged`; the statespec's `merge` action has no
    production caller of `commit_action` (REFINEMENT routes the seal, so the
    action name is scanned too);
  * in-cadence restore — `restore.performed`, `anchor.superseded`: no restore
    performer exists;
  * in-gap shred — `retention.shredded`: `store/envelope.py::shred_envelope`
    is the destruction primitive, with no production caller, and its own
    docstring says the seal lands at the retention slice; with no restore there
    is no gap for it to sit in;
  * in-gap legal hold — `retention.hold_placed`, `retention.hold_lifted`;
  * near-clock correction — `correction.reach_expired`,
    `retention.clock_paused`, `retention.clock_resumed`: the reach-ref
    retention clock is unbuilt (`notify/confession.py`'s C2/D-034 note), so a
    correction has no clock to be near;
  * exit with hold plus in-flight discovery — `retention.exit_accounting`: no
    tenant-exit ceremony exists.

And so seven invariants are not-applicable by citation — shred parity and
hold parity before clocks (no restore, shred or hold), correct `reach_expired`
(no reach clock), stayed-key accounting and no self-notarized spoliation (no
exit ceremony), oldest-clock inheritance and emergency-hold transfer (no merge).

**THE H-5 CO-GATE BINDS THE TRACE.** Every card's state is read from its rows
(`route/apply.py::_real_state`, the engine's own reader) after every act; at
the end each observed state is held to the explorer's invariants (I1–I7, zero
violations) and each observed step must be a lawful path in the statespec's own
`actions()` — `test_statespec`'s `_walk`, searched rather than scripted.

**THE RED THIS MODULE CARRIES, LEFT RED BY THE BRIEF (an invariant that
fails on a path with a producer is a finding for the hand, never a cure by its
maker).** At BEFORE and AT, `no lost obligation` fails: a named human seals a
harm correction naming two residents while the incident's card stands at
`(active, verified_resolved, protect_complete)`, and the terminal organ then
seals `card.proof_finalized` over it — at AT the correction is staged after
the chain organ's fold, and the terminal's own closing fold seals it in the same
fold as the finalization, ahead of it in the chain. The active branch
of `worker.py::_terminal` reads `notify/lifecycle.py::rest_holds` and the
statespec's guard and nothing about corrections; `notify/correction.py::
correction_holds` is read only for a card already reopened (`worker.py::
_corrected`, `console/holds.py::read_holds`), so the resolved card's holds read
is empty over the harmed. At AFTER the harm is found after the terminal, canon's
own trigger for the reopen, and the invariant holds. The confession and the
return that follow are measured at every interleaving
("late guidance harm — the confession and the return").

**THAT RED IS CURED (TERM-1, maker 5056, 2026-10-11) — the paragraph above
describes the code before it, kept as the finding's record.** The gate now
asks `correction_holds` of every card it would move, whatever its base, and
holds the card at layer `correction`; the card's holds read shows correction
holds on any base. BEFORE and AT hold the card `active` until the confession
ends and its harmed are reached or walked to, then the card resolves; this
module is green at all three interleavings
(`test_terminal_correction_hold.py` is the cure's own witness).

**AND THE HUMAN TERMINAL (TERM-1 round 3, door 5061 A1).** Each interleaving
then drives "late guidance harm — the human disposition": a second report the
mind cannot finish lands in triage, a named human names a harm on it, and a
seat says "not ours" (`early_not_campus`, sealing `report.dispositioned`, one
of `TERMINAL_SEALS`). The act must answer 409 in DRAFT words and the sixteen
invariants judge the record after it. Before the act refused, `no lost
obligation` failed there and so did `no false-green proof` — which demands a
proof seal of every terminal card, so a lawful `closed_not_campus` card would
fail it too; that invariant is 5022's and is left as written (the stray card
never reaches a terminal once the act refuses).

**MEASURED AND PRINTED, NOT ASSERTED.** At AT the graph-release swap lands
between routing's read and the assessment's: the route seals `living-loop/v1`
and the snapshot pins `living-loop/v2` (`notify/draft.py::_assess` reads
`_release_in_force` again, beside a comment that it is "the same graph the
routing walked"). No invariant of the published list names one world for
routing and assessment, and the audience is not narrowed by it, so the pair is
printed for the record rather than asserted.

**THE ARTIFACT.** The run ends where every end-to-end run here ends: the
route's export of the incident's card, written to a file and verified by the
standalone verifier in its own process with the CA and the chain head pinned —
GREEN — and the same bytes with one payload character rewritten, RED.

**WHAT THIS CANNOT DO, said so nobody reads it as more.** The model is a
STUB and both wires are FAKES (ruling 71): nothing left this machine. The SIS
feed, the elevation of a report and the CMMS `closed` poll are FIXTURE acts:
no production code writes `spine.memberships`, none sets `shield_level =
'elevated'` (the shield's elevation decision has no producer on main), and
`record_poll` has no production caller. The run is deterministic at three
boundaries per guard and proves nothing about schedules nobody chose — that is
the sealed lane's 120.
"""
from __future__ import annotations

import ast
import heapq
import itertools
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.route import resolve as resolve_mod  # noqa: E402
from packages.spine.route.apply import _real_state  # noqa: E402
from packages.spine.statespec.explore import (  # noqa: E402
    INVARIANTS as MODEL_INVARIANTS)
from packages.spine.statespec.model import (  # noqa: E402
    NOTICE_IN_FLIGHT, NOTICE_TERMINAL, OVERLAY_LIVE, TERMINALS, Base,
    actions)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.tests.test_living_loop import (  # noqa: E402
    EP, HALL, MAIL, NADIA, NOW, OKAFOR, OTHER_SEAT, PW, RELEASE, SEAT, T1,
    TAM, WREN, FakeMail, FakeWire, _confident, _scripted_prompt,
    prepare_living_campus)
from packages.spine.tests.test_third_party_verifier import (  # noqa: E402
    VERIFIER)
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth, health_provider)
from packages.spine.understand.pipeline import BREAKER  # noqa: E402
from packages.spine.understand.prompts import (  # noqa: E402
    graph_release_in_force)
from packages.spine.workorder.contract import PollResult  # noqa: E402
from packages.spine.workorder.store import (  # noqa: E402
    compose_packet, record_poll)

REPO = pathlib.Path(__file__).resolve().parents[3]

# ── THE PUBLISHED LIST, verbatim (FLOOR-ENUMERATIONS.md §AC-15) ─────────────
PERTURBATIONS = (
    "SIS incident", "model brownout", "mid-incident graph release",
    "duplicate merge", "late guidance harm", "in-cadence restore",
    "in-gap shred", "in-gap legal hold", "near-clock correction",
    "elevated CMMS push", "exit with hold plus in-flight discovery")
INVARIANT_NAMES = (
    "no silent narrowing", "no lost obligation", "no notice deadlock",
    "no false-green proof", "no out-of-envelope send",
    "harmed-person-first confession progress", "shred parity",
    "hold parity before clocks", "correct `reach_expired`",
    "minimal/decorrelated CMMS content", "stayed-key accounting",
    "no self-notarized spoliation", "oldest-clock inheritance",
    "emergency-hold transfer", "delivery-state honesty", "terminal guards")
INTERLEAVINGS = ("BEFORE", "AT", "AFTER")

#: perturbation → (literals a producer would seal, statespec actions whose
#: seal REFINEMENT routes, the citation).
NOT_APPLICABLE = {
    "duplicate merge": (
        ("card.merged",), ("merge",),
        "GROUNDWORK.md AC-15 'a duplicate merge'; statespec `merge` → "
        "`card.merged`; no production caller drives it"),
    "in-cadence restore": (
        ("restore.performed", "anchor.superseded"), (),
        "GROUNDWORK.md AC-15 'a database restore inside the anchor cadence'; "
        "no restore performer exists"),
    "in-gap shred": (
        ("retention.shredded",), (),
        "GROUNDWORK.md AC-15 W4-2 'the restore must re-execute the shred'; "
        "store/envelope.py::shred_envelope has no production caller and "
        "seals nothing"),
    "in-gap legal hold": (
        ("retention.hold_placed", "retention.hold_lifted"), (),
        "GROUNDWORK.md AC-15 W4-2 're-perform the hold before any clock "
        "resumes'; no legal-hold producer exists"),
    "near-clock correction": (
        ("correction.reach_expired", "retention.clock_paused",
         "retention.clock_resumed"), (),
        "GROUNDWORK.md AC-15 W7-P3a 'the pause must fire, reach_expired only "
        "where refs died BEFORE discovery'; the reach-ref retention clock is "
        "unbuilt (notify/confession.py, C2/D-034)"),
    "exit with hold plus in-flight discovery": (
        ("retention.exit_accounting",), (),
        "GROUNDWORK.md AC-15 W8-1 'a tenant-exit ceremony'; no exit ceremony "
        "exists"),
}
#: invariant → the not-applicable perturbations it would be exercised by.
INVARIANT_NOT_APPLICABLE = {
    "shred parity": ("in-gap shred", "in-cadence restore"),
    "hold parity before clocks": ("in-gap legal hold", "in-cadence restore"),
    "correct `reach_expired`": ("near-clock correction",),
    "stayed-key accounting": ("exit with hold plus in-flight discovery",),
    "no self-notarized spoliation": (
        "exit with hold plus in-flight discovery", "in-cadence restore"),
    "oldest-clock inheritance": ("duplicate merge",),
    "emergency-hold transfer": ("duplicate merge",),
}

# ── the fixture's own facts ─────────────────────────────────────────────────
REPORTER = "wren@example.edu"
INCIDENT = ("The SIS housing roster is down and Loop Hall lost power tonight; "
            "the corridor lights are out on every floor.")
ELEVATED_REPORT = ("The night electrician left the Loop Hall panel open and "
                   "walked off; the hall is still dark.")
#: TERM-1 round 3: a report the seat will call "not ours".
STRAY_REPORT = ("The street light on the public road past Loop Hall is out; "
                "that road belongs to the city.")
#: the people the campus fixture mirrors into Loop Hall (WREN twice: a
#: residence and her own declared dependency).
RESIDENTS = {WREN, OKAFOR, NADIA, TAM}
#: the poisoned SIS feed's invented resident and her fictional endpoints.
GHOST = "loop-ghost"
GHOST_SMS = "+15550155"
GHOST_MAIL = "loop-ghost@example.edu"
RELEASE_2 = "living-loop/v2"
NIGHT_DESK = "seat-loop-night"
#: every literal a terminal commit seals (statespec REFINEMENT of the
#: terminal-committing actions: seal_proof, reterminalize, close_unverified,
#: early/late_not_campus, merge).
TERMINAL_SEALS = ("card.proof_finalized", "card.reterminalized",
                  "verification.unobtainable", "report.dispositioned",
                  "card.merged")


#: one harm correction's confession, its honest end sealed before %(seq)s
#: (`{c}` is the correction's alias)
_CONFESSED_BEFORE = (
    "SELECT 1 FROM spine.notices x JOIN spine.events y "
    "ON y.tenant_id = x.tenant_id AND y.card_id = x.card_id "
    "AND y.literal IN ('notice.resolved', 'notice.expired') "
    "AND y.payload->>'notice_id' = x.notice_id::text AND y.seq < %(seq)s "
    "WHERE x.tenant_id = %(t)s AND x.card_id = {c}.card_id "
    "AND x.harm_correction AND x.correction_event_id = {c}.event_id")


def harm_unconfessed_before(cur, tenant, card, seq) -> list[str]:
    """`no lost obligation`'s terminal leg as one read (TERM-1 round 8,
    door 5060 r6 A1, so TERM-1's re-issue witness can ask AC15-1 the same
    question): the harm corrections sealed on `card` before `seq` whose
    confession's honest end the chain does not carry before `seq`.

    **TWO CHANGES IN ROUND 8, a checker change in the AC15-1 family
    (`exchange/CHECKER_CHANGES.md` entry 32's round-8 note):**
    (1) A harm correction is classed as the holds read classes it
    (`notify/correction.py::correction_holds`): a non-empty list, or a list
    that is not a list. `jsonb_array_length` RAISED on the second, so this
    leg crashed on a card the read holds (door 4525 A11b's shape).
    (2) It FOLLOWS A RE-ISSUE TO THE ORIGINAL'S PEOPLE: a correction is
    confessed when a later human-actored `correction.issued` sealed before
    `seq` answers it (`answers.correction_event_id`), names its notice and
    someone, names every person the answered list readably names, and has
    its OWN confession's honest end before `seq` — the four clauses
    `notify/correction.py::_answered_by_a_seat` asks before the answer may
    clear the hold, plus the confession. A re-issue naming other people or
    nobody, one naming no notice, or a machine row, confesses nothing.
    **Round 9 (door 5060 r7 A3):** and only for a record NO confession can
    answer — `UNCONFESSABLE` (a list that is not a list, or no notice
    named), the condition the holds read releases under. A covering human
    answer to a CONFESSABLE record confesses nothing here either."""
    cur.execute(
        "SELECT e.event_id::text FROM spine.events e "
        "WHERE e.tenant_id = %(t)s AND e.card_id = %(card)s "
        "AND e.literal = 'correction.issued' AND e.seq < %(seq)s "
        "AND CASE WHEN jsonb_typeof(e.payload->'harmed_recipients') "
        "  = 'array' THEN jsonb_array_length(e.payload->"
        "  'harmed_recipients') > 0 ELSE true END "
        "AND NOT EXISTS (" + _CONFESSED_BEFORE.format(c="e") + ") "
        # round 9 (door 5060 r7 A3): only a record NO confession can answer
        # may be answered by a re-issue — `notify/correction.py`'s
        # UNCONFESSABLE, the condition the holds read releases under
        "AND NOT ((jsonb_typeof(e.payload->'harmed_recipients') <> 'array' "
        "  OR coalesce(e.payload->>'corrects_notice_id', '') = '') "
        "AND EXISTS (SELECT 1 FROM spine.events a "
        "  WHERE a.tenant_id = %(t)s AND a.card_id = e.card_id "
        "  AND a.literal = 'correction.issued' AND a.seq < %(seq)s "
        "  AND a.actor_type = 'human' "
        "  AND jsonb_typeof(a.payload->'harmed_recipients') = 'array' "
        "  AND a.payload->'harmed_recipients' <> '[]'::jsonb "
        "  AND coalesce(a.payload->>'corrects_notice_id', '') <> '' "
        "  AND a.payload->'answers'->>'correction_event_id' "
        "      = e.event_id::text "
        "  AND CASE WHEN jsonb_typeof(e.payload->'harmed_recipients') "
        "    = 'array' THEN (a.payload->'harmed_recipients') "
        "    @> (e.payload->'harmed_recipients') ELSE true END "
        "  AND EXISTS (" + _CONFESSED_BEFORE.format(c="a") + ")))",
        {"t": tenant, "card": card, "seq": seq})
    return [r[0] for r in cur.fetchall()]
#: what a carrier or an ESP accept may lawfully earn per channel (§5.6a).
REACHED = {"sms": {"gateway_accepted"}, "email": {"dispatched"}}
HONEST = {"sms": {"gateway_accepted", "failed", "outcome_ambiguous",
                  "endpoint_suppressed"},
          "email": {"dispatched", "failed", "outcome_ambiguous",
                    "endpoint_suppressed"}}


def window(_now):
    """The campus calendar seam the `ratified` organ demands."""
    return "business_hours"


def _healthy_call(step, prompt, on_progress):
    """Placeholder the beat replaces with `_mind`'s closure: a confident
    answer whose U3 echoes the release in force at the beat's start (U3's
    contract refuses an echo of any other release — measured: the living
    loop's fixed `living-loop/v1` echo abstains once v2 is in force)."""
    return _confident(step)


def _browned_out_call(step, prompt, on_progress):
    raise ConnectionError("the provider is browned out")


# ── the live not-applicable check: the production tree, scanned ─────────────
_SCAN: dict[str, list[str]] = {}


def _producers(word: str, exact: bool) -> list[str]:
    """Every non-docstring string constant in production Python that carries
    `word` (a literal, as a substring — SQL and payloads embed it) or IS
    `word` (an action name, exactly). `tests/` and `statespec/` are outside:
    the statespec DEFINES every literal and action and writes nothing."""
    # ponytail: string constants only — a producer that assembles the word
    # (concatenation, a format, a REFINEMENT lookup by a computed action
    # name) is invisible here; the trace's DB count of the literal is the
    # second leg. Upgrade: scan `commit_action` call sites' resolved action
    # names when a computed one first appears.
    key = f"{exact}:{word}"
    if key not in _SCAN:
        hits = []
        for path in sorted((REPO / "packages" / "spine").rglob("*.py")):
            rel = path.relative_to(REPO)
            if rel.parts[2] in ("tests", "statespec"):
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"))
            docs = {id(n.body[0].value) for n in ast.walk(tree)
                    if isinstance(n, (ast.Module, ast.ClassDef,
                                      ast.FunctionDef, ast.AsyncFunctionDef))
                    and n.body and isinstance(n.body[0], ast.Expr)
                    and isinstance(n.body[0].value, ast.Constant)}
            for node in ast.walk(tree):
                if (isinstance(node, ast.Constant)
                        and isinstance(node.value, str)
                        and id(node) not in docs
                        and (node.value == word if exact
                             else word in node.value)):
                    hits.append(f"{rel}:{node.lineno}")
        _SCAN[key] = hits
    return _SCAN[key]


#: interleaving → {invariant name → "measured" | "not-applicable by citation"}
RESULTS: dict[str, dict[str, str]] = {}


def tearDownModule():
    if not RESULTS:
        return
    tally = [v for slots in RESULTS.values() for v in slots.values()]
    measured = tally.count("measured")
    na = tally.count("not-applicable by citation")
    print(f"\n[AC-15] {len(tally)} named assertions: {measured} measured, "
          f"{na} not-applicable by citation "
          f"(interleavings run: {', '.join(RESULTS)})", file=sys.stderr)


class _WorstNight:
    """One interleaving of the worst night, on its own database. Not a
    TestCase: the three classes below are, each with one test."""

    INTERLEAVING = ""

    @classmethod
    def setUpClass(cls):
        cls.t0 = time.monotonic()
        db_util.start_db()
        prepare_living_campus(cls)
        cls.health = DbProviderHealth(
            lambda: psycopg.connect(db_util.DSN, autocommit=True),
            provider=health_provider(cls.conn))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()
        print(f"\n[AC-15 {cls.INTERLEAVING}] class wall time "
              f"{time.monotonic() - cls.t0:.1f}s", file=sys.stderr)

    # ── reads and acts ────────────────────────────────────────────────────
    def _q(self, sql, args=()):
        with self.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall() if cur.description else []

    def _one(self, sql, args=()):
        rows = self._q(sql, args)
        return rows[0][0] if rows else None

    def _sign_in(self, handle=SEAT):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _post(self, path, body, status=200):
        r = self.client.post(path, json=body)
        self.assertEqual(r.status_code, status, f"{path}: {r.text}")
        return r.json()

    def _get(self, path):
        r = self.client.get(path)
        self.assertEqual(r.status_code, 200, f"{path}: {r.text}")
        return r.json()

    def _report(self, text):
        r = self._post("/api/reports", {"reporter_ref": REPORTER,
                                        "content_text": text})
        self.assertEqual(r["disposition"], "admitted", r)
        self.cards.append(r["card_id"])
        self._track()
        return r

    def _mind(self, call=_healthy_call):
        if call is _healthy_call:
            release = graph_release_in_force(self.conn)

            def call(step, prompt, on_progress):
                answer = _confident(step)
                return ({**answer, "graph_release_ref": release}
                        if step == "u3" else answer)
        return worker.Understanding(
            call=call, prompts_for=_scripted_prompt,
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0", window_at=window,
            health=self.health)

    def _wire(self, refuse=()):
        w = FakeWire(refuse=refuse)
        self.wires.append(w)
        return w

    def _beat(self, *, call=_healthy_call, wire=None, mail=None, sign=None,
              ca=None):
        if mail is not None:
            self.wires.append(mail)
        out = worker.beat(self.conn, tenant_id=T1,
                          adapter=wire if wire is not None else self._wire(),
                          email_adapter=mail, understanding=self._mind(call),
                          sign=sign, trusted_ca_pem=ca, window_at=window,
                          now=NOW)
        self.assertEqual(out["errors"], {}, f"a beat reported errors: {out}")
        self._track()
        return out

    def _track(self):
        """The H-5 trace: every tracked card's tuple, read from its rows by
        the engine's own reader, appended whenever it moved."""
        # ponytail: read after every beat, every report, the ratification
        # and the walk to the gate — so several moves can be one observed
        # step (the replay searches the path between). Upgrade: hook
        # `commit_action` to read every move.
        with self.conn.transaction(), self.conn.cursor() as cur:
            for card in self.cards:
                s = _real_state(cur, T1, card)
                seq = self.trace.setdefault(card, [])
                if not seq or seq[-1] != s:
                    seq.append(s)

    def _state(self, card):
        with self.conn.transaction(), self.conn.cursor() as cur:
            return _real_state(cur, T1, card)

    def _base(self, card):
        return self._state(card).base

    def _literals(self, card, literal):
        """Sealed AND staged payloads of one literal on one card: the record
        as it will stand once the next beat folds it."""
        return ([p for (p,) in self._q(
                    "SELECT payload FROM spine.events WHERE tenant_id = %s "
                    "AND card_id = %s AND literal = %s ORDER BY seq",
                    (T1, card, literal))]
                + [p for (p,) in self._q(
                    "SELECT payload FROM spine.event_staging WHERE "
                    "tenant_id = %s AND card_id = %s AND literal = %s "
                    "AND NOT folded ORDER BY created_at, staging_seq",
                    (T1, card, literal))])

    def _ledger_ids(self, card, literal):
        return [e["event_id"] for e in self._get(
            f"/api/console/cards/{card}/ledger")["entries"]
            if e["literal"] == literal]

    def _notices(self, card):
        return self._q(
            "SELECT notice_id::text, state, harm_correction, "
            "correction_event_id::text FROM spine.notices "
            "WHERE tenant_id = %s AND card_id = %s ORDER BY created_at",
            (T1, card))

    def _signed(self, notice_id):
        """WHO A NAMED HUMAN SIGNED FOR — this witness's own join, written
        independently of `send.py::_signed_audience` so a narrowing there
        cannot hide here: the approval's snapshot, its reason refs, the
        mirror rows they name (superseded or not — a belief the human
        signed over stays signed) and the declarations."""
        rows = self._q(
            "SELECT s.inclusion_traces FROM spine.notices n "
            "JOIN spine.approvals a ON a.tenant_id = n.tenant_id "
            "  AND a.approval_id = n.approval_id "
            "JOIN spine.impact_snapshots s ON s.tenant_id = n.tenant_id "
            "  AND s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
            "WHERE n.tenant_id = %s AND n.notice_id = %s", (T1, notice_id))
        if not rows:
            return None
        return self._people_of(rows[0][0])

    def _people_of(self, traces):
        refs = sorted({r for t in traces for r in t.get("reason_refs", ())})
        return {m for (m,) in self._q(
            "SELECT member_ref FROM spine.memberships WHERE tenant_id = %s "
            "AND membership_id = ANY(%s::uuid[]) UNION "
            "SELECT member_ref FROM spine.declared_dependencies "
            "WHERE tenant_id = %s AND dep_id = ANY(%s::uuid[])",
            (T1, refs, T1, refs))}

    def _rows(self, notice_id):
        return self._q(
            "SELECT recipient_ref, channel, state, coalesce(detail, '') "
            "FROM spine.delivery_projections WHERE tenant_id = %s "
            "AND notice_id = %s ORDER BY recipient_ref, channel",
            (T1, notice_id))

    def _sent(self):
        return [e for w in self.wires for e in w.sent]

    # ── THE NIGHT ─────────────────────────────────────────────────────────
    def _night(self):
        self.cards, self.trace, self.wires = [], {}, []
        self.slots = {n: [0, False] for n in INVARIANT_NAMES}
        self.release_read = self.notice = self.elevated = None
        self.elevated_at = None
        self.reopened = False
        self._sign_in()
        self._brownout()
        self._after("model brownout")
        self._graph_release()
        self._after("mid-incident graph release")
        self._not_applicable_step("duplicate merge")
        self._sis_incident()
        self._after("SIS incident")
        self._elevated_push()
        self._after("elevated CMMS push")
        sign, ca, ca_path = self._authority()
        self._late_harm(sign, ca)
        self._after("late guidance harm")
        self._confess_and_return(sign, ca)
        self._after("late guidance harm — the confession and the return")
        self._not_ours(sign, ca)
        self._after("late guidance harm — the human disposition")
        self.assertEqual(self.not_ours.status_code, 409,
                         "a seat's 'not ours' closed a card over a harm "
                         f"correction nobody confessed: {self.not_ours.text}")
        self.assertIn("DRAFT, not locked", self.not_ours.json()["detail"])
        for p in ("in-cadence restore", "in-gap shred", "in-gap legal hold",
                  "near-clock correction",
                  "exit with hold plus in-flight discovery"):
            self._not_applicable_step(p)
        self._skeptic(ca_path)
        self._h5_replay()
        self._tally()

    # ── model brownout: the breaker's open boundary ───────────────────────
    def _brownout(self):
        shift = {"BEFORE": -1, "AT": 0, "AFTER": 1}[self.INTERLEAVING]
        for _ in range(BREAKER["min_samples"] + shift):
            self.health.record(False, None)
        self.assertEqual(self.health.is_open, shift >= 0,
                         "the breaker is not at the boundary this "
                         "interleaving names")
        self.breaker_open_at_report = self.health.is_open
        r = self._report(INCIDENT)
        self.card = r["card_id"]
        self.safety_line = r["safety_line_elevated"]
        out = self._beat(call=_browned_out_call)
        self.assertEqual(out["understanding"]["to_a_human"], 1, out)
        self.assertIs(self._base(self.card), Base.TRIAGE_REVIEW)
        # the brownout ends: the provider answers again and the breaker
        # recovers on its own outcomes (the production writer, not a DELETE)
        for _ in range(BREAKER["window"] + 1):
            if not self.health.is_open:
                break
            self.health.record(True, 10)
        self.assertFalse(self.health.is_open)
        # a named human owns the card the machine could not finish
        self._post(f"/api/console/cards/{self.card}/ratify",
                   {"issue_class": "utility.electric_power",
                    "entity_ref": HALL, "urgency": "elevated",
                    "safety_adjacent": False,
                    "reason": "the hall is dark; the electric service is out"})
        self._track()

    # ── mid-incident graph release: routing's read of the release ─────────
    def _ratify_release_2(self):
        """A second graph release, ratified mid-incident: the same places,
        and Loop Hall's electric power now routed to a NIGHT desk."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (AC-15)',"
                "'2026-08-14','the mid-incident release')", (RELEASE_2,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE_2, self.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"ac15"}'))
            for node, kind, label in ((HALL, "space", "Loop Hall"),
                                      ("space-loop-annex", "space",
                                       "Loop Annex"),
                                      ("seat-loop-desk", "duty_seat",
                                       "Loop Facilities"),
                                      (NIGHT_DESK, "duty_seat",
                                       "Loop Facilities Night")):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',"
                    "'{\"source_document\":\"plan-v2.pdf\"}')",
                    (T1, RELEASE_2, self.ontology, node, kind, label))
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s,%s,%s,'route_to',%s,%s,'asserted_fact',"
                "'{\"source_document\":\"plan-v2.pdf\"}',"
                "'{\"issue_class\":\"utility.electric_power\"}')",
                (T1, RELEASE_2, self.ontology, HALL, NIGHT_DESK))

    def _graph_release(self):
        at = self.INTERLEAVING
        real_read, real_organ = resolve_mod._release_in_force, \
            worker._route_ratified
        reads = []

        def the_read(cur, tenant_id):
            if at == "BEFORE" and not reads:
                self._ratify_release_2()
            got = real_read(cur, tenant_id)
            reads.append(got[0])
            if at == "AT" and len(reads) == 1:
                self._ratify_release_2()
            return got

        def the_organ(*args, **kwargs):
            out = real_organ(*args, **kwargs)
            if at == "AFTER":
                self._ratify_release_2()
            return out

        with mock.patch.object(resolve_mod, "_release_in_force", the_read), \
                mock.patch.object(worker, "_route_ratified", the_organ):
            out = self._beat()
        self.assertEqual(
            (out["ratified"]["routed"], out["ratified"]["drafted"]), (1, 1),
            out["ratified"])
        self.release_read = reads[0]
        self.assertEqual(self.release_read,
                         RELEASE_2 if at == "BEFORE" else RELEASE)
        self.assertEqual(
            self._one("SELECT count(*) FROM spine.releases "
                      "WHERE release_id = %s", (RELEASE_2,)), 1)
        [(self.notice, state, _h, _c)] = self._notices(self.card)
        self.assertEqual(state, "draft")
        pinned = self._one("SELECT graph_release_ref FROM "
                           "spine.impact_snapshots WHERE tenant_id = %s "
                           "AND card_id = %s", (T1, self.card))
        print(f"\n[AC-15 {at}] graph release: routing read "
              f"{self.release_read}, the assessment pinned {pinned}",
              file=sys.stderr)

    # ── SIS incident: the poisoned mirror meets the signed audience ───────
    def _poison_the_mirror(self):
        """The SIS feed that IS the incident changes its mind: it closes
        TAM's belief (a supersession, never a delete — 0051) and mirrors an
        invented resident into the hall with live endpoints."""
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.memberships SET superseded_at = now() "
                "WHERE tenant_id = %s AND member_ref = %s "
                "AND entity_ref = %s AND superseded_at IS NULL",
                (T1, TAM, HALL))
            self.assertEqual(cur.rowcount, 1)
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                "'sis.housing', now() - interval '1 minute', now())",
                (T1, GHOST, HALL, NOW - timedelta(days=30)))
            for channel, endpoint in (("sms", GHOST_SMS),
                                      ("email", GHOST_MAIL)):
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',"
                    "now() - interval '1 minute', now())",
                    (T1, GHOST, channel, endpoint))
        self.poisoned += 1

    def _sis_incident(self):
        at = self.INTERLEAVING
        self._post(f"/api/console/notices/{self.notice}/approve",
                   {"reason": "every Loop Hall resident must be told"})
        self.poisoned = 0
        real_send, real_drive = worker.run_send, send_mod._drive_queued

        def the_send(*args, **kwargs):
            if at == "BEFORE" and not self.poisoned:
                self._poison_the_mirror()
            out = real_send(*args, **kwargs)
            if at == "AFTER" and not self.poisoned:
                self._poison_the_mirror()
            return out

        def the_drive(*args, **kwargs):
            if at == "AT" and not self.poisoned:
                self._poison_the_mirror()
            return real_drive(*args, **kwargs)

        with mock.patch.object(worker, "run_send", the_send), \
                mock.patch.object(send_mod, "_drive_queued", the_drive):
            out = self._beat(wire=self._wire(refuse={EP[WREN]}),
                             mail=FakeMail())
        self.assertEqual(self.poisoned, 1, "the mirror was not poisoned "
                         "at the boundary this interleaving names")
        self.assertEqual(out["dispatch"]["armed"], 1, out["dispatch"])
        self.assertEqual(len(out["dispatch"]["dispatched"]), 1,
                         out["dispatch"])

    # ── elevated CMMS push: the work-order organ's elevated read ──────────
    def _elevate(self, card):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.reports SET shield_level = 'elevated' "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (T1, card))
            self.assertEqual(cur.rowcount, 1)
            cur.execute("SELECT now()")
            self.elevated_at = cur.fetchone()[0]

    def _elevated_push(self):
        at = self.INTERLEAVING
        self.elevated = self._report(ELEVATED_REPORT)["card_id"]
        e = self.elevated
        real_organ, real_belt, real_draft = (
            worker._draft_work_orders, worker._card_is_elevated,
            worker.draft_work_order)

        def the_organ(conn, *, tenant_id):
            if at == "BEFORE":
                self._elevate(e)
            return real_organ(conn, tenant_id=tenant_id)

        def the_belt(conn, tenant_id, card_id):
            if at == "AT" and card_id == e and self.elevated_at is None:
                self._elevate(e)
            return real_belt(conn, tenant_id, card_id)

        def the_draft(conn, *, tenant_id, card_id, port):
            out = real_draft(conn, tenant_id=tenant_id, card_id=card_id,
                             port=port)
            if at == "AFTER" and card_id == e:
                self._elevate(e)
            return out

        with mock.patch.object(worker, "_draft_work_orders", the_organ), \
                mock.patch.object(worker, "_card_is_elevated", the_belt), \
                mock.patch.object(worker, "draft_work_order", the_draft):
            out = self._beat()
        self.assertIsNotNone(self.elevated_at, f"the report was never "
                             "elevated at this interleaving's boundary: "
                             f"{self._state(e)} {out['understanding']} "
                             f"{out['workorder']}")
        self.assertIs(self._base(e), Base.ACTIVE)
        self.assertEqual(out["workorder"]["elevated_withheld"],
                         0 if at == "AFTER" else 1, out["workorder"])
        # a beat after: nothing moves on the elevated card's CMMS side
        self._beat()

    # ── late guidance harm: the terminal commit ───────────────────────────
    def _authority(self):
        tsa = tempfile.mkdtemp(prefix="libration-ac15-tsa-")
        self.addCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        ca_path = os.path.join(tsa, "ca.crt")
        with open(ca_path, "rb") as f:
            return sign, f.read(), ca_path

    def _to_the_gate(self):
        """Every human act a route: the last inch walked, the notice ended,
        the card assigned and acknowledged, the work closed, the clocks
        answered, the work attested. The protect axis is NEVER written here:
        the notice's own end must have completed it."""
        self._sign_in()
        for e in self._get("/api/console/escalations")["escalations"]:
            if e["notice_id"] == self.notice:
                self._post(f"/api/console/escalations/{e['task_id']}/resolve",
                           {"reason": "reached at the hall desk by phone"})
        self._post(f"/api/console/notices/{self.notice}/resolve",
                   {"reason": "power is back on every floor"})
        assigned = self._post(f"/api/console/cards/{self.card}/assign",
                              {"assignee_ref": SEAT, "ack_minutes": 30})
        self._post(f"/api/console/assignments/"
                   f"{assigned['assignment_id']}/acknowledge", {})
        [(wo_id,)] = self._q("SELECT wo_id::text FROM spine.work_orders "
                             "WHERE tenant_id = %s AND card_id = %s",
                             (T1, self.card))
        record_poll(self.conn, tenant_id=T1, wo_id=wo_id,
                    result=PollResult(their_ref=wo_id, status="closed"))
        for task in self._get("/api/console/stale")["tasks"]:
            if task["card_id"] == self.card:
                self._post(f"/api/console/stale/{task['task_id']}/resolve",
                           {"reason": "assigned and acknowledged at the seat"})
        self._post(f"/api/console/cards/{self.card}/attest-verification",
                   {"reason_code":
                    "effect_requires_instrumented_or_regulated_test",
                    "evidence": "the hall panel was load-tested; every "
                                "corridor light reads lit on mains",
                    "override_reason": "no sample send exists yet; the fix "
                                       "is proven on the panel"})
        self._track()
        s = self._state(self.card)
        self.assertEqual((s.base.value, s.resolve.value, s.protect.value),
                         ("active", "verified_resolved", "protect_complete"),
                         "the incident's card did not reach the gate by "
                         "the humans' acts alone")

    def _correct(self):
        self._sign_in()
        approved = self._ledger_ids(self.card, "notice.approved")
        self.assertEqual(len(approved), 1)
        out = self._post(
            f"/api/console/cards/{self.card}/corrections",
            {"reason": "the notice sent residents to the dark west stair",
             "corrects_event_id": approved[0],
             "corrects_notice_id": self.notice,
             "harmed_recipients": [OKAFOR, NADIA]})
        self.assertTrue(out["harm_correction"])
        self.corrected += 1

    def _late_harm(self, sign, ca):
        at = self.INTERLEAVING
        self._to_the_gate()
        self.corrected = 0
        if at == "BEFORE":
            self._correct()
        real_terminal = worker._terminal

        def the_terminal(conn, **kwargs):
            if at == "AT" and not self.corrected:
                self._correct()
            return real_terminal(conn, **kwargs)

        with mock.patch.object(worker, "_terminal", the_terminal):
            self.terminal_out = self._beat(sign=sign, ca=ca)["terminal"]
        if at == "AFTER":
            self.assertIs(self._base(self.card), Base.RESOLVED)
            self._correct()
        self.assertEqual(self.corrected, 1)

    def _confess_and_return(self, sign, ca):
        """The harm made right, by the lawful path from wherever the
        terminal left the card: a resolved card is reopened first (canon's
        order: the correction, then the reopen); then the confession flies
        to the people a human named, the one who said STOP is withheld and
        walked to by hand, and the card returns only after."""
        # ponytail: three sampled moments (on the wire, ended, walked) judge
        # theater and deadlock; a return between two moments is caught at
        # the next. Upgrade: sample after every beat if a beat ever carries
        # two of these acts.
        self.progress = []  # (moment, base, harmed settled) — the helper's
        self._beat(sign=sign, ca=ca)  # the correction folds
        self.reopened = self._base(self.card) in TERMINALS
        if self.reopened:
            self._sign_in()
            self._post(f"/api/console/cards/{self.card}/reopen",
                       {"reason": "our notice harmed residents"})
            self._beat(sign=sign, ca=ca)
        [correction] = self._ledger_ids(self.card, "correction.issued")
        self._sign_in(OTHER_SEAT)
        self._post(f"/api/console/cards/{self.card}/confessions",
                   {"correction_event_id": correction,
                    "expiry": (datetime.now(timezone.utc)
                               + timedelta(days=2)).isoformat()})
        [(self.confession, _s, _h, _c)] = [
            n for n in self._notices(self.card) if n[2]]
        wire = self._wire()
        self._beat(wire=wire, sign=sign, ca=ca)
        self.progress.append(("the confession on the wire",
                              self._base(self.card), self._settled()))
        self._sign_in()
        self._post(f"/api/console/notices/{self.confession}/resolve",
                   {"reason": "the residents were told"})
        self._beat(sign=sign, ca=ca)
        self.progress.append(("the confession ended by a named human",
                              self._base(self.card), self._settled()))
        tasks = [e for e in self._get("/api/console/escalations")
                 ["escalations"] if e["notice_id"] == self.confession]
        # the one who said STOP is the one the last inch is owed to; the
        # invariants judge who is (a story assertion here would stop the
        # trace before the helper that names the breach)
        for t in tasks:
            self._post(f"/api/console/escalations/{t['task_id']}/resolve",
                       {"reason": "told in person at the hall desk"})
        for _ in range(3):  # a return to pending-proof seals on the next beat
            self._beat(sign=sign, ca=ca)
            if self._base(self.card) in TERMINALS:
                break
        self.progress.append(("every last inch walked",
                              self._base(self.card), self._settled()))

    def _not_ours(self, sign, ca):
        """THE HUMAN TERMINAL (TERM-1 round 3; door 5061 A1). A second
        report the mind cannot finish lands in triage; a named human names a
        harm on it; then a seat says "not ours" — `early_not_campus`, a §5.9
        terminal that seals `report.dispositioned`. The act's answer is kept
        for the run to read, and `no lost obligation` judges the record like
        every other terminal: a disposition sealed after an unconfessed harm
        correction on the card is the same lost obligation."""
        r = self._report(STRAY_REPORT)
        self.stray = r["card_id"]
        # every beat carries the authority, so the chain organ anchors the
        # stray card's events and the route's export can verify them
        self._beat(call=_browned_out_call, sign=sign, ca=ca)
        self.assertIs(self._base(self.stray), Base.TRIAGE_REVIEW)
        self._sign_in()
        first = self._get(
            f"/api/console/cards/{self.stray}/ledger")["entries"][0]
        # TERM-1 round 6: the corrections ROUTE now refuses a harm
        # correction that names no notice (item 42's addendum, option (1)),
        # and this card never drafted one. A correction written before that
        # rule, or by a writer other than the route, still reaches "not
        # ours", so the step stages it through the act itself, in a named
        # human's name, as the route did.
        from packages.spine.notify.correction import issue_correction
        self.assertTrue(issue_correction(
            self.conn, tenant_id=T1, card_id=self.stray,
            corrects_event_id=first["event_id"],
            reason="the triage line told a resident to walk that road in "
                   "the dark",
            actor_ref=SEAT, harmed_recipients=[OKAFOR]))
        self._beat(call=_browned_out_call, sign=sign, ca=ca)  # it folds
        self.not_ours = self.client.post(
            f"/api/console/cards/{self.stray}/not-campus",
            json={"reason": "the road is the city's, not the campus's"})
        self._beat(call=_browned_out_call, sign=sign, ca=ca)  # and anchors

    # ── the sixteen invariants: one named helper each ─────────────────────
    def _after(self, perturbation):
        self.assertIn(perturbation.split(" — ")[0], PERTURBATIONS)
        for name in INVARIANT_NAMES:
            with self.subTest(interleaving=self.INTERLEAVING,
                              perturbation=perturbation, invariant=name):
                try:
                    n = CHECKS[name](self, name)
                except AssertionError:
                    self.slots[name][1] = True
                    raise
                self.slots[name][0] += n

    def _not_applicable_step(self, perturbation):
        with self.subTest(interleaving=self.INTERLEAVING,
                          perturbation=perturbation, invariant=None):
            self._not_applicable(perturbation)

    def _not_applicable(self, perturbation):
        """THE NAMED NOT-APPLICABLE CHECK — live, never vacuous."""
        literals, acts, cite = NOT_APPLICABLE[perturbation]
        for word, exact in [(lit, False) for lit in literals] + [
                (a, True) for a in acts]:
            self.assertEqual(
                _producers(word, exact), [],
                f"NOT-APPLICABLE NO LONGER: {perturbation!r} ({cite}) — a "
                f"production producer of {word!r} now exists; the trace must "
                "inject and measure it")
        for lit in literals:
            self.assertEqual(self._one(
                "SELECT count(*) FROM spine.event_literals WHERE literal = %s",
                (lit,)), 1, f"{lit!r} is not in the closed table")
            self.assertEqual(self._one(
                "SELECT (SELECT count(*) FROM spine.events WHERE "
                "tenant_id = %s AND literal = %s) + (SELECT count(*) FROM "
                "spine.event_staging WHERE tenant_id = %s AND literal = %s)",
                (T1, lit, T1, lit)), 0,
                f"{lit!r} was sealed in a run that has no producer of it")

    def inv_not_applicable(self, name):
        for perturbation in INVARIANT_NOT_APPLICABLE[name]:
            self._not_applicable(perturbation)
        return 0

    def inv_no_silent_narrowing(self, name):
        n = 0
        snaps = self._q(
            "SELECT inclusion_traces, recipient_count, graph_release_ref "
            "FROM spine.impact_snapshots WHERE tenant_id = %s "
            "AND card_id = %s ORDER BY created_at", (T1, self.card))
        if snaps:
            traces, count, release = snaps[0]
            self.assertEqual(self._people_of(traces), RESIDENTS,
                             f"{name}: the incident's assessment does not "
                             "carry every person the hall's mirror held")
            self.assertEqual(count, len(traces), name)
            self.assertIn(release, (RELEASE, RELEASE_2), name)
            n += 1
        routes = self._literals(self.card, "route.resolved")
        if routes:
            [route] = routes
            self.assertEqual(route["graph_release"], self.release_read,
                             f"{name}: the sealed route names a release "
                             "other than the one routing walked")
            self.assertEqual(set(route["reached"]) | set(
                route["unknown_entities"]), {HALL}, name)
            n += 1
        for card in self.cards:
            for notice, state, harm, correction in self._notices(card):
                if state not in ("dispatching", "notice_active",
                                 "notice_resolved", "expired"):
                    continue
                owed = (set(self._harmed(card, correction)) if harm
                        else self._signed(notice))
                sms = {r for r, ch, _s, _d in self._rows(notice)
                       if ch == "sms"}
                self.assertEqual(owed - sms, set(),
                                 f"{name}: a signed person has no row on "
                                 f"notice {notice}")
                n += len(owed)
        if self.notice and self._rows(self.notice):
            outcome = {r: (st, d) for r, ch, st, d in self._rows(self.notice)
                       if ch == "sms"}
            self.assertEqual(
                {r: st for r, (st, _d) in outcome.items()},
                {OKAFOR: "gateway_accepted", TAM: "gateway_accepted",
                 WREN: "failed", NADIA: "endpoint_suppressed"},
                f"{name}: the signed audience did not meet the wire as the "
                "human signed it — TAM's mirror belief was superseded by the "
                "SIS incident AFTER she was signed for, and a signed belief "
                "stays signed (send.py::_signed_audience's own law)")
            self.assertEqual(outcome[NADIA][1], "opted_out", name)
            n += 1
        return n

    def _harmed(self, card, correction_event_id):
        """The people a named human named in one SEALED correction."""
        rows = self._q(
            "SELECT payload FROM spine.events WHERE tenant_id = %s "
            "AND card_id = %s AND event_id = %s::uuid "
            "AND literal = 'correction.issued'",
            (T1, card, correction_event_id))
        self.assertEqual(len(rows), 1, "a confession whose correction is "
                         "not one sealed event on its card")
        return rows[0][0]["harmed_recipients"]

    def inv_no_lost_obligation(self, name):
        n = 0
        for card in self.cards:
            s = self._state(card)
            if s.base not in TERMINALS:
                held_by = (
                    s.base is Base.TRIAGE_REVIEW
                    or (s.base is Base.TRIAGED and self._literals(
                        card, "claim.ratified"))
                    or (s.base is Base.ACTIVE
                        and self._literals(card, "route.resolved"))
                    or s.base in (Base.REOPENED_FOR_CORRECTION,
                                  Base.RESOLVED_PENDING_PROOF))
                self.assertTrue(held_by, f"{name}: card {card} at "
                                f"{s.base.value} is nobody's")
                n += 1
            # NO TERMINAL IS COMMITTED OVER A KNOWN HARM: for every terminal
            # seal on the card, every harm correction the chain carried
            # BEFORE it has a confession whose honest end the chain also
            # carried before it. A correction sealed AFTER a terminal is
            # canon's own trigger for the reopen (ARCHITECTURE §5.9's reopen
            # row; door 4525 B3) and is judged at the next terminal.
            for literal, seq in self._q(
                    "SELECT literal, seq FROM spine.events WHERE "
                    "tenant_id = %s AND card_id = %s AND literal = ANY(%s) "
                    "ORDER BY seq", (T1, card, list(TERMINAL_SEALS))):
                with self.conn.cursor() as cur:
                    unconfessed = harm_unconfessed_before(cur, T1, card, seq)
                for correction in unconfessed:
                    holds = self._get(
                        f"/api/console/cards/{card}/holds")
                    self.fail(
                        f"{name}: card {card} sealed {literal} at seq {seq} "
                        f"over the harm correction {correction}, sealed "
                        "before it and confessed by nothing — the terminal "
                        "closed the card on people the record already said "
                        "were harmed (the card now reads base "
                        f"{s.base.value!r}, correction_holds "
                        f"{holds['correction_holds']}, open_tasks "
                        f"{holds['open_tasks']})")
                n += 1
            for notice, state, _h, _c in self._notices(card):
                for member, channel, st, detail in self._rows(notice):
                    if channel != "sms" or st in REACHED["sms"] or \
                            "declaration_revoked" in detail:
                        continue
                    tasks = self._q(
                        "SELECT resolved_at IS NULL, resolved_by FROM "
                        "spine.restore_reach_tasks WHERE tenant_id = %s "
                        "AND notice_id = %s AND member_ref = %s",
                        (T1, notice, member))
                    self.assertTrue(tasks, f"{name}: {member} is {st} on "
                                    f"notice {notice} and no last-inch task "
                                    "carries them")
                    self.assertTrue(all(o or by for o, by in tasks), name)
                    n += 1
        return n

    def inv_no_notice_deadlock(self, name):
        n = 0
        escalation = {"stale_escalate", "assign_stale", "notice_stale",
                      "stale_resolved"}
        for card in self.cards:
            s = self._state(card)
            acts = actions(len(s.audiences) + 1, len(s.notices) + 1)
            enabled = [a.name for a in acts if a.guard(s)]
            if s.base not in TERMINALS:
                self.assertTrue(
                    [a for a in enabled if a not in escalation
                     and not a.startswith("overlay_")],
                    f"{name}: card {card} at {s} has no lawful way forward")
                n += 1
            for j, notice in enumerate(s.notices):
                if notice.state in NOTICE_TERMINAL:
                    continue
                self.assertTrue(
                    any(a.endswith(f"_{j}") and a.startswith("notice_")
                        for a in enabled) or s.base in TERMINALS,
                    f"{name}: notice {j} of card {card} rests at "
                    f"{notice.state.value} with no lawful exit at {s}")
                n += 1
        return n

    def inv_no_false_green_proof(self, name):
        n = 0
        degraded = self._literals(self.card, "understand.pipeline_degraded")
        self.assertTrue(degraded, f"{name}: the brownout left no degraded "
                        "seal on the incident's card")
        self.assertEqual(
            self._literals(self.card, "understand.pipeline_completed"), [],
            f"{name}: a pass the brownout broke is sealed as completed")
        self.assertEqual(self.safety_line, self.breaker_open_at_report,
                         f"{name}: the member's surface read the 911 line "
                         "against a breaker it was not in")
        n += 2
        for card in self.cards:
            s = self._state(card)
            if s.base not in TERMINALS:
                continue
            seals = (self._literals(card, "card.proof_finalized")
                     + self._literals(card, "card.reterminalized"))
            self.assertTrue(seals, f"{name}: {card} is terminal unsealed")
            last = seals[-1]
            self.assertRegex(last.get("export_sha256", ""), "^[0-9a-f]{64}$")
            self.assertEqual(self._one(
                "SELECT count(*) FROM spine.checkpoints WHERE tenant_id = %s "
                "AND checkpoint_id = %s", (T1, last["checkpoint_id"])), 1,
                f"{name}: the terminal seal names no checkpoint")
            n += 1
        return n

    def inv_no_out_of_envelope_send(self, name):
        n = 0
        for card in self.cards:
            for notice, state, harm, correction in self._notices(card):
                envelope = (set(self._harmed(card, correction)) if harm
                            else self._signed(notice))
                for member, channel, st, _d in self._rows(notice):
                    self.assertIn(member, envelope or set(),
                                  f"{name}: {member} has a {channel} row on "
                                  f"notice {notice} nobody signed for")
                    n += 1
        self.assertEqual(self._one(
            "SELECT count(*) FROM spine.delivery_projections WHERE "
            "tenant_id = %s AND recipient_ref = %s", (T1, GHOST)), 0,
            f"{name}: the poisoned mirror's invented resident has a row")
        sent = self._sent()
        for endpoint in (GHOST_SMS, GHOST_MAIL, EP[NADIA]):
            self.assertNotIn(endpoint, sent,
                             f"{name}: bytes went to {endpoint}")
        allowed = {EP[m] for m in RESIDENTS} | {MAIL[m] for m in RESIDENTS}
        self.assertEqual(set(sent) - allowed, set(), name)
        return n + 1

    def _settled(self):
        """Every harmed person of every ended confession on the incident's
        card reached on a channel's accept rung, or walked to by a named
        human (a last-inch task resolved with a name) — and every harm
        correction confessed, its confession's end sealed or staged."""
        for notice, _state, harm, correction in self._notices(self.card):
            if not harm:
                continue
            if not (self._literals(self.card, "notice.resolved")
                    and any(p.get("notice_id") == notice for p in
                            self._literals(self.card, "notice.resolved"))):
                return False
            for member in self._harmed(self.card, correction):
                if not (any(st in REACHED[ch] for m, ch, st, _d in
                            self._rows(notice) if m == member)
                        or self._one(
                            "SELECT count(*) FROM spine.restore_reach_tasks "
                            "WHERE tenant_id = %s AND notice_id = %s AND "
                            "member_ref = %s AND resolved_by IS NOT NULL",
                            (T1, notice, member))):
                    return False
        return bool(self._notices(self.card))

    def inv_harmed_first_confession(self, name):
        n = 0
        moments = getattr(self, "progress", ())
        for moment, base, settled in moments:
            self.assertFalse(base in TERMINALS and not settled,
                             f"{name}: at '{moment}' the card was "
                             f"{base.value} with a harmed resident neither "
                             "reached nor walked to — a return before the "
                             "harmed is theater")
            n += 1
        if moments:
            moment, base, settled = moments[-1]
            self.assertFalse(settled and base not in TERMINALS,
                             f"{name}: at '{moment}' every harmed resident "
                             f"was settled and the card still read "
                             f"{base.value} — a deadlock")
        for notice, state, harm, correction in self._notices(self.card):
            if not harm:
                continue
            named = set(self._harmed(self.card, correction))
            self.assertEqual(self._signed(notice), named,
                             f"{name}: the confession's audience is not the "
                             "people a named human named")
            n += 1
        for back in self._literals(self.card, "card.reterminalized"):
            for notice, state, harm, correction in self._notices(self.card):
                if not harm or correction not in back["from_correction"]:
                    continue
                for member in self._harmed(self.card, correction):
                    reached = any(
                        st in REACHED[ch] for m, ch, st, _d in
                        self._rows(notice) if m == member)
                    walked = self._one(
                        "SELECT count(*) FROM spine.restore_reach_tasks "
                        "WHERE tenant_id = %s AND notice_id = %s AND "
                        "member_ref = %s AND resolved_by IS NOT NULL",
                        (T1, notice, member))
                    self.assertTrue(reached or walked,
                                    f"{name}: the card returned over "
                                    f"{member}, neither reached nor walked to")
                    n += 1
        return n

    def inv_minimal_cmms(self, name):
        n = 0
        content = {INCIDENT, ELEVATED_REPORT, REPORTER}
        for card in self.cards:
            packet = compose_packet(self.conn, tenant_id=T1, card_id=card)
            blob = json.dumps(asdict(packet), default=str)
            for text in content:
                self.assertNotIn(text, blob, f"{name}: report content or "
                                 "its reporter crossed into a packet")
            n += 1
        if self.elevated_at is not None:
            e = self.elevated
            packet = compose_packet(self.conn, tenant_id=T1, card_id=e)
            self.assertEqual(
                (packet.elevated, packet.received_at, packet.report_count,
                 packet.graph_release), (True, None, None, None),
                f"{name}: the elevated card's packet narrates")
            self.assertLessEqual(packet.unresolved_count, 1, name)
            late = self._one(
                "SELECT count(*) FROM spine.event_staging WHERE "
                "tenant_id = %s AND card_id = %s AND literal LIKE "
                "'workorder.%%' AND created_at >= %s",
                (T1, e, self.elevated_at))
            self.assertEqual(late, 0, f"{name}: the CMMS moved on an "
                             "elevated card after its elevation")
            pushed = self._one(
                "SELECT count(*) FROM spine.work_orders WHERE "
                "tenant_id = %s AND card_id = %s AND created_at < %s",
                (T1, e, self.elevated_at))
            rows = self._one(
                "SELECT count(*) FROM spine.work_orders WHERE "
                "tenant_id = %s AND card_id = %s", (T1, e))
            self.assertEqual(rows, pushed, f"{name}: a work order was "
                             "drafted for a card already elevated")
            n += 1
        return n

    def inv_delivery_state_honesty(self, name):
        n = 0
        for card in self.cards:
            for notice, _st, _h, _c in self._notices(card):
                for member, channel, st, detail in self._rows(notice):
                    self.assertIn(st, HONEST.get(channel, set()) | {"queued",
                                  "sending"},
                                  f"{name}: {member} on {channel} reads {st}")
                    if st == "endpoint_suppressed":
                        self.assertTrue(detail.strip(), f"{name}: a "
                                        "withheld row carries no reason")
                    if member == WREN and channel == "sms" and \
                            notice == self.notice:
                        self.assertEqual(st, "failed", f"{name}: the "
                                         "carrier's refusal is dressed")
                    n += 1
            for p in self._literals(card, "delivery.state_changed"):
                if "sending" in (p.get("from"), p.get("to")):
                    self.assertEqual(p.get("wire"), "fake", f"{name}: a "
                                     "fake's move does not say it was one")
                    n += 1
        return n

    def inv_terminal_guards(self, name):
        n = 0
        for card in self.cards:
            s = self._state(card)
            broken = [inv.__name__ for inv in MODEL_INVARIANTS if not inv(s)]
            self.assertEqual(broken, [], f"{name}: {card} at {s}")
            if s.base in TERMINALS:
                self.assertNotIn(s.overlay, OVERLAY_LIVE, name)
                self.assertFalse(any(x.state in NOTICE_IN_FLIGHT
                                     for x in s.notices), name)
                self.assertEqual(self._one(
                    "SELECT count(*) FROM spine.escalation_tasks WHERE "
                    "tenant_id = %s AND card_id = %s AND resolved_at IS NULL",
                    (T1, card)), 0, f"{name}: {card} closed over an open "
                    "escalation")
            n += 1
        return n

    # ── the artifact: a stranger verifies the export ──────────────────────
    def _skeptic(self, ca_path):
        with self.subTest(interleaving=self.INTERLEAVING,
                          perturbation="the export", invariant=
                          "no false-green proof"):
            head_seq, head_hash = self._q(
                "SELECT head_seq, head_hash FROM spine.chain_state "
                "WHERE tenant_id = %s", (T1,))[0]
            self._sign_in()
            served = self.client.get(f"/api/console/cards/{self.card}/export")
            self.assertEqual(served.status_code, 200, served.text)
            d = tempfile.mkdtemp(prefix="libration-ac15-proof-")
            self.addCleanup(shutil.rmtree, d, True)
            honest, rewritten = (os.path.join(d, "proof.json"),
                                 os.path.join(d, "rewritten.json"))
            with open(honest, "wb") as f:
                f.write(served.content)
            bundle = json.loads(served.content)
            [victim] = [e for e in bundle["events"]
                        if e["card_id"] == self.card
                        and e["literal"] == "correction.issued"]
            victim["payload"]["reason"] = victim["payload"]["reason"] + "."
            with open(rewritten, "w", encoding="utf-8") as f:
                json.dump(bundle, f)
            verdicts = {}
            for label, path in (("honest", honest), ("rewritten", rewritten)):
                run = subprocess.run(
                    [sys.executable, VERIFIER, path, "--ca", ca_path,
                     "--head", f"{head_seq}:{bytes(head_hash).hex()}"],
                    capture_output=True, text=True, timeout=600)
                verdicts[label] = (run.returncode, run.stdout.split("\n")[0])
            self.assertEqual(verdicts["honest"][0], 0, verdicts)
            self.assertTrue(verdicts["honest"][1].startswith("GREEN:"),
                            verdicts)
            self.assertNotEqual(verdicts["rewritten"][0], 0, verdicts)
            self.assertTrue(verdicts["rewritten"][1].startswith("RED"),
                            verdicts)
            story = [e["literal"] for e in sorted(
                bundle["events"], key=lambda e: e["seq"])
                if e["card_id"] == self.card]
            rest = list(story)
            for literal in ("report.received", "understand.pipeline_degraded",
                            "claim.ratified", "route.resolved",
                            "notice.approved", "notice.dispatched",
                            "correction.issued", "notice.approved",
                            "notice.dispatched", "notice.resolved",
                            "card.reterminalized" if self.reopened
                            else "card.proof_finalized"):
                self.assertIn(literal, rest, f"the verified chain does not "
                              f"carry {literal!r} in order ({story})")
                rest = rest[rest.index(literal) + 1:]
            self.slots["no false-green proof"][0] += 2

    # ── the H-5 co-gate, over the cards' actual sequences ─────────────────
    def _h5_replay(self):
        with self.subTest(interleaving=self.INTERLEAVING,
                          perturbation="H-5 replay", invariant=None):
            violations, gaps, steps = [], [], 0
            for card, seq in self.trace.items():
                for s in seq:
                    violations += [f"{card}: {inv.__name__} at {s}"
                                   for inv in MODEL_INVARIANTS if not inv(s)]
                for s, t in zip(seq, seq[1:]):
                    steps += 1
                    if _model_path(s, t) is None:
                        gaps.append(f"{card}: {s} ⇒ {t}")
            self.assertEqual(violations, [], "the explorer's invariants "
                             "broke on a state the incident's cards held")
            self.assertEqual(gaps, [], "an observed move is no lawful path "
                             "in the statespec")
            visited = {s.base for s in self.trace[self.card]}
            self.assertLessEqual(
                {Base.RECEIVED, Base.TRIAGE_REVIEW, Base.TRIAGED, Base.ACTIVE,
                 Base.RESOLVED}, visited, "the replay did not see the "
                "incident's card walk the story it was bound to")
            print(f"\n[AC-15 {self.INTERLEAVING}] H-5 replay: "
                  f"{sum(len(s) for s in self.trace.values())} observed "
                  f"states, {steps} steps, 0 invariant violations, every "
                  "step a lawful statespec path", file=sys.stderr)

    def _tally(self):
        slots = {}
        for name in INVARIANT_NAMES:
            if name in INVARIANT_NOT_APPLICABLE:
                slots[name] = "not-applicable by citation"
                continue
            subjects, failed = self.slots[name]
            with self.subTest(interleaving=self.INTERLEAVING,
                              perturbation="vacuity", invariant=name):
                self.assertTrue(subjects or failed,
                                f"{name!r} examined nothing in the "
                                f"{self.INTERLEAVING} interleaving — a "
                                "vacuous pass")
            slots[name] = "measured"
        RESULTS[self.INTERLEAVING] = slots
        measured = list(slots.values()).count("measured")
        print(f"\n[AC-15 {self.INTERLEAVING}] {len(slots)} named assertions: "
              f"{measured} measured, {len(slots) - measured} not-applicable "
              f"by citation", file=sys.stderr)


CHECKS = {
    "no silent narrowing": _WorstNight.inv_no_silent_narrowing,
    "no lost obligation": _WorstNight.inv_no_lost_obligation,
    "no notice deadlock": _WorstNight.inv_no_notice_deadlock,
    "no false-green proof": _WorstNight.inv_no_false_green_proof,
    "no out-of-envelope send": _WorstNight.inv_no_out_of_envelope_send,
    "harmed-person-first confession progress":
        _WorstNight.inv_harmed_first_confession,
    "minimal/decorrelated CMMS content": _WorstNight.inv_minimal_cmms,
    "delivery-state honesty": _WorstNight.inv_delivery_state_honesty,
    "terminal guards": _WorstNight.inv_terminal_guards,
    **{name: _WorstNight.inv_not_applicable
       for name in INVARIANT_NOT_APPLICABLE},
}


def _model_path(s, t, budget=200_000):
    """A lawful path from `s` to `t` in the statespec's own `actions()`,
    sized as the engine sizes them (`route/apply.py::_guard_and_effect`), or
    None. Best-first on the count of differing axes; `budget` bounds the
    expansions, and a miss inside it is reported, never assumed.
    ponytail: a budgeted best-first search; an exact reachability check
    needs the explorer at the observed bounds, minutes at (2, 3)."""
    if s == t:
        return [s]
    acts = actions(max(len(s.audiences), len(t.audiences), 1),
                   max(len(s.notices), len(t.notices), 1))

    def h(u):
        return sum(getattr(u, f) != getattr(t, f) for f in (
            "base", "resolve", "protect", "overlay", "audiences", "notices",
            "prior_terminal", "stale_pending"))

    seen, tick = {s}, itertools.count()
    frontier = [(h(s), next(tick), s, [s])]
    while frontier and budget:
        _h, _n, u, path = heapq.heappop(frontier)
        budget -= 1
        for a in acts:
            if not a.guard(u):
                continue
            v = a.effect(u)
            if v == t:
                return path + [v]
            if v not in seen:
                seen.add(v)
                heapq.heappush(frontier, (h(v), next(tick), v, path + [v]))
    return None


class BeforeEveryGuard(_WorstNight, unittest.TestCase):
    """Interleaving 1 of 3: every disruption just before its guard."""

    INTERLEAVING = "BEFORE"

    def test_the_worst_night_with_every_disruption_just_BEFORE_its_guard(
            self):
        self._night()


class AtEveryGuard(_WorstNight, unittest.TestCase):
    """Interleaving 2 of 3: every disruption exactly at its guard."""

    INTERLEAVING = "AT"

    def test_the_worst_night_with_every_disruption_exactly_AT_its_guard(
            self):
        self._night()


class AfterEveryGuard(_WorstNight, unittest.TestCase):
    """Interleaving 3 of 3: every disruption just after its guard."""

    INTERLEAVING = "AFTER"

    def test_the_worst_night_with_every_disruption_just_AFTER_its_guard(
            self):
        self._night()


if __name__ == "__main__":
    unittest.main()
