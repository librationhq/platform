"""THE HEARTBEAT — one process, one campus, the loop driving ITSELF.

**THE MEASURED FACT THAT RULED THIS FILE (founder ruling C2-1, THE SECOND
COUNCIL 2026-08-13):** *"run_send + fold_staging have ZERO production
callers; understand/assess/confession have no routes — the loop is a
door-proven anatomy with no heartbeat."* Every organ below was already
built, already witnessed, and already unreachable from any running
process: the only thing that had ever called them was a test. This module
is the clock they hang off.

**IT IS AN ORCHESTRATOR AND IT LIVES ABOVE THE LAYERS** — `walk.py`'s own
placement law (*"1b lives ABOVE the layers, never inside one … an
orchestrator that depends on both, and that neither depends on, is where
the wire belongs"*), which is why it sits at `packages/spine/` beside
`walk.py` rather than inside `notify/` or `understand/`. `intake/worker.py`
is a DIFFERENT process with a different law (rate, not speed) and is not
replaced by this one; the two are siblings.

## THE BEAT, IN LAWFUL ORDER

  1. **UNDERSTANDING** — cards sitting on `received` are walked through the
     REAL pipeline (`walk.understand_route_and_draft` → `run_pipeline`), then
     drafted (`notify.draft.assess_and_draft`). The trigger is the CARD's
     OWN STATE, which is why neither organ gets an HTTP route: see THE
     ROUTE QUESTION below.
  2. **THE CLOCK A HUMAN SET** — notices whose own expiry has passed are
     ENDED (`lifecycle.expire_due_notice`, Q-35), their held rows
     withdrawn with that clock as the reason. It runs BEFORE the wire so
     nothing that is over gets a chance at it.
  3. **DISPATCH** — approved notices are armed on §5.7's rail, the rail is
     drained through `notify.send.run_send`, and held rows whose clock has
     elapsed are released (`release_deferred`). Every one of those goes
     through the REAL fence: a freeze refuses, a revocation refuses, the
     cap refuses, a suppression is recorded per person.
  4. **THE LAST INCH** — `open_restore_reach_tasks` opens the tasks a named
     human must work, and seals that it did.
  5. **THE CHAIN** — `fold_staging` folds this beat's staged events into
     the hash chain, and (only when a TSA signer is configured) anchors
     the cards whose folded events are not yet under a Merkle leaf.

Fold is LAST on purpose: everything the beat sealed lands in the chain
before the process sleeps, and a correction a human staged through the
console becomes a FOLDED event — which is the only kind
`authorize_confession_send` will confess to — by the next beat.

## THE ROUTE QUESTION, MEASURED AND ANSWERED PER ORGAN

The ruling's words were *"the dispatch worker … + the missing organ
routes"*, and the four organs the rehearsal named as routeless were
understand · assess/draft · dispatch · confession. Measured at tip:

  * **understand and assess/draft need NO route, and building one would be
    the wrong shape.** `run_pipeline` is STATE-DRIVEN: `enter_understanding`
    is a compare-and-swap `received → understanding`, `_seal_pipeline` moves
    `understanding → triage_review`, `walk._advance_to_triaged` moves
    `understanding → triaged`. Nothing about that hop is a human's decision
    — §5.5/§5.1 are explicit that the machine does everything it may do on
    its own and then STOPS at the draft. A `POST /understand/{card}` would
    be a button whose only lawful caller is a machine, and it would let a
    caller drive the model with a card id and no ceremony. So the WORKER is
    the trigger, and that is a deviation from the ruling's letter in favour
    of its point (*"the loop driving itself"*). **Flagged §11-A36 for his
    hand** — if he wants a re-run/kick button on the operator console, it
    is a different act (a named human re-driving a stalled card) and it
    gets its own ceremony.
  * **the dispatch worker IS this file.** No route: a send is not a thing a
    caller asks for; it is what the fence permits after a human approved.
  * **the confession DOES need routes, and they are built** — in
    `api/console_api.py`, because both halves are a named human's grave
    act: `POST /cards/{id}/corrections` (the human NAMES who was harmed)
    and `POST /cards/{id}/confessions` (the human seats the expiry §5.6's
    triad requires and nothing may default). Between them sits this
    worker's fold, which is what makes the correction a sealed event.

## WHAT THIS PROCESS MAY NOT INVENT — THE FOUR INJECTED SEAMS

Every seam below is an ARGUMENT with no default, and an unconfigured seam
makes its organ report `unconfigured` rather than pretend (§8.4: *"honest
visibility, never a pretended NOC"*). Each one is a value this repo has
already refused to default, and the refusals are not mine:

  * `understanding` — the model `call`, the per-card prompts, `model_for`
    and the taxonomy release. `taxonomy.py`: *"AND THERE IS NO DEFAULT
    RELEASE … a module-level fallback would seal a release id nobody chose
    into an unerasable row"*. `pipeline.py`: `model_for` had a silent
    `("fake-model","v0")` and a door called it a P1. `router.build_call`
    refuses without a funded key. **`main()` NOW ASSEMBLES THIS SEAM FOR
    REAL** (`assemble_understanding`, ARC-ζ / founder ruling C3-1a) — the
    call comes from `router.build_call` over the door-proven transport, the
    breaker from `durable_health`, the release from the founder's own
    `spine.releases` row, **the model and its price from his RATIFIED ROWS**
    (`ai_model_routing` / `ai_model_prices`, 0105 — D-094, ratified on THE
    HANDOFF 2026-08-20) — and it still refuses to invent the ingredients
    nothing ratifies: the funded key, an unratified route or price, and
    the calendar window. `understanding_gaps` returns those BY NAME, so an
    unconfigured campus says what is owed rather than only that it is off.
  * `adapter` — the SMS seam. There is no provider, no credential and no
    network behind it in this repo (`sms.py`); the real Twilio adapter
    lands at the wire gate. Unconfigured ⇒ nothing is claimed, nothing is
    driven, and the rail is left exactly where it was.
  * `sign` — the RFC-3161 TSA. `anchor.py`: *"which TSA is trusted is a
    FOUNDER/config choice, named here and never invented"*. Unconfigured ⇒
    the beat still FOLDS (the chain advances) and simply does not anchor.
  * `understanding.health` — the provider breaker, and it rides the SAME
    bundle rather than being derived here. **That is a measured choice, not
    tidiness:** the obvious version built `DbProviderHealth` from
    `conn.info.dsn`, and psycopg does not return the PASSWORD in that
    string — so the breaker's own connections would have failed
    authentication on any password-protected campus, silently turning the
    durable breaker back into the always-closed one Q-14 exists to abolish.
    `api/app.py` builds it from the DSN it holds; so does
    `assemble_understanding` (from `SPINE_DATABASE_URL`, the one variable
    this process cannot run without), and `walk.py` already refuses a
    `health=None` default for the same reason.

## THE ONE NEW ACT, DECLARED RATHER THAN SLIPPED IN

**ARMING.** `authorize_confession_send` arms its own rail item; NOTHING in
`packages/` has ever armed an ORDINARY approved notice — every send witness
in the repo hand-INSERTs one (the rehearsal's `_arm` says so). A dispatch
worker with nothing to drain is not a heartbeat, so `_arm_approved` below
mints the `notice.dispatch` row for an ORDINARY notice a named human has
approved and that carries no rail item yet. **ORDINARY is a fence, not a
description** — `AND NOT n.harm_correction`, because the ARC-ε door proved
what its absence costs: the worker armed and FLEW a stranded confession, on
an expiry nobody chose, to a person we had already harmed. A confession is
armed by `authorize_confession_send` and by nothing else, ever; the reasons
are at `_arm_approved`. **It mints no authority:** the outbox row is
a work item, and every question of whether this send may happen is
re-derived from the approval, the tokens, the freeze, the cap and the
signed snapshot INSIDE `claim_for_send`/`proceed_to_wire` at the moment of
the wire. It is NOT in `record_approval`, and that is measured rather than
chosen: `compose_and_approve_confession` calls `record_approval`, so arming
there would arm every confession twice and the confession's own double-arm
guard would then refuse the confession it just composed.

**§11-A37 IS RULED, BOTH HALVES (founder ruling C3-2, THE THIRD COUNCIL
2026-08-13):** *"WORKER ARMS + UNIQUE INDEX — DECIDE and DRIVE stay separate
powers; the rail's double-arm refusal becomes SCHEMA law."* So the placement
STANDS where it is — the approve route DECIDES and this worker DRIVES, and a
notice approved while the worker is down is armed on the worker's clock —
and the ceiling the arming used to carry is gone: migration 0097 puts a
UNIQUE index on `(tenant_id, payload_ref->>'notice_id') WHERE
side_effect_type = 'notice.dispatch'`, so a second rail item for one notice
is now IMPOSSIBLE rather than merely refused.

## WHAT THIS WORKER DOES NOT DO, NAMED SO IT IS OWED RATHER THAN FORGOTTEN

  * **`expire_due_notices` WAS on this list, and its being here was the
    defect.** The first cut of this file reasoned that a lifecycle sweeper
    was out of scope, and the door proved what that cost within one run: a
    confession authorized with a three-second expiry, held by a freeze,
    lifted after the clock passed — and the next beat SENT it, then parked
    the notice `notice_active` carrying a past expiry forever. A worker
    that drives a wire and does NOT run the sweeper that ends a notice is
    the machinery for exactly that. **It is organ 2 now** (and the fence
    grew the expiry leg it never had), so this entry stays as the RECORD
    of a wrong call rather than being deleted — a list that quietly loses
    the item it got wrong teaches nothing.
  * **`resume_send` and `mark_ambiguous` are not run.** They are crash
    recovery, and `mark_ambiguous` needs an `older_than_seconds` its own
    docstring calls *"the operator's promise"* — an unratified number. A
    worker that picked one would be inventing the moment at which we stop
    waiting for a provider to answer about a person.
  * **No dead-letter, no reaper.** `dispatch.py` declares both as missing
    and they still are: an item the fence refuses returns to `pending` and
    is retried on the NEXT beat, forever, with `attempt_count` climbing and
    no page. This worker makes that gap REACHABLE (before it, nothing
    claimed at all), which is an honest cost of a heartbeat and is why the
    per-item refusal rides the beat's return where an operator's future
    surface can read it.
  * **A card that reached `triaged` with no notice is not re-drafted.**
    `assess_and_draft` is not idempotent (its own F4: a second call seals a
    second snapshot and drafts a second notice), so drafting happens once,
    in the same beat as the understanding that produced it. A crash between
    the two leaves a routed card with no notice and no automated recovery —
    the same class `walk.py` already declares for its own seal/move gap.
  * **Liveness WAS a log line and nothing more, and §11-A38 is now RULED
    (founder ruling C3-4, THE THIRD COUNCIL 2026-08-13, his words exactly:
    *"A38 HONEST MIDDLE (last-beat timestamp on the posture read — a fact,
    never a pretended NOC)"*).** The beat's LAST act stamps
    `spine.tenants.last_beat_at` (0098) and `console/posture.py` serves it;
    the rail renders an elapsed
    age with no colour and no verdict, and `NULL` reads as "no heartbeat
    recorded". What is still NOT built is everything §8.4 warns about: no
    verdict, no threshold, no green light, no page. This entry stays on
    the list because the honest middle is a fact on a screen and not a
    monitor — nothing anywhere WATCHES this column.

## ONE CAMPUS PER PROCESS, AND THE ISOLATION LAW

`intake/worker.py`'s law, verbatim in force here: a worker cannot enumerate
tenants for itself (`spine.tenants` is FORCE-RLS'd), so multi-tenant
scheduling is an orchestrator's job. One tenant, one connection, autocommit
— which is not a preference: `dispatch.py`'s fence, `restore_reach`'s
resolve (ARC-β P2-1) and `confession.py`'s lease ALL refuse a connection
that is not autocommit and idle, because their fail-closed writes must be
durable independently of a caller's transaction.

**EVERY ORGAN IS ISOLATED.** One organ raising never ends the beat and
never skips the ones after it: the failure is caught, named by TYPE and
sentence in the beat's return, logged, and the loop goes on. A beat that
died on its first bad card would stop folding the chain for a campus.

2026-09-15 exchange candidate continuation of the historical beat description:
Dispatch now reclaims expired unexecuted claims, prepares pending work,
continues recorded dispatching notices, releases due rows, and consumes exact
fold outcomes from earlier beats. Fold still runs last. Acknowledgment is a
bounded initial-work handoff fact, not provider delivery or protective
completion. Aggregate sending/ambiguous/unbound counts expose unfinished
engineering; they are not an operator page or a complete recovery mechanism.

2026-09-19 prospective owner integration clarifies that inherited ordering:
chain follows dispatch but precedes ratified routing, stale escalation, paging
and the final liveness mark. It is not the last operation of the full beat.
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import signal
import sys
import time
from collections import namedtuple
from datetime import datetime, timezone
from functools import partial

import psycopg
from uuid import UUID

from appeal_security_fence import enter_security_admission, enter_source_write

from packages.spine.intake.damper import WORLD
from packages.spine.escalation import sweep_stale
from packages.spine.paging import sweep_pages
from packages.spine.notify.dispatch import EpochStale
from packages.spine.notify.draft import assess_and_draft
from packages.spine.notify.lifecycle import due_notice_ids, expire_due_notice
from packages.spine.notify.restore_reach import open_restore_reach_tasks
from packages.spine.notify.send import release_deferred, run_send
from packages.spine.reasons import has_visible_character
from packages.spine.route.apply import route_card
from packages.spine.route.resolve import Assignment
from packages.spine.store.anchor import checkpoint_card, checkpoint_tenant
from packages.spine.store.fold import fold_staging
from packages.spine.tenancy import (
    TenantContextError, assert_session_tenant, tenant_transaction)
from packages.spine.triage.ratify import RATIFICATION_LITERALS
from packages.spine.understand.health_store import (
    HEALTH_PROVIDER, DbProviderHealth, health_provider)
from packages.spine.understand.pipeline import BUDGETS, PassInProgress, _card_lease
from packages.spine.understand import pass_basis
from packages.spine.understand.prompts import (
    graph_release_in_force, prompts_for as ratified_prompts)
from packages.spine.understand.router import (NoRatifiedRoute, PROVIDERS,
                                              UnpricedPair, build_call,
                                              price_in_force, route_in_force)
from packages.spine.window import assemble_window
from packages.spine.walk import (_advance_to_triaged,
                                understand_route_and_draft)

log = logging.getLogger(__name__)

#: The un-defaultable inputs `run_pipeline` demands, as ONE argument.
#: `prompts_for(conn, card_id, step, card_so_far)` is the seam founder
#: ruling **P-1** named (`A40-PROMPT-RAT 2026-08-15`) — PER STEP, so
#: `_round_prompts` can hand each step the card so far. It is a CALLABLE
#: for the same reason `model_for` is: a single fixed dict would send one
#: prompt for every report on the campus, which is a stub wearing the
#: pipeline's clothes. **The text it assembles is HIS now**
#: (`understand/prompts.py`, the nine ratified texts); the CONNECTION is
#: the first argument because the builder reads the report, the release and
#: the graph, and `main` assembles this bundle on a connection it closes.
#: `window_at(now) -> str` is a CALLABLE for a sharper reason than either of
#: its siblings, and a door named it: the mind is assembled ONCE, at boot, and
#: a calendar window is definitionally time-varying. A frozen string would be
#: right for part of a day and wrong for the rest of it — a worker booted in
#: the morning would route every 2 a.m. card to a desk that is dark, which is
#: the exact harm `resolve.py` names (*"a routing decision that cheerfully
#: assigns a closed desk is a card nobody picks up until morning"*). It is the
#: shape A40's eventual ruling needs anyway: business hours are a function of
#: the campus's clock, never a constant.
#: `provider` (0105, D-094) rides LAST with a `None` default: the allowlist
#: key the bundle's `call` was built for, sealed into `ai_runs.provider` on
#: every step the pass records. `None` is the legacy shape — a witness's
#: stub bundle, or anything assembled before the router — and seals NULL.
Understanding = namedtuple(
    "Understanding", "call prompts_for model_for taxonomy_release "
                     "window_at health provider capture_inputs fictional_runtime", defaults=(None, False, None))

#: **A COURTESY TO THE BEAT'S WALL CLOCK, NOT A RATE LIMIT** — the same
#: distinction `intake/worker.py::MAX_ROWS_PER_CHANNEL` draws, and for a
#: sharper reason: understanding is EIGHT model calls per card under a 30s
#: per-round backstop, so an unbounded first organ would starve the
#: dispatch that follows it. The queue is not dropped, only deferred to
#: the next beat. No ratified value exists; this is a knob.
CARDS_PER_BEAT = 10

#: The standing interval. Unratified and deliberately a knob: no canon
#: names a dispatch cadence. Shorter only means work starts sooner.
BEAT_SECONDS = 30

#: A world failure must not kill the standing process — it reconnects
#: (`intake/worker.py`'s measured lesson: a worker that keeps ticking
#: against a dead connection reports "backing off" forever).
BACKOFF_SECONDS = 30

#: Set by the SIGTERM/SIGINT handler that `run_forever` installs. A signal
#: is a PROCESS fact, so the flag is a module fact; a library caller of
#: `beat` installs no handler and is never interrupted by this.
_STOPPING = False


def _stop_requested() -> bool:
    return _STOPPING


def _connect(dsn: str, tenant_id: str):
    """`intake/worker.py::_connect`, verbatim in intent: autocommit, with
    the tenant GUC applied AT CONNECT.

    ~~"A connection that came back without its context would be RLS-blind
    and would report an empty campus"~~ — RETIRED 2026-08-27 (Movement 3,
    the Thirteenth Council): that sentence is true only WHERE RLS BINDS,
    and on the role this tree actually ships (superuser via
    SPINE_DATABASE_URL — `console_api.py::_conn`'s measured family) RLS is
    INERT: a context-less connection reads EVERY campus, full and valid,
    which is worse. The codebase held both beliefs at once and exactly one
    was true of the shipped role; this docstring was in the wrong family.
    THE ONE TRUE SENTENCE: the GUC is what `spine.current_tenant()`-keyed
    predicates and `assert_session_tenant` scope by, on ANY role — and it
    becomes RLS's own key the day the deployment connects as 0116's
    `spine_app` (NOSUPERUSER NOBYPASSRLS, the Q8 ruling: "the first thing
    that ever ships is the clean thing"), which the apply harness proves
    binds."""
    conn = psycopg.connect(dsn, autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
    except Exception:
        conn.close()
        raise
    return conn


# ── organ 1: understanding ───────────────────────────────────────────────
def _pending_cards(conn, *, tenant_id: str, limit: int, capture_inputs: bool = False) -> list[tuple]:
    if capture_inputs:
        # The actual capture owns the bounded input list; enumeration needs
        # only card identities and must not aggregate unlimited report IDs.
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute("SELECT c.card_id FROM spine.cards c WHERE c.tenant_id=%s "
                "AND c.base IN ('received','understanding') AND EXISTS "
                "(SELECT 1 FROM spine.reports r WHERE r.tenant_id=c.tenant_id AND r.card_id=c.card_id) "
                "ORDER BY c.created_at,c.card_id LIMIT %s", (tenant_id,limit))
            return [(str(row[0]), []) for row in cur.fetchall()]
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT c.card_id, array_agg(r.report_id ORDER BY r.received_at, r.report_id) FROM spine.cards c JOIN spine.reports r ON r.tenant_id = c.tenant_id   AND r.card_id = c.card_id WHERE c.tenant_id = %s AND c.base IN ('received', 'understanding') GROUP BY c.card_id, c.created_at ORDER BY c.created_at, c.card_id LIMIT %s", (tenant_id, limit))
        return [(str(c), [f'report:{r}' for r in refs]) for c, refs in cur.fetchall()]


def _recover_sealed_strand(conn, *, tenant_id: str, card_id: str) -> bool:
    # Actual admission serializes recovery with a new start, even though this
    # caller precedes the pipeline's session lease.
    enter_security_admission(conn, tenant_id=tenant_id)
    head = conn.execute("SELECT pass_id FROM spine.understanding_pass_heads "
        "WHERE tenant_id=%s AND card_id=%s", (tenant_id,card_id)).fetchone()
    if head is not None:
        basis = pass_basis.read_current_pass_basis(conn, tenant_id=UUID(tenant_id), card_id=UUID(card_id))
        if (basis.status != "current" or basis.handle is None
                or basis.literal != "understand.pipeline_completed"
                or basis.route != "continue" or basis.receipt_status not in ("pending", "sealed")):
            return False
        _advance_to_triaged(conn, tenant_id=tenant_id, card_id=card_id)
        return True
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT EXISTS (SELECT 1 FROM spine.event_staging WHERE   tenant_id = %s AND card_id = %s   AND literal = 'understand.pipeline_completed') OR EXISTS (SELECT 1 FROM spine.events WHERE   tenant_id = %s AND card_id = %s   AND literal = 'understand.pipeline_completed')", (tenant_id, card_id, tenant_id, card_id))
        if not cur.fetchone()[0]:
            return False
    _advance_to_triaged(conn, tenant_id=tenant_id, card_id=card_id)
    return True


def _require_draft_database(draft_dsn: str | None) -> str:
    """A missing connection is configuration failure, before routing work."""
    if not isinstance(draft_dsn, str) or not draft_dsn.strip():
        raise ValueError("Drafting requires its explicitly configured database connection.")
    return draft_dsn


def _open_retained_cards(conn, *, tenant_id: str) -> list[str]:
    """Separate bounded recovery page; human visibility does not hide open work."""
    with conn.cursor() as cur:
        assert_session_tenant(cur,tenant_id)
        cur.execute('SELECT h.card_id FROM spine.understanding_pass_heads h '
            'JOIN spine.understanding_passes p USING(tenant_id,card_id,pass_id) '
            'WHERE h.tenant_id=%s AND NOT EXISTS(SELECT 1 FROM spine.understanding_pass_conclusions x '
            'WHERE x.tenant_id=h.tenant_id AND x.card_id=h.card_id AND x.pass_id=h.pass_id) '
            'ORDER BY p.started_at,h.card_id LIMIT %s',(tenant_id,CARDS_PER_BEAT))
        return [str(r[0]) for r in cur.fetchall()]


def _recover_durable_head_owned(conn, *, draft_dsn, tenant_id, card_id, runtime):
    """Resolve existing facts or route unknown work to humans, without another POST."""
    from uuid import UUID
    from packages.spine.understand.pipeline import (_persistence_unit,_PassState,_seal_pipeline,
        _land_the_card,BUDGETS)
    from inference_stage_acceptance import require_current_fictional_results
    from inference_terminal_store import project_fictional_nonpositive
    from qualification_store import QualificationUnavailable
    draft_dsn=_require_draft_database(draft_dsn)
    with _card_lease(conn,tenant_id,card_id):
        with _persistence_unit(conn,persistence_dsn=draft_dsn,tenant_id=tenant_id,admission=True) as work:
            work.execute('SELECT spine.assert_fictional_attempt_scope(%s,%s)',(tenant_id,runtime.scope_id))
            row=work.execute('SELECT h.pass_id,h.generation,x.staging_id,x.run_refs,x.route,x.literal '
                'FROM spine.understanding_pass_heads h LEFT JOIN spine.understanding_pass_conclusions x '
                'USING(tenant_id,card_id,pass_id) WHERE h.tenant_id=%s AND h.card_id=%s',
                (tenant_id,card_id)).fetchone()
            if row is None or row[0] is None:
                return {'status':'absent','attempt_ids':()}
            handle=pass_basis.PassHandle(UUID(tenant_id),UUID(card_id),row[0],row[1])
            attempts=work.execute('SELECT a.attempt_id,m.settlement_id,m.acceptance_id,m.run_id,m.staging_id, '
                'x.attempt_id FROM spine.inference_attempts a LEFT JOIN spine.inference_terminal_meters m '
                'USING(tenant_id,attempt_id) LEFT JOIN spine.inference_stage_results x USING(tenant_id,attempt_id) '
                'WHERE a.tenant_id=%s AND a.card_id=%s AND a.pass_id=%s ORDER BY a.step',
                (tenant_id,card_id,handle.pass_id)).fetchall()
        identities=tuple(str(a[0]) for a in attempts)
        if row[2] is not None:
            # Complete immutable conclusions only have the existing advance-only
            # recovery. No lost private completion is reconstructed or rerun.
            if row[4:] == ('continue','understand.pipeline_completed'):
                try:
                    with _persistence_unit(conn,persistence_dsn=draft_dsn,tenant_id=tenant_id,admission=True) as work:
                        require_current_fictional_results(work,pass_handle=handle,
                            run_refs={k:UUID(v) for k,v in row[3].items()},scope_id=runtime.scope_id,
                            next_step='effect',conclusion_id=row[2])
                        basis=pass_basis.read_current_pass_basis(work,tenant_id=UUID(tenant_id),card_id=UUID(card_id))
                        if (basis.status!='current' or basis.staging_id!=row[2]
                                or basis.receipt_status not in ('pending','sealed')):
                            raise ValueError('Current conclusion receipt is unavailable.')
                        _advance_to_triaged(work,tenant_id=tenant_id,card_id=card_id)
                    return {'status':'advanced','attempt_ids':identities}
                except Exception:
                    # Unknown owner outcomes are reconciled by current card state;
                    # absence of a result never implies another transport grant.
                    pass
            with _persistence_unit(conn,persistence_dsn=draft_dsn,tenant_id=tenant_id,admission=True) as work:
                state_row=work.execute('SELECT base,clock_timestamp()-created_at >= %s::interval '
                    'FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
                    (str(BUDGETS['card_landing_seconds'])+' seconds',tenant_id,card_id)).fetchone()
            if state_row is not None and state_row[0]=='understanding' and state_row[1]:
                state=_PassState(capture_requested=True,handle=handle,runtime=runtime)
                _land_the_card(conn,tenant_id,card_id,BUDGETS['card_landing_seconds'],
                    persistence_dsn=draft_dsn,state=state)
                return {'status':'review','attempt_ids':identities}
            return {'status':'waiting','attempt_ids':identities}
        # Each projection has its own owner: a prior card lock cannot precede
        # the next projection's potential global qualification observation.
        for attempt,settlement,accept,run,staging,projected in attempts:
            if settlement is None or projected is not None:
                continue
            try:
                with _persistence_unit(conn,persistence_dsn=draft_dsn,tenant_id=tenant_id,admission=True) as work:
                    project_fictional_nonpositive(work,tenant_id=UUID(tenant_id),attempt_id=attempt,
                        settlement_id=settlement,acceptance_id=accept,run_id=run,staging_id=staging)
            except Exception:
                pass  # the retained unresolved fact remains a local recovery obligation
        with _persistence_unit(conn,persistence_dsn=draft_dsn,tenant_id=tenant_id,admission=True) as work:
            refs=work.execute('SELECT step,run_id FROM spine.ai_runs WHERE tenant_id=%s AND card_id=%s '
                'AND understanding_pass_id=%s ORDER BY step',(tenant_id,card_id,handle.pass_id)).fetchall()
            if len({r[0] for r in refs})!=len(refs):
                raise ValueError('Ambiguous interrupted pass run map.')
        state=_PassState(capture_requested=True,handle=handle,runtime=runtime,
            run_refs={step:str(run) for step,run in refs})
        _seal_pipeline(conn,tenant_id,card_id,'understand.pipeline_degraded',[],[],gated=False,
            route='triage_review',build_failed='PassReconciliationRequired',
            persistence_dsn=draft_dsn,state=state)
        return {'status':'review','attempt_ids':identities}


def _recover_sealed_strand_owned(conn, *, draft_dsn: str, tenant_id: str, card_id: str) -> bool:
    draft_dsn = _require_draft_database(draft_dsn)
    if conn.closed or not conn.autocommit or conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE:
        raise TenantContextError('Recovery entry requires an idle autocommit worker connection.')
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
    with _card_lease(conn, tenant_id, card_id):
        with psycopg.connect(draft_dsn, autocommit=True) as recovery_conn:
            with tenant_transaction(recovery_conn, tenant_id=tenant_id):
                enter_security_admission(recovery_conn, tenant_id=tenant_id)
                recovered = _recover_sealed_strand(recovery_conn, tenant_id=tenant_id, card_id=card_id)
        return recovered


def _understand(conn, *, tenant_id: str, understanding: Understanding, now: datetime, draft_dsn: str | None, publication_status: dict | None = None) -> dict:
    draft_dsn = _require_draft_database(draft_dsn)
    understood = drafted = 0
    to_a_human = 0
    recovered = 0
    failures = []
    if understanding.fictional_runtime is not None:
        from inference_observation_recovery import sweep_fictional_publications
        from uuid import UUID
        runtime = understanding.fictional_runtime
        publication = sweep_fictional_publications(runtime._publication,
            persistence_dsn=draft_dsn, tenant_id=UUID(str(tenant_id)), scope_id=runtime.scope_id)
        if publication_status is not None:
            publication_status.update(publication)
        from packages.spine.understand.pipeline import reconcile_fictional_runtime
        pending=reconcile_fictional_runtime(understanding.fictional_runtime,
            persistence_dsn=draft_dsn,tenant_id=tenant_id)
        if pending:
            return {'understood':0,'recovered':0,'drafted':0,'to_a_human':0,
                'failures':[],'captured_backpressure':True,'pending_evidence':pending}
    ordinary=_pending_cards(conn,tenant_id=tenant_id,limit=CARDS_PER_BEAT,capture_inputs=understanding.capture_inputs)
    known={v[0] for v in ordinary}
    recoverable=([c for c in _open_retained_cards(conn,tenant_id=tenant_id) if c not in known]
                 if understanding.fictional_runtime is not None else [])
    for card_id,input_refs in [(c,[]) for c in recoverable]+ordinary:
        if understanding.fictional_runtime is not None:
            from packages.spine.understand.pipeline import fictional_recovery_status
            pending=fictional_recovery_status(understanding.fictional_runtime)
            if pending:
                return {'understood':understood,'recovered':recovered,'drafted':drafted,
                    'to_a_human':to_a_human,'failures':failures,
                    'captured_backpressure':True,'pending_evidence':pending}
            try:
                recovery=_recover_durable_head_owned(conn,draft_dsn=draft_dsn,tenant_id=tenant_id,
                    card_id=card_id,runtime=understanding.fictional_runtime)
                if recovery['status']!='absent':
                    recovered+=int(recovery['status']=='advanced')
                    to_a_human+=int(recovery['status']=='review')
                    if recovery['status'] in ('review','waiting'):
                        failures.append({'card_id':card_id,'error':'PassReconciliationRequired',
                                         'attempt_ids':recovery['attempt_ids']})
                    continue
            except PassInProgress:
                continue
            except Exception as exc:
                failures.append({'card_id':card_id,'error':f'recover: {type(exc).__name__}'})
                continue
        try:
            if _recover_sealed_strand_owned(conn, draft_dsn=draft_dsn, tenant_id=tenant_id, card_id=card_id):
                recovered += 1
                continue
        except PassInProgress:
            continue
        except Exception as exc:
            failures.append({'card_id': card_id, 'error': f'recover: {type(exc).__name__}'})
            continue
        graph_release = None if understanding.capture_inputs else graph_release_in_force(conn)
        try:
            walked = understand_route_and_draft(conn, tenant_id=tenant_id, card_id=card_id, call=understanding.call, persistence_dsn=draft_dsn, prompts={} if understanding.capture_inputs else partial(understanding.prompts_for, conn, card_id, taxonomy_release=understanding.taxonomy_release, graph_release=graph_release), input_refs=input_refs, model_for=understanding.model_for, taxonomy_release=understanding.taxonomy_release, graph_release=graph_release, calendar_window=understanding.window_at(now), now=now, health=understanding.health, provider=understanding.provider, capture_inputs=understanding.capture_inputs,fictional_runtime=understanding.fictional_runtime)
            understood += 1
            if walked.get('recovery_attempt_ids'):
                failures.append({'card_id':card_id,'error':'PassReconciliationRequired',
                    'attempt_ids':walked['recovery_attempt_ids']})
            if walked['route'] != 'continue':
                to_a_human += 1
                continue
            if not isinstance(walked['outcome'], Assignment):
                continue
            out = walked['draft']
            drafted += 1 if out['notice_id'] else 0
        except PassInProgress:
            continue
        except Exception as exc:
            failures.append({'card_id': card_id, 'error': f'understand: {type(exc).__name__}'})
    return {'understood': understood, 'recovered': recovered, 'drafted': drafted, 'to_a_human': to_a_human, 'failures': failures}


# ── organ 2: the clock a human set ───────────────────────────────────────
def _expire(conn, *, tenant_id: str, draft_dsn: str | None) -> dict:
    """End the notices whose OWN expiry has passed (Q-35, ruled
    2026-08-08: *"a sweeper MAY expire a notice on the clock a human
    already set"*).

    **THE OTHER HALF OF THE ARC-δ DOOR'S P1, AND IT IS ONLY A HALF.** The
    fence now refuses to send past an expiry (`dispatch.py`, both legs);
    this ENDS the notice so the refusal is not a permanent strand — an
    active notice past its printed clock is *"its own small dishonesty"*,
    and its held rows are withdrawn with the human's own clock cited. The
    two are complementary and the split is by STATE: this sweeps
    `notice_active`, the fence covers `approved` (a notice that never
    dispatched is never swept, and that is exactly the shape the door
    drove — an accumulate-then-wire-later apology).

    **IT USES THE WALL CLOCK, NOT THE BEAT'S `now`, AND THAT IS NOT A
    DETAIL.** The beat's `now` is a DOMAIN input — `assess_and_draft`'s
    impact window brackets it, and a witness or a replay legitimately
    walks a fixture date. Enforcing a human's real-world deadline against
    a fixture clock would expire live notices on a rehearsal's calendar.
    So the sweeper reads the process clock and the fence reads the
    database's; both are wall clocks, and a skew between them only decides
    WHICH of the two refuses first — the notice is refused either way.
    """
    if not isinstance(draft_dsn, str) or not draft_dsn.strip():
        raise ValueError("Expiration requires its explicitly configured database connection.")
    if (conn.closed or not conn.autocommit
            or conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE):
        raise TenantContextError("Expiration entry requires an idle autocommit worker connection.")
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
    cutoff = datetime.now(timezone.utc)
    ended = []
    with psycopg.connect(draft_dsn, autocommit=True) as work:
        # Enumeration is nonbinding metadata. A clean short owner scopes it;
        # the per-notice unit below fences and rechecks actual current rows.
        with tenant_transaction(work, tenant_id=tenant_id):
            candidates = due_notice_ids(work, tenant_id=tenant_id, now=cutoff)
        for notice_id in candidates:
            with tenant_transaction(work, tenant_id=tenant_id):
                result = expire_due_notice(
                    work, tenant_id=tenant_id, notice_id=notice_id, now=cutoff)
            # Only an actually committed ending contributes to the count.
            if result is not None:
                ended.append(result)
    # Connection close must finish too; earlier commits stand on later error.
    # COUNT ONLY: each entry names a notice and its ending, and the record
    # already carries every one (`notice.expired`, sealed). γ-D2's
    # log-shape question is RULED and this is its answer (C3-4).
    return {"expired": len(ended)}


# ── organ 3: dispatch ────────────────────────────────────────────────────
def _arm_approved(conn, *, tenant_id: str) -> int:
    """Put every ORDINARY approved-and-unarmed notice on §5.7's rail — never
    a confession. Returns how many were armed.

    **THE GUARD IS `NOT EXISTS` AND THE SCHEMA IS WHAT ENFORCES IT NOW
    (founder ruling C3-2, §11-A37's second half).** This used to be a bare
    check-then-act with its ceiling named right here — two dispatch workers
    on one campus could both arm one notice, and the only thing keeping
    that from happening was `intake/worker.py`'s posture, ONE process per
    campus. A posture is not a fence. Migration 0097 seats the fence: a
    UNIQUE index on `(tenant_id, payload_ref->>'notice_id')` partial to
    `side_effect_type = 'notice.dispatch'`, over EVERY state (nothing
    deletes an outbox row, so a dispatched notice can never be re-armed —
    the incumbent semantics, exactly).

    So the predicate below is no longer the law; it is the reason the
    ordinary path never has to meet a `UniqueViolation`. A racing second
    writer that slips past it is refused by the index, in the same
    statement, and this INSERT is that writer's whole transaction — nothing
    partial survives it.

    **AND THE PREDICATE NOW READS THE SAME COLUMN THE INDEX DOES.** It used
    to ask whether ANY outbox row named this notice, of any
    `side_effect_type` — a wider law than either the index or
    `confession.py`'s own guard (which has always filtered on the type), so
    a `workorder.push` naming a notice would have silently stopped its
    dispatch from ever being armed. Inert at this tip (`notice.dispatch` is
    the only type any writer emits) and a real divergence the day §5.7's
    rail carries its second act, which `dispatch.py:630` already says it
    will.

    **AND A CONFESSION IS SKIPPED BY `NOT n.harm_correction`, WHICH IS
    THERE BECAUSE THE ARC-ε DOOR DROVE WHAT ITS ABSENCE COST — TWICE.**
    The sentence that used to stand here said a confession was "skipped by
    the same predicate" because `authorize_confession_send` armed it inside
    the transaction that seated its expiry, so an outbox row already named
    it. **That is true of a confession whose arming SUCCEEDED and false of
    the one case that matters:** `confession.py`'s own documented strand —
    C1b commits, the arming does not — leaves a notice `approved`,
    `harm_correction`, with NO rail item and `expiry IS NULL`. The
    `NOT EXISTS` leg therefore did not skip it, so this worker ARMED IT; the
    fence's expiry leg is `expiry IS NOT NULL AND expiry <= now()`, so a
    NULL expiry passed; and `send.py` seated `COALESCE(expiry, now() +
    interval '7 days')` — a clock NOBODY CHOSE, on the gravest send in the
    product. Driven live at the door: with the human's lawful retry beside
    it, the harmed person's phone got TWO texts past a live STOP — 0087's
    own episode, verbatim, made reachable again by the heartbeat.

    So the class marker is the LINEAGE column and not the correction key:
    `harm_correction` is `NOT NULL DEFAULT false` (0086) and is written by
    `compose_notice`'s single INSERT for every notice there is, while
    `correction_event_id` is nullable and a direct
    `compose_notice(harm_correction=True)` leaves it NULL — a predicate
    keyed on that column would have missed exactly the confession nobody
    minted through C1c.

    **THE LAW THIS RESTORES:** a confession is armed by ONE act — the named
    human's, in `authorize_confession_send`, in the transaction that seats
    its expiry — and by nothing else, ever. An orphan stays what
    `confession.py` promises it stays: unarmed, never flown, its
    `confession_reach` reading `no_delivery_record` until a human supersedes
    it with a new act. DECIDE and DRIVE are separate powers (C3-2), and a
    machine that DRIVES an apology no human finished authorizing is the
    worst shape either power can take.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
            "payload_ref) "
            "SELECT n.tenant_id, 'notice.dispatch', "
            "       jsonb_build_object('notice_id', n.notice_id::text) "
            "FROM spine.notices n "
            "WHERE n.tenant_id = %s AND n.state = 'approved' "
            "  AND NOT n.harm_correction "
            "  AND NOT EXISTS (SELECT 1 FROM spine.outbox o "
            "                  WHERE o.tenant_id = n.tenant_id "
            "                    AND o.side_effect_type = 'notice.dispatch' "
            "                    AND o.payload_ref->>'notice_id' = "
            "                        n.notice_id::text)",
            (tenant_id,))
        return cur.rowcount


def _pending_items(conn, *, tenant_id: str) -> list[str]:
    """The rail's claimable notice dispatches.

    `side_effect_type = 'notice.dispatch'` is a FILTER, not a courtesy:
    §5.7's rail carries every external side effect, and `dispatch.py`
    refuses a non-notice item with a typed `EpochStale`. Handing this
    worker a `workorder.push` would make it report a refusal for an item
    it was never the right driver for.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT outbox_id FROM spine.outbox WHERE tenant_id = %s "
            "AND state = 'pending' AND side_effect_type = 'notice.dispatch' "
            "ORDER BY created_at, outbox_id", (tenant_id,))
        return [str(o) for (o,) in cur.fetchall()]


def _dispatch(conn, *, tenant_id: str, adapter, claimant: str,
              preparation_dsn: str | None) -> dict:
    """Arm, drain, release. Every send rides the REAL fence.

    The pending set is read ONCE per beat and each item is attempted at
    most once, so an item the fence permanently refuses cannot spin inside
    a single beat (across beats it retries — the declared no-dead-letter
    gap, which is `dispatch.py`'s and not this worker's to invent a cure
    for).
    """
    from packages.spine.notify.dispatch import (
        recover_expired_claims, _require_preparation_entry)
    from packages.spine.notify.send import (continue_dispatching,
                                            reconcile_dispatch_receipts, dispatch_recovery_debt)
    preparation_dsn = _require_preparation_entry(
        conn, tenant_id=tenant_id, preparation_dsn=preparation_dsn)
    reclaimed = recover_expired_claims(conn, tenant_id=tenant_id)
    armed = _arm_approved(conn, tenant_id=tenant_id)
    dispatched, refused = [], []
    for outbox_id in _pending_items(conn, tenant_id=tenant_id):
        try:
            out = run_send(conn, tenant_id=tenant_id, outbox_id=outbox_id,
                           claimant=claimant, adapter=adapter,
                           preparation_dsn=preparation_dsn)
        except EpochStale as exc:
            # THE FENCE REFUSED — a freeze, a revocation, a lowered cap, a
            # lost claim. It is a refusal to send, never an ending: the
            # item is back on `pending` and the next beat re-validates it.
            refused.append({"outbox_id": outbox_id, "refused": str(exc)})
            continue
        except Exception as exc:  # noqa: BLE001 — one item, never the beat
            refused.append({"outbox_id": outbox_id,
                            "error": f"{type(exc).__name__}: {exc}"})
            continue
        dispatched.append(out)
    # THE HELD ROWS. `release_deferred` re-verifies the epoch per notice
    # across the hold (Q-33) and refuses LOUDLY-IN-ITS-RETURN, so its own
    # per-notice isolation is the one that matters and this call needs no
    # loop of its own.
    continued = continue_dispatching(conn, tenant_id=tenant_id)
    released = release_deferred(conn, tenant_id=tenant_id, adapter=adapter)
    receipts = reconcile_dispatch_receipts(conn, tenant_id=tenant_id)
    debt = dispatch_recovery_debt(conn, tenant_id=tenant_id)
    return {"armed": armed, "dispatched": dispatched, "refused": refused,
            "released": released, "reclaimed": reclaimed, "continued": continued,
            "receipts": receipts, "recovery_debt": debt}


# ── organ 6: the ratified card ───────────────────────────────────────────
#: The same courtesy bound organ 1 uses, and for the same reason: a beat
#: that routed an unbounded backlog would starve every organ after it.
RATIFIED_PER_BEAT = 10


# Trusted SQL fragment shared by queue eligibility and the owned input read.
# The outer subject is c. No staging payload or quarantine content is read.
_RATIFICATION_LATEST_SQL = """
SELECT event_id, seq, literal, actor_type, actor_ref
FROM spine.events
WHERE tenant_id = c.tenant_id AND card_id = c.card_id
  AND literal = ANY(%(ratification_literals)s)
ORDER BY seq DESC LIMIT 1
"""


def _declares_named_human(actor_type, actor_ref) -> bool:
    """Existing declaration/visibility contract, not authenticated authority."""
    return (actor_type == "human" and isinstance(actor_ref, str)
            and has_visible_character(actor_ref))


def _ratified_claims(conn, *, tenant_id: str, card_id: str) -> dict | None:
    """The claims a named human ratified, read back OFF THE CHAIN.

    **THE CHAIN IS WHERE THEY LIVE, by founder ruling (THE THIRTEENTH
    COUNCIL, 2026-08-27, ruling ②): `claim.ratified` seals into the event
    store and nowhere else** — no projection table was invented for it. So
    the only honest place to read a ratification is the record that holds
    it. Newest wins. ~~"a card ratified twice (the second correcting the
    first)"~~ ~~— RETIRED as unreachable the day it was written: after the
    first ratification the card is `triaged` and `ratify()`'s CAS
    refuses.~~ — **DATED LIFT 2026-08-29 (the road-walk door's F-T1; the
    founder's supersession ruling; 0123). Old words kept above because
    they were the reasoning, and BOTH HALVES OF THEM WENT FALSE:** the
    2026-08-29 widen put `triaged` into `operator_ratify`'s guard, so the
    class is REACHABLE — and the CAS does not refuse it, because
    `TRIAGED → TRIAGED` is a SELF-LOOP and `UPDATE … SET base='triaged'
    … WHERE base='triaged'` returns rowcount 1. It was driven live: a
    second ratification succeeded and silently overwrote the first's
    `urgency='critical', safety_adjacent=True` with `routine/False`.
    **WHAT GOVERNS IT NOW is not a refusal but a name:** the second and
    later ratifications of one card seal `claim.reratified` carrying
    `supersedes_seq`, the chain position of the ratification they replace,
    plus the superseding human and their typed reason. NEWEST STILL WINS
    here — that is the ruled behaviour and it is right; what changed is
    that the record now says what was replaced and why. The read below
    therefore asks for BOTH words: asking for one while the writer sealed
    the other would silently revert this organ to OLDEST-wins, which is
    the same silent overwrite pointing the other way.
    The OTHER hazard, named rather than guarded and unchanged by that
    ruling: `reopen_verdict_error` returns a card to `triaged` still
    carrying the ratification that preceded the error, so this read would
    hand routing a claim a human has since disowned. It has no performer
    today; the day one is wired, that act owes a fresh ratification.
    """
    # Under the caller's source X, classify the actual latest metadata
    # before requesting protected claims. Exact events/outcomes are immutable;
    # covered/unresolved state and the current card cannot be overtaken by
    # supported source writers while this owner retains X.
    with conn.cursor() as cur:
        cur.execute(
            f"""
            SELECT r.covered, r.unresolved, e.event_id, e.seq, e.literal,
                   e.actor_type, e.actor_ref
            FROM spine.cards c
            CROSS JOIN LATERAL spine.ratification_source_state(c.tenant_id, c.card_id) r
            LEFT JOIN LATERAL ({_RATIFICATION_LATEST_SQL}) e ON true
            WHERE c.tenant_id = %(tenant_id)s AND c.card_id = %(card_id)s
              AND c.base = 'triaged'
            """,
            {"tenant_id": tenant_id, "card_id": card_id,
             "ratification_literals": list(RATIFICATION_LITERALS)})
        row = cur.fetchone()
        if row is None:
            return None
        if not row[0]:
            defer_reason = "capture_unqualified"
        elif row[1]:
            defer_reason = "unpublished_ratification"
        elif row[2] is None:
            return None
        elif not _declares_named_human(row[5], row[6]):
            defer_reason = "ratification_actor_unestablished"
        else:
            defer_reason = None
        if defer_reason is not None:
            return {"deferred": True, "defer_reason": defer_reason,
                    "ratification": None, "claims": None}
        # This second statement fetches only the exact accepted immutable
        # event. No deferred branch projects payload, and no older event can
        # substitute for an invalid newest declaration.
        cur.execute(
            "SELECT payload FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s AND event_id = %s "
            "AND seq = %s AND literal = %s",
            (tenant_id, card_id, row[2], row[3], row[4]))
        payload_row = cur.fetchone()
        if payload_row is None:
            return {"deferred": True, "defer_reason": "ratification_unavailable",
                    "ratification": None, "claims": None}
    return {"deferred": False,
            "ratification": {"event_id": str(row[2]), "seq": int(row[3]),
                             "literal": row[4]},
            "claims": payload_row[0]}


def _route_ratified_owned(conn, *, draft_dsn: str, tenant_id: str,
                           card_id: str, calendar_window: str,
                           now: datetime) -> dict:
    """Commit deterministic human-ratified routing and its first draft together.

    A draft/commit failure leaves the prior triaged card eligible for the next
    queue read. A zero-recipient assessment is successful completion. This does
    not recover historical routed gaps or change machine sealed-strand policy.
    """
    draft_dsn = _require_draft_database(draft_dsn)
    if (conn.closed or not conn.autocommit
            or conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE):
        raise TenantContextError("Routing entry requires an idle autocommit worker connection.")
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
    with psycopg.connect(draft_dsn, autocommit=True) as work:
        with tenant_transaction(work, tenant_id=tenant_id):
            # Acquire before reading claims or any graph/card/parent lock.
            enter_security_admission(work, tenant_id=tenant_id)
            selected = _ratified_claims(work, tenant_id=tenant_id,
                                        card_id=card_id)
            if selected is None:  # no folded ratification at this owned read
                return {"routed": 0, "drafted": 0, "deferred": 0}
            if selected["deferred"]:
                return {"routed": 0, "drafted": 0, "deferred": 1}
            claims = selected["claims"]
            outcome = route_card(
                work, tenant_id=tenant_id, card_id=card_id,
                issue_class=claims["issue_class"],
                entities=list(claims["entities"]),
                urgency=claims["urgency"],
                calendar_window=calendar_window, now=now)
            if not isinstance(outcome, Assignment):
                # A `RoutingException` — no owner resolved, so there is no
                # accountable name to hang §5.6's triad on and NOTHING is
                # drafted. The card is in `routing_exception` with its
                # partial path sealed, and a NAMED HUMAN places it through
                # `POST /api/console/cards/{id}/route` (§5.2's override).
                # **That route was written the same day this comment was**:
                # its first draft credited `override()` as "the door" while
                # `override()` had zero callers, so this organ's own success
                # path ended in a state with no exits — the specified
                # dead-end ~~`ARCHITECTURE.md:1406`~~ §5.9's stale-clock
                # row names by that name *("the old row named a target
                # state with no exits, a specified dead-end")*. CITE
                # RE-ANCHORED 2026-08-29: the line number was already 7
                # off at HEAD and this arc's own §5.7 amendment moved it
                # 14 further, so it is replaced by the section and the
                # phrase — `crucible/check_cites.py`'s own lesson, "a
                # bare line number carries nothing to recover from",
                # applied to a source-side cite nothing gates.
                return {"routed": 1, "drafted": 0, "deferred": 0,
                        "ratification": selected["ratification"]}
            # The class the human ratified must reach the notice — the same
            # seam `_understand` drops a card's work on if it forgets it
            # (`safety_adjacent` is what overrides a ROUTINE opt-out to
            # reach someone in danger, so losing it silently un-reaches
            # exactly the person the carve-out exists for).
            out = assess_and_draft(
                work, tenant_id=tenant_id, card_id=card_id,
                entities=list(claims["entities"]),
                owner_ref=outcome.owner_ref, now=now,
                urgency=claims["urgency"],
                safety_adjacent=bool(claims.get("safety_adjacent")))
            return {"routed": 1, "drafted": int(out["notice_id"] is not None),
                    "deferred": 0, "ratification": selected["ratification"]}


def _route_ratified(conn, *, tenant_id: str, window_at, now,
                    draft_dsn: str | None) -> dict:
    """Carry every ratified card onward — route it, then draft.

    **THIS ORGAN IS THE OTHER HALF OF THE HANDSHAKE `triage/ratify.py`
    OPENS.** A human ratifies the CLAIMS; the deterministic graph resolves
    the OWNER against the campus calendar (which seat answers *now*) — the
    split §5.9 models as two transitions and E6.1's ladder ends on. Before
    2026-08-27 nothing performed either half, so every landed card stopped
    forever; a ratify that left the card in `triaged` would only have moved
    that dead end one state to the right.

    **IT DOES NOT DEPEND ON THE MIND, DELIBERATELY.** Its seam is the
    calendar window alone, never the `understanding` bundle: ARCHITECTURE
    §5.1a's degraded path is *"operator composes from the ratified
    templates by hand — guidance never waits silently on a model"*, so a
    campus whose breaker is open, or whose key is absent, must still be
    able to carry a human's ratification to a person. Tying this to the
    mind would have made the human lane fail exactly when it is the only
    lane left.

    A `triaged` card with no ratification in the chain is counted as
    `unclaimed` and never guessed at: it is the machine path's own
    momentary state (`walk.py` moves `understanding → triaged` and routes
    in the next breath), and routing one without its claims would mean
    inventing an issue class and an entity — the guessed entity §5.1
    forbids.
    """
    draft_dsn = _require_draft_database(draft_dsn)
    cards: list[str] = []
    unclaimed = deferred_at_queue = 0
    with conn.cursor() as cur:
        # One ordered metadata snapshot supplies both eligibility and totals.
        # Stream all rows: stopping after ten ready cards would hide backlog.
        # Only eligible IDs are capped. One metadata row is transferred per
        # candidate; correlated history lookup and server sort cost need measurement.
        rows = cur.stream(
            f"""
            SELECT c.card_id, r.covered, r.unresolved, e.event_id,
                   e.actor_type, e.actor_ref
            FROM spine.cards c
            CROSS JOIN LATERAL spine.ratification_source_state(c.tenant_id, c.card_id) r
            LEFT JOIN LATERAL ({_RATIFICATION_LATEST_SQL}) e ON true
            WHERE c.tenant_id = %(tenant_id)s AND c.base = 'triaged'
            ORDER BY c.created_at, c.card_id
            """,
            {"tenant_id": tenant_id,
             "ratification_literals": list(RATIFICATION_LITERALS)})
        try:
            for card_id, covered, unresolved, event_id, actor_type, actor_ref in rows:
                if event_id is None:
                    unclaimed += 1
                elif (not covered or unresolved
                      or not _declares_named_human(actor_type, actor_ref)):
                    deferred_at_queue += 1
                elif len(cards) < RATIFIED_PER_BEAT:
                    cards.append(str(card_id))
        finally:
            # The selected psycopg generator cancels/drains an unfinished
            # result when closed. Any metadata failure propagates before the
            # first routing owner is opened; no partial queue is acted on.
            rows.close()
    # Invalid newest declarations never consume the ten ready slots. First-
    # only pending cards remain unclaimed. Owned deferrals remain a separate
    # observation and are not added to this snapshot's distinct-card count.
    routed = drafted = deferred_during_route = 0
    ratifications: list[dict] = []
    failures: list[dict] = []
    for card_id in cards:
        try:
            result = _route_ratified_owned(
                conn, draft_dsn=draft_dsn, tenant_id=tenant_id,
                card_id=card_id, calendar_window=window_at(now), now=now)
            # These counts follow the owner commit and connection cleanup.
            routed += result["routed"]
            drafted += result["drafted"]
            deferred_during_route += result["deferred"]
            if result["routed"]:
                ratifications.append({"card_id": card_id,
                                      **result["ratification"]})
        except Exception as exc:  # noqa: BLE001 — one card, never the campus
            # Identify the failed phase/type without copying SQL message or DETAIL.
            failures.append({"card_id": card_id,
                             "error": f"route: {type(exc).__name__}"})
    return {"routed": routed, "drafted": drafted, "unclaimed": int(unclaimed),
            "deferred_at_queue": int(deferred_at_queue),
            "deferred_during_route": deferred_during_route,
            "ratifications": ratifications, "failures": failures}


# ── organ 5: the chain ───────────────────────────────────────────────────
def _unanchored_cards(conn, *, tenant_id: str) -> list[str]:
    """Cards carrying folded events that no Merkle leaf covers yet.

    **THE CADENCE IS DERIVED FROM THE RECORD, NOT INVENTED.**
    `checkpoint_card` is per-card, re-runnable and additive (leaves are
    `ON CONFLICT DO NOTHING`; every call writes a NEW checkpoint), and
    nothing in this repo states how often a card should be anchored. So
    the rule is the only one that needs no number: anchor what is not yet
    anchored. A campus with nothing new to seal signs nothing.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT DISTINCT e.card_id FROM spine.events e "
            "LEFT JOIN spine.card_merkle m ON m.tenant_id = e.tenant_id "
            "  AND m.event_id = e.event_id "
            "WHERE e.tenant_id = %s AND e.card_id IS NOT NULL "
            "  AND m.event_id IS NULL", (tenant_id,))
        return [str(c) for (c,) in cur.fetchall()]


def _seal(conn, *, tenant_id: str, sign, trusted_ca_pem: bytes | None = None) -> dict:
    """Fold, then anchor cards and the tenant head with configured seams.

    Explicit CA enables verified card recovery and tenant-head anchoring.
    Without it the legacy card lane remains unverified and follows missing-leaf
    cadence. No metric establishes production TSA setup or witness custody.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
    folded = fold_staging(conn, tenant_id=tenant_id)
    anchored = 0
    tenant_configured = sign is not None and bool(trusted_ca_pem)
    if sign is not None:
        if tenant_configured:
            # Leaves alone cannot establish a valid timestamp. Revalidate every
            # current card under explicit trust, including fully indexed cards.
            with conn.cursor() as cur:
                cur.execute("SELECT DISTINCT card_id FROM spine.events "
                            "WHERE tenant_id=%s AND card_id IS NOT NULL ORDER BY card_id",
                            (tenant_id,))
                cards = [str(card) for (card,) in cur.fetchall()]
        else:
            cards = _unanchored_cards(conn, tenant_id=tenant_id)
        for card_id in cards:
            receipt = checkpoint_card(
                conn, tenant_id=tenant_id, card_id=card_id, sign=sign,
                trusted_ca_pem=trusted_ca_pem if tenant_configured else None)
            anchored += int(receipt is not None)
    tenant_anchored = 0
    if tenant_configured:
        receipt = checkpoint_tenant(conn, tenant_id=tenant_id, sign=sign,
                                    trusted_ca_pem=trusted_ca_pem)
        tenant_anchored = int(receipt is not None)
    return {**folded, "anchored": anchored,
            "anchoring": "on" if sign is not None else "unconfigured",
            "card_verification": "configured" if tenant_configured else "unconfigured",
            "tenant_anchored": tenant_anchored,
            "tenant_anchoring": "on" if tenant_configured else "unconfigured"}


# ── the mark the beat leaves ─────────────────────────────────────────────
def _mark_beat(conn, *, tenant_id: str) -> None:
    """Stamp `spine.tenants.last_beat_at` — §11-A38's honest middle
    (founder ruling C3-4).

    **THE DATABASE'S CLOCK, NOT THE BEAT'S `now`.** Every other organ takes
    an injectable clock because a witness legitimately walks a fixture date
    (`_expire` says so at length). This one may not: the value is a claim
    about when THIS PROCESS was last alive, read by an operator as an
    elapsed age, and a caller that could hand it a time could hand it a
    lie. `now()` is transaction start and this statement is its own
    transaction (the connection is autocommit), so the two are the same
    instant here.

    **IT RECORDS COMPLETION, NEVER HEALTH.** An organ that raised is
    already in `errors` and the beat still finished; a seam that is
    unconfigured already reports itself. This column answers exactly one
    question — did a beat run — and the surface must not upgrade it.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("UPDATE spine.tenants SET last_beat_at = now() "
                    "WHERE tenant_id = %s", (tenant_id,))


# ── the beat ─────────────────────────────────────────────────────────────
def beat(conn, *, tenant_id: str, adapter=None,
         understanding: Understanding | None = None, sign=None,
         trusted_ca_pem: bytes | None = None, window_at=None,
         draft_dsn: str | None = None,
         now: datetime | None = None, claimant: str | None = None) -> dict:
    """ONE beat. Returns what moved, per organ, plus what refused.

    Nothing here is a schedule: this is the unit, and `run_forever` is the
    clock. An organ whose seam is not configured reports `unconfigured`
    and drives nothing — never a zero that reads like a quiet campus.

    **ISOLATION IS THE CONTRACT.** Each organ runs inside its own
    `try`, and a failure lands in `errors` under the organ's own name with
    the exception TYPE and its sentence. The beat continues: a campus whose
    chain stopped folding because one card's model call raised would be a
    worse machine than one that says so and keeps going.
    """
    now = now or datetime.now(timezone.utc)
    claimant = claimant or f"spine.worker:{os.getpid()}"
    out: dict = {"errors": {}}

    def organ(name, fn, seam=None, seam_name=""):
        # A stop asked for BETWEEN organs is honored between organs: the
        # current organ finishes, and nothing new is started. Never
        # mid-transaction, because there is no transaction open here — the
        # organs own theirs.
        if _stop_requested():
            out.setdefault("stopped_before", []).append(name)
            return
        if seam_name and seam is None:
            out[name] = {"unconfigured": seam_name}
            return
        try:
            out[name] = fn()
        except Exception as exc:  # noqa: BLE001 — one organ, never the beat
            out["errors"][name] = f"{type(exc).__name__}: {exc}"

    publication_status = {}
    organ("understanding",
          lambda: _understand(conn, tenant_id=tenant_id,
                              understanding=understanding, now=now,
                              draft_dsn=draft_dsn, publication_status=publication_status),
          understanding,
          "understanding (call · prompts · model · release · breaker)")
    if publication_status:
        out["inference_publication"] = publication_status
    # BEFORE DISPATCH, deliberately: nothing whose clock has run out gets a
    # chance at the wire on this beat. The fence would refuse it anyway —
    # this is the half that ENDS it instead of leaving it refused forever.
    organ("lifecycle", lambda: _expire(conn, tenant_id=tenant_id,
                                       draft_dsn=draft_dsn))
    organ("dispatch",
          lambda: _dispatch(conn, tenant_id=tenant_id, adapter=adapter,
                            claimant=claimant, preparation_dsn=draft_dsn),
          adapter, "adapter (the SMS seam — no provider exists at T0)")
    organ("last_inch",
          lambda: _sweep(conn, tenant_id=tenant_id))
    organ("chain", lambda: _seal(conn, tenant_id=tenant_id, sign=sign,
                               trusted_ca_pem=trusted_ca_pem))
    # AFTER THE CHAIN, deliberately: `ratify()` seals ~~`claim.ratified`~~
    # A RATIFICATION WORD (`claim.ratified` first, `claim.reratified`
    # every time after — 2026-08-29, his supersession ruling; 0123; old
    # word kept, corrected here by the arc's own cure because this
    # sentence was not swept when the second word was minted) into
    # `event_staging`, and this organ reads the ratification from
    # `spine.events` — so the fold above is what makes a ratification made
    # since the last beat visible to the routing on this one. The read
    # below asks for BOTH words (`RATIFICATION_LITERALS`), which is why
    # the correction is to the sentence and not to the code.
    organ("ratified",
          lambda: _route_ratified(conn, tenant_id=tenant_id,
                                  window_at=window_at, now=now,
                                  draft_dsn=draft_dsn),
          window_at, "calendar_window (which seat answers now)")
    # ── organ 7: the clock over waiting (E5.3 floor 4) ── ~~LAST~~ LAST
    # OF THE CARD-MOVING ORGANS (the page organ below, added 2026-08-28,
    # only READS what this one left), deliberately: it measures what this
    # beat's own organs LEFT waiting (a draft the approval organ armed
    # but nobody signed; a card no organ moved), so it must see the
    # beat's end-state, not its start.
    # No optional organ gate: policy rows still supply the clocks. The
    # explicit worker DSN supplies owned writes; missing configuration or
    # policy raises into the organ's errors, never a guessed clock or zero.
    organ("stale", lambda: sweep_stale(conn, tenant_id=tenant_id,
                                       write_dsn=draft_dsn, now=now))
    # ── organ 8: the page lane (the "Prep + on-call page" ruling) ──
    # AFTER the stale organ, deliberately: the breaches it pages are the
    # tasks that organ just opened, so paging before sweeping would
    # always run one beat behind the clock it serves. The window seam
    # gates only the SENDING arms (after hours); the stale-page arm
    # inside runs window-blind. An unconfigured window skips the organ
    # whole — a campus that cannot say "after hours" cannot lawfully
    # page on it.
    organ("page",
          lambda: sweep_pages(conn, tenant_id=tenant_id,
                              window_at=window_at, now=now),
          window_at, "calendar_window (the page fires after hours)")
    # **THE MARK IS LAST, AND IT IS NOT AN ORGAN** (§11-A38, ruling C3-4).
    # Last, because the claim it makes is "a beat completed" — stamping it
    # first would say so before it was true. Not an `organ()`, for two
    # measured reasons: the helper SKIPS on a stop request, and a worker that
    # finished its organs and then honoured a SIGTERM was still alive; and a
    # key in `out` would land in `_log_beat`'s `interesting` set on EVERY
    # tick, burying the beat that mattered under the beats that did nothing.
    # A failure to stamp is named in `errors` like any other, and never ends
    # the beat: liveness is a readout, and losing the readout must not stop
    # the machine it describes.
    try:
        _mark_beat(conn, tenant_id=tenant_id)
    except Exception as exc:  # noqa: BLE001 — the mark, never the beat
        out["errors"]["last_beat"] = f"{type(exc).__name__}: {exc}"
    return out


def _sweep(conn, *, tenant_id: str) -> dict:
    """The restore-reach sweep, counted rather than quoted.

    **THE RETURN IS COUNTS AND NOTHING ELSE, DELIBERATELY.** Every row
    `open_restore_reach_tasks` returns names a PERSON (`member_ref`), and
    this dict is what a beat logs. **γ-D2 IS RULED AND THIS WAS ALREADY
    ITS ANSWER** (C3-4, THE THIRD COUNCIL 2026-08-13: *"notice_id+count in
    logs; refs stay in the return"*) — the conservative shape this organ
    chose is now the law, and `restore_reach.py`'s own refusal log was
    brought to it in the same act. The record already carries who is owed
    (`restore_reach_tasks` + the sealed `restore_reach.opened`), and the
    console's gated `/escalations` is where a witnessed seat reads them.
    """
    tasks = open_restore_reach_tasks(conn, tenant_id=tenant_id)
    # `t["refused"]` rather than `.get` since F-09: `derive_unreached` sets
    # the key on EVERY row, so a missing one is now a real defect and should
    # raise here instead of silently counting as "not refused".
    return {"opened": sum(1 for t in tasks if t.get("opened")),
            "standing": sum(1 for t in tasks
                            if not t.get("opened") and not t["refused"]),
            "refused": sum(1 for t in tasks if t["refused"])}


def durable_health(dsn: str, conn):
    """The breaker `Understanding` must carry — DURABLE, per Q-14, built the
    way `api/app.py` builds it (same provider key, same DSN) so an outage
    accumulates where §5.1a(iii)'s intake surface reads it. Takes the DSN
    rather than a connection FOR ITS RECONNECTS on purpose (`conn.info.dsn`
    omits the password); `conn` is for ONE read — the key.

    **THE KEY IS THE ROUTED PROVIDER (D-094, 2026-08-20):**
    `health_provider(conn)` — the wildcard route in force, falling back to
    the documented constant only when no route is ratified — so the vendor
    whose outage this breaker measures is the vendor the mind actually
    calls. A writer keyed to the old constant while the route names another
    vendor is the door's live outage-under-the-wrong-key finding, back; the
    AST scan in `test_intake_interstitial` refuses the bare constant now.

    **AND THE OBLIGATION IS NOW DISCHARGED BY THE PRODUCTION PATH — the
    entry this docstring used to hold open is closed.** It used to say the
    only thing building one for this worker was `test_living_loop.py`'s
    inline `DbProviderHealth(...)`, and that the day a real assembler was
    written THIS was the function it must call. `assemble_understanding`
    below is that assembler and it calls this function; `main()` calls it;
    `test_living_loop.py` drives a DEAD provider through the assembled
    bundle and reads the outcomes back out of `spine.provider_health`, which
    is the one assertion an in-memory breaker cannot pass.
    `test_pipeline.py::walk_known` still enumerates rather than type-checks,
    and that honest limit is why that witness exists."""
    return DbProviderHealth(lambda: psycopg.connect(dsn, autocommit=True),
                            provider=health_provider(conn))


# ── ARC-ζ: THE REAL MIND — the seam bundle, assembled ────────────────────
#: What ONE step may spend on the wire. **A KNOB, AND NAMED AS ONE.** §5.1
#: quotes its budgets in SECONDS and no canon anywhere states an output cap,
#: so `build_call`'s REQUIRED `max_tokens` has no ratified source and this
#: number is one I chose. It is sized against the ledger it feeds: eight steps
#: at 2048 output tokens is ≤16k per card — about $0.24 at 0080's ratified
#: $15/MTok-out basis, inside D-015's own "≈$0.15–0.45 Sonnet-heavy" arithmetic
#: for a whole card. **Truncation is not silent:** a cut-off JSON claim fails
#: `json.loads` in `provider.py`, comes back as raw text, and `parse_response`
#: turns it into an honest `Abstained("invalid_output")` — the card reaches a
#: person rather than a half-claim reaching an unerasable row.
MAX_TOKENS_PER_STEP = 2048


def _taxonomy_release_in_force(conn) -> str | None:
    """The ratified taxonomy release, or `None` when the registry names none.

    **THE RULE IS MIGRATION 0039'S, REUSED — NOT A NEW ONE.** *"in force =
    most recently RATIFIED"*, id as tiebreak: the same reading the graph
    resolver already commits, carrying the same named residue (Q-17 — two
    releases ratified on one date still tiebreak on the id string, because
    `ratified_at` is a date). Reusing it is the point; a second interpretation
    of "current" would be a second thing to keep true.

    **THIS IS A READ, NOT A DEFAULT, and the difference is the whole reason
    it is lawful.** `taxonomy.py` refuses a module-level fallback because *"a
    module-level fallback would seal a release id nobody chose into an
    unerasable row"* — and that still stands. What this returns is the id the
    FOUNDER ratified into `spine.releases` (0005, D-058); an empty registry
    yields `None` and the mind refuses to assemble rather than inventing one.

    **PER-TENANT PINNING SUPERSEDES THIS THE DAY IT EXISTS** — `taxonomy.py`:
    *"Tenant release pinning lands with tenant activation and does not exist
    yet"*. When it does, the pin is the answer and this becomes the reading
    for a tenant that has none.
    """
    with conn.cursor() as cur:
        cur.execute("SELECT release_id FROM spine.releases "
                    "WHERE kind = 'taxonomy' "
                    "ORDER BY ratified_at DESC, release_id DESC LIMIT 1")
        row = cur.fetchone()
    return row[0] if row else None


def understanding_gaps(conn, *, model=None, window_at=None) -> list[str]:
    """Which of the mind's lawful ingredients are missing, BY NAME.

    Public and named because §8.4's honest visibility is the whole shape of
    this seam. A bare `unconfigured` says the organ is off; it does not say
    what is owed, and what is owed here is a short list with a named owner
    for every item.

      * **the funded key — THE ROUTED PROVIDER'S OWN ENV VAR** (the
        founder's condition on C3-1a: *"unconfigured honesty preserved until
        his funded key lands in the environment"*). Which variable that is
        follows the route: `PROVIDERS[route.provider].key_env` when a
        ratified route is in force (`FIREWORKS_API_KEY` under THE HANDOFF's
        route), the fallback constant's (`ANTHROPIC_API_KEY`) when a caller
        supplies an explicit `model` or nothing is ratified — the key
        checked is always the key the call it would build actually reads.
        **This function reads only whether the environment carries one; the
        VALUE goes nowhere near it.** The one place the value is read at all
        is `build_call`, which takes it from the provider's own env var at
        build time and hands it straight to the factory as a header —
        nothing logs it, nothing stores it, and no committed file may hold
        it (`SPINE_SESSION_SECRET`'s law, applied identically: *"a shipped
        default secret is a signing key anyone can forge against"*).
      * **`prompts` — NO LONGER A GAP, AND THAT IS THE ONE ITEM ON THIS LIST
        A MACHINE COULD NEVER HAVE CLOSED FOR ITSELF.** It stood here
        because *"the prompt is what the model is TOLD about a real person's
        report"* and no text existed anywhere in `packages/`. He wrote nine
        (`A40-PROMPT-RAT 2026-08-15`, all ratified as drafted), they are
        `understand/prompts.py`, and `assemble_understanding` now DEFAULTS to
        the builder that assembles them. A caller may still pass its own —
        every witness does — but `None` no longer means "missing"; it means
        "use his".
      * **the model — A RATIFIED ROW NOW (D-094, migration 0105).**
        `router.py` ruled where this comes from and THE ROWS EXIST: with
        `model=None` the wildcard `route_in_force` answers, and the founder
        RATIFIED the route on THE HANDOFF (2026-08-20). What can still be
        owed, BY NAME and never by value: **`model route (awaiting
        ratification)`** when no FOUNDER_RATIFIED route covers the wildcard
        (a SEED is named in the reader's refusal, not here), and **`model
        price (awaiting his number)`** when the routed pair has no ratified
        price. A ratified route naming a provider OUTSIDE the code allowlist
        RAISES `UnknownProvider` — loud, never a gap. An explicit `model`
        argument remains the witnesses' override and reads no route.
      * **`calendar_window`** (the seam is `window_at(now)` — the gap is the
        campus's window CLOCK, the argument is its shape) — the window whose
        seat answers now. The VOCABULARY is ratified (0032 seeds
        `business_hours` / `after_hours`), and SINCE 0119 (R-3, ruled
        2026-08-28) the CLOCK exists too: `window.assemble_window` reads
        the ratified `campus_window` row against the tenant's own
        timezone, and `main()` feeds it here. This gap therefore names
        only the UNCONFIGURED campus (no timezone seated, no ratified
        row) — where guessing would be a routing decision about who
        wakes up (`resolve.py`: *"a routing decision that cheerfully
        assigns a closed desk is a card nobody picks up until morning"*;
        Q-31: we refuse *"to send a holdable notice on a guessed
        clock"*).
      * **`taxonomy_release`** — and it is deliberately NOT in that list at
        this tip: `issue-taxonomy/v0` IS ratified (0005, D-058), so the
        assembler READS it instead of asking for it.

    The two arguments default to `None`; a `None` window is a GAP, and a
    `None` model is now A READ OF THE RATIFIED ROWS — never a silent
    default. `prompts_for` left this signature when his texts landed,
    because a parameter this function would accept and never read teaches
    every caller that it matters when it does not (`resolve.py`'s calendar
    lesson). It lives on `assemble_understanding`, which uses it.
    """
    return _ingredients(conn, model, window_at)[0]


def _ingredients(conn, model, window_at):
    """`(gaps, release, route)` — the ratified release and route read ONCE.

    Both callers need the same answer, and asking twice is asking for the two
    to disagree: one of them is a boolean about whether to run at all, the
    other is the id sealed into rows nothing can repair. `route` is the
    `router.Route` in force for the wildcard, or `None` — when the caller
    supplied an explicit `model` (no route consulted; the witnesses' path)
    or when none is ratified (the gap names it).
    """
    release = _taxonomy_release_in_force(conn)
    gaps = []
    route = None
    if model is None:
        # THE RATIFIED ROWS (D-094, 0105). The gaps carry NAMES, never a
        # value: the SEED awaiting ratification is named by the reader's
        # own refusal, and an unknown provider RAISES rather than gapping —
        # a ratified row pointing off the allowlist is a defect, not an
        # unconfigured campus.
        try:
            route = route_in_force(conn, step=None)
        except NoRatifiedRoute:
            gaps.append("model route (awaiting ratification)")
    key_env = PROVIDERS[route.provider].key_env if route is not None \
        else PROVIDERS[HEALTH_PROVIDER].key_env
    # `has_visible_character`, not `.strip()`: a key set to a zero-width
    # character is NOT a configured provider, and the old spelling read it
    # as one — the machine would have said "no gap" and then failed at the
    # wire. The predicate returns a BOOL and never echoes the value, which
    # is the whole reason a secret may be asked this question at all.
    if not has_visible_character(os.environ.get(key_env, "")):
        gaps.insert(0, key_env)
    if route is not None:
        try:
            price_in_force(conn, route.provider, route.model_id)
        except UnpricedPair:
            gaps.append("model price (awaiting his number)")
    # **`prompts` IS GONE FROM THIS LIST — AND SO IS THE ARGUMENT THAT
    # ANSWERED FOR IT.** The gap was never "somebody must pass a callable";
    # it was "no prompt text exists anywhere and a machine may not write
    # one". His nine texts closed it (`A40-PROMPT-RAT 2026-08-15`), so the
    # assembler defaults to them. `prompts_for` therefore stopped being an
    # INGREDIENT and became an OVERRIDE — it lives on
    # `assemble_understanding`, which uses it, and is off this function,
    # which would only have accepted it and ignored it. This module already
    # names that shape a lie in a signature (`resolve.py`'s calendar
    # argument: "a parameter a function takes and does not read teaches
    # every caller that it matters when it does not").
    if release is None:
        gaps.append("taxonomy_release")
    if window_at is None:
        gaps.append("calendar_window")
    return gaps, release, route


def assemble_understanding(conn, *, model=None, prompts_for=None,
                           window_at=None, host=None,
                           port=None, fictional_scope_id=None) -> Understanding | None:
    """Explicit fictional scope selects the durable captured-pass lane.

    That lane resolves each called stage's registered configuration inside its
    actual owner. It has no legacy call factory or second health sampler.
    Default production assembly stays unavailable pending its verifier and flow
    authority. The factory account below describes the preserved explicitly
    supplied-prompt legacy path, not captured production authority.

    The mind, or `None` and the reason — founder ruling C3-1a, THE THIRD
    COUNCIL: *"the Anthropic call factory + $200/mo breaker + router (D5,
    door-proven) wire into the worker's understanding seam — fictional
    inputs, REAL model, every call metered; unconfigured honesty preserved
    until his funded key lands in the environment."*

    What it builds from the REAL production machinery, never a witness's
    constructor:

      * **the call** — `router.build_call`, which is the egress ALLOWLIST as
        code, over `provider.make_anthropic_call` and `client.stream_call`'s
        socket-holding §5.1 watchdog. The budgets are `pipeline.BUDGETS`
        themselves, imported rather than restated, so the client's deadline
        and the runner's round deadline cannot drift apart.
      * **the breaker** — `durable_health`, and THAT is this function's
        gravest obligation (`test_pipeline.py::walk_known`): a fresh
        in-memory `ProviderHealth` per call is structurally always-closed, so
        `spine.provider_health` would stay empty and §5.1a(iii)'s intake
        interstitial could never fire. It takes the DSN and not this
        connection because `conn.info.dsn` omits the PASSWORD — a "durable"
        breaker that fails authentication is the always-closed one wearing a
        durable one's clothes.
      * **the release** — read from `spine.releases`, the founder's own
        ratification act, never a module-level default.

    **THE PROVIDER IS ONE NAME, DELIBERATELY — AND SINCE D-094 THE NAME IS
    THE ROUTE'S.** With `model=None` (production) the wildcard
    `route_in_force` supplies provider, model id and version in one row, and
    `health_provider(conn)` — the breaker's key — reads the SAME row by the
    SAME rule, so the vendor the call reaches and the vendor whose outage the
    breaker measures agree by construction at every boot (the P1 the piece-2
    door closed, kept closed under routing). Stated at its true size (the
    0105 door's note): the guarantee is same-SYMBOL, not same-INSTANT — the
    two reads are separate statements on one conn, so a route ratified in the
    millisecond between them could split the pair for one boot, and the next
    boot heals it; a founder-cadence event, disclosed rather than rounded up
    to "cannot". A witness's explicit `model` keeps the legacy pair: the call
    is built for the fallback constant's provider, whose key its `_key`
    fixture already sets and whose wire its local fake already speaks.

    **`host`/`port` ARE FOR WITNESSES AND `build_call` ENFORCES IT** — the
    override is loopback-only by construction, and TLS follows: the registry
    endpoint always speaks it, a local fake never does. No test in this repo
    calls the live provider; the real call fires in production, on his key.

    **WHAT THIS FUNCTION MAY NOT INVENT** is `understanding_gaps`' list, and
    an incomplete campus gets `None` plus one honest log line rather than a
    mind assembled around a guess.

    **THE CEILING, NAMED: ONE MODEL FOR THE WHOLE PASS — AND THE ROWS EXIST
    NOW (0105, ratified on THE HANDOFF 2026-08-20).** `run_pipeline`'s seam
    is `call(step, prompt, on_progress)` — the call carries the model, and
    the step never reaches the factory — so the wildcard route serves every
    step of the pass. Per-step dispatch over `rank > 0` fallback rows is a
    later arc: a `dispatching_call(conn, step, …)` over one `build_call` per
    row is deliberately NOT stubbed (router.py says so; one route today).
    """
    if fictional_scope_id is not None:
        from packages.spine.understand.pipeline import FictionalPassRuntime
        from uuid import UUID
        if host!='127.0.0.1' or type(fictional_scope_id) is not UUID or window_at is None:
            raise ValueError('Explicit fictional loopback scope and campus clock are required.')
        runtime=FictionalPassRuntime(fictional_scope_id,port,False)
        release=_taxonomy_release_in_force(conn)
        if release is None:
            return None
        def requested_model(step):
            # Structural/no-call history only. Called stages use current registered
            # manifests inside their actual dispatch owner, never this tuple.
            routed=route_in_force(conn,step=step)
            return routed.model_id,routed.model_version
        return Understanding(None,ratified_prompts,requested_model,release,window_at,None,None,True,runtime)
    if prompts_for is None or prompts_for is ratified_prompts:
        log.info('understanding: unconfigured — production qualification and flow authority unavailable')
        return None
    gaps, release, route = _ingredients(conn, model, window_at)
    if gaps:
        # NAMES, never values: every item here is the NAME of a missing
        # ingredient, and the one that is a secret is named by its variable.
        log.info("understanding: unconfigured — missing %s", ", ".join(gaps))
        return None
    if model is None:
        # THE RATIFIED ROW IS THE MODEL (D-094). `_ingredients` returned no
        # gaps, so the route is in force, its provider is on the allowlist,
        # and its pair is priced.
        provider, model = route.provider, (route.model_id,
                                           route.model_version)
    else:
        provider = HEALTH_PROVIDER
    # A LOUD REFUSAL BEATS A SILENT UNPACK. `_seal` does
    # `model_id, model_version = model_for(step)`, so a bare two-character
    # string would unpack into two one-character columns of an immutable row.
    if not (isinstance(model, tuple) and len(model) == 2
            and all(isinstance(p, str) and p for p in model)):
        raise ValueError(
            "model must be (model_id, model_version) — both non-empty "
            "strings; they are sealed into `spine.ai_runs`, which cannot be "
            f"repaired, and {model!r} is not that")
    return Understanding(
        call=build_call(
            provider=provider, model=model[0],
            first_progress_seconds=BUDGETS["first_progress_seconds"],
            hard_timeout_seconds=BUDGETS["hard_timeout_seconds"],
            max_tokens=MAX_TOKENS_PER_STEP,
            host=host, port=port, tls=host is None,
            # FOUNDER-RATIFIED "medium" for the understand steps
            # (D-137 ruling 2, 2026-08-26) — a reasoning control, not a
            # sampling param; K3's measured default thinking (~8.3s)
            # ate the card clock and most of the token budget.
            reasoning_effort="medium"),
        # HIS TEXTS BY DEFAULT (P-1's builder). A witness may still hand in
        # its own — a scripted provider needs a prompt it can key a
        # transcript to — and that override is what keeps every existing
        # caller working.
        prompts_for=prompts_for or ratified_prompts,
        model_for=lambda step: model,
        taxonomy_release=release,
        window_at=window_at,
        # THE CREDENTIALED DSN, from the one variable this process already
        # cannot run without (`main` reads it to connect at all); the KEY is
        # the routed provider's (`health_provider(conn)`, inside).
        health=durable_health(os.environ["SPINE_DATABASE_URL"], conn),
        # SEALED with every run this bundle produces (`ai_runs.provider`).
        provider=provider,
        capture_inputs=prompts_for is None or prompts_for is ratified_prompts)


# The logger owns a finite output schema. Raw beat results are not log-safe.
_BEAT_LOG_ORGANS = (
    "understanding", "lifecycle", "dispatch", "last_inch", "chain",
    "ratified", "stale", "page",
)
_BEAT_LOG_OPTIONAL = ("understanding", "dispatch", "ratified", "page")
_BEAT_LOG_COUNTERS = {
    "understanding": ("understood", "recovered", "drafted", "to_a_human"),
    "lifecycle": ("expired",),
    "dispatch": ("armed",),
    "last_inch": ("opened", "standing", "refused"),
    "chain": ("anchored", "tenant_anchored"),
    "ratified": ("routed", "drafted", "unclaimed", "deferred_at_queue",
                 "deferred_during_route"),
}
_BEAT_LOG_LIST_COUNTS = {
    "understanding": (("failures", "failures"),),
    "dispatch": (("dispatch_returns", "dispatched"), ("refused_items", "refused")),
    "ratified": (("failures", "failures"),),
}
_BEAT_LOG_MAX_COUNT = (1 << 63) - 1


def _beat_log_string_keys(value) -> bool:
    # Reject a dict subclass or hostile key before ANY mapping lookup: even a
    # lookup by a safe string can otherwise invoke a colliding key's __eq__.
    return type(value) is dict and all(type(key) is str for key in value)


def _beat_log_projection(out) -> dict | None:
    """Project plain fixed log values; returned never means full success.

    Unknown result details are intentionally omitted, never stringified. Raw
    output is not modified or qualified for any other consumer. Missing or
    malformed required counters are marked, not silently replaced with zero.
    """
    projected = {"schema": "beat-log/v1", "organs": {}}
    if not _beat_log_string_keys(out):
        projected["invalid_output"] = True
        return projected
    if any(key not in _BEAT_LOG_ORGANS + ("errors", "stopped_before") for key in out):
        projected["invalid_output"] = True

    errors = out.get("errors")
    if not _beat_log_string_keys(errors):
        projected["invalid_output"] = True
        errors = {}
    elif any(key not in _BEAT_LOG_ORGANS + ("last_beat",) for key in errors):
        projected["invalid_output"] = True

    stopped = set()
    if "stopped_before" in out:
        raw_stopped = out["stopped_before"]
        if type(raw_stopped) is not list:
            projected["invalid_output"] = True
        else:
            for name in raw_stopped:
                if type(name) is not str:
                    projected["invalid_output"] = True
                elif name not in _BEAT_LOG_ORGANS or name in stopped:
                    projected["invalid_output"] = True
                else:
                    stopped.add(name)

    for name in _BEAT_LOG_ORGANS:
        present = name in out
        if name in errors:
            item = {"status": "failed"}
            if present or name in stopped:
                item["invalid_output"] = True
        elif name in stopped:
            item = {"status": "stopped"}
            if present:
                item["invalid_output"] = True
        elif present:
            value = out[name]
            safe_mapping = _beat_log_string_keys(value)
            if (safe_mapping and name in _BEAT_LOG_OPTIONAL
                    and len(value) == 1 and "unconfigured" in value
                    and type(value["unconfigured"]) is str):
                item = {"status": "unconfigured"}
            else:
                item = {"status": "returned"}
                fields = _BEAT_LOG_COUNTERS.get(name, ())
                lists = _BEAT_LOG_LIST_COUNTS.get(name, ())
                if not safe_mapping:
                    # stale/page payload shapes are outside this finite source
                    # review; no fields or values from them are read or logged.
                    if fields or lists or type(value) is dict:
                        item["invalid_output"] = True
                else:
                    counts = {}
                    for key in fields:
                        count = value.get(key)
                        if type(count) is int and 0 <= count <= _BEAT_LOG_MAX_COUNT:
                            counts[key] = count
                        else:
                            item["invalid_output"] = True
                    for target, source in lists:
                        rows = value.get(source)
                        if type(rows) is list and len(rows) <= _BEAT_LOG_MAX_COUNT:
                            counts[target] = len(rows)
                        else:
                            item["invalid_output"] = True
                    if counts:
                        item["counters"] = counts
        else:
            continue
        projected["organs"][name] = item
    if "last_beat" in errors:
        projected["organs"]["last_beat"] = {"status": "failed"}

    # Preserve the quiet all-unconfigured/empty envelope. A returned result,
    # failure, stop or schema fault is visible, without claiming overall health.
    if ("invalid_output" not in projected and all(
            item["status"] == "unconfigured" and "invalid_output" not in item
            for item in projected["organs"].values())):
        return None
    return projected


def _log_beat(out: dict) -> None:
    """Emit one finite privacy projection; arbitrary beat content stays out.

    Returned is not successful. Counters describe only the named worker return
    fields, and opaque nested results/error prose/identifiers never enter JSON.
    This boundary neither changes raw beat results nor qualifies other logs.
    """
    projected = _beat_log_projection(out)
    if projected is not None:
        log.info("beat: %s", json.dumps(projected))


def run_forever(dsn: str, *, tenant_id: str, interval: int = BEAT_SECONDS,
                once: bool = False, **seams) -> dict:  # pragma: no cover
    """The standing loop, or ONE beat under `--once`.

    RECONNECTS on a world failure for `intake/worker.py`'s measured reason:
    a door restarted PostgreSQL under that worker and watched every later
    tick raise against the corpse while the process stayed up and its log
    said "backing off". A worker that wedges quietly is worse than one that
    dies.

    The world-vs-row classification is `damper.WORLD`, imported rather than
    re-listed: it is PUBLIC for exactly this ("the standing worker must
    classify"), and a second copy of that tuple is a second thing to keep
    true. Anything outside it is row-shaped, is not caught here, and ends
    the process — a supervisor restarting a dead worker is recoverable.
    """
    conn = None
    out = None
    try:
        while True:
            try:
                if conn is None:
                    conn = _connect(dsn, tenant_id)
                out = beat(conn, tenant_id=tenant_id, draft_dsn=dsn, **seams)
                _log_beat(out)
                if once or _stop_requested():
                    return out
                time.sleep(interval)
            except WORLD as exc:
                log.warning("beat: the world failed (%s) — reconnecting "
                            "in %ss", type(exc).__name__, BACKOFF_SECONDS)
                try:
                    if conn is not None:
                        conn.close()
                except Exception:  # noqa: BLE001
                    pass
                conn = None
                if once:
                    raise
                time.sleep(BACKOFF_SECONDS)
    finally:
        original_control=sys.exc_info()[1]
        cleanup_error=None
        runtime=None
        pending=None

        def remember_cleanup_failure(region, exc):
            nonlocal cleanup_error
            if cleanup_error is None or (isinstance(cleanup_error,Exception) and not isinstance(exc,Exception)):
                cleanup_error=exc
            if runtime is not None:
                with runtime._owner.lock:
                    runtime._owner.cleanup_status[region]={
                        'state':'unconfirmed' if region=='connection_close' else 'failed',
                        'error':type(exc).__name__}

        try:
            try:
                understanding=seams.get('understanding')
                if understanding is not None:runtime=understanding.fictional_runtime
                if runtime is not None:
                    from packages.spine.understand.pipeline import (reconcile_fictional_runtime,
                        fictional_recovery_status,fictional_cleanup_diagnostics)
                    try:
                        if fictional_recovery_status(runtime):
                            reconcile_fictional_runtime(runtime,persistence_dsn=dsn,tenant_id=tenant_id)
                    except BaseException as exc:
                        remember_cleanup_failure('shutdown_reconcile',exc)
                    else:
                        with runtime._owner.lock:runtime._owner.cleanup_status.pop('shutdown_reconcile',None)
                    try:
                        pending=fictional_recovery_status(runtime)
                    except BaseException as exc:
                        remember_cleanup_failure('shutdown_status',exc)
                    else:
                        with runtime._owner.lock:runtime._owner.cleanup_status.pop('shutdown_status',None)
                    try:
                        if pending is None:
                            log.warning('inference recovery status unavailable at shutdown')
                        elif pending:
                            log.warning('inference evidence remains unconfirmed at shutdown: %s',json.dumps(pending))
                        diagnostic=fictional_cleanup_diagnostics(runtime)
                        if diagnostic:log.warning('inference cleanup diagnostics: %s',json.dumps(diagnostic))
                    except BaseException as exc:
                        remember_cleanup_failure('shutdown_log',exc)
                    else:
                        with runtime._owner.lock:runtime._owner.cleanup_status.pop('shutdown_log',None)
            finally:
                # Independent cleanup still gets its opportunity when status,
                # diagnostics or their logging handler raises a second control.
                if conn is not None:
                    try:
                        conn.close()
                        if not conn.closed:raise RuntimeError('Worker connection close is unconfirmed.')
                    except BaseException as exc:
                        remember_cleanup_failure('connection_close',exc)
                    else:
                        if runtime is not None:
                            with runtime._owner.lock:
                                runtime._owner.cleanup_status.pop('connection_close',None)
                                if runtime._owner.lease_connection is conn:
                                    runtime._owner.lease_connection=None
                                    runtime._owner.lease_card_id=None
                                    if 'lease_release' in runtime._owner.cleanup_status:
                                        runtime._owner.cleanup_status['lease_release']['state']='confirmed_by_connection_close'
        except BaseException as exc:
            # Covers failures in the cleanup bookkeeping itself. The final
            # propagation below still selects the original process control.
            if cleanup_error is None or (isinstance(cleanup_error,Exception) and not isinstance(exc,Exception)):
                cleanup_error=exc
        finally:
            try:
                if out is not None and runtime is not None:
                    # Closing this worker's connection may have resolved its
                    # retained lease. Publish only a fresh post-close snapshot;
                    # a failed read is explicitly unavailable, never the old one.
                    out['pending_inference_evidence_at_exit']=None
                    from packages.spine.understand.pipeline import (fictional_recovery_status,
                        fictional_cleanup_diagnostics)
                    try:
                        out['pending_inference_evidence_at_exit']=fictional_recovery_status(runtime)
                    except BaseException as exc:
                        remember_cleanup_failure('shutdown_status',exc)
                    else:
                        with runtime._owner.lock:runtime._owner.cleanup_status.pop('shutdown_status',None)
                    out['inference_cleanup_diagnostics']=fictional_cleanup_diagnostics(runtime)
            except BaseException as exc:
                remember_cleanup_failure('shutdown_status',exc)
            finally:
                if original_control is not None and not isinstance(original_control,Exception):raise original_control
                if cleanup_error is not None and (original_control is None or not isinstance(cleanup_error,Exception)):
                    raise cleanup_error


def _install_signal_handlers() -> None:  # pragma: no cover
    def _handler(_signum, _frame):
        global _STOPPING
        _STOPPING = True
        log.info("beat: stop requested — finishing the current organ")
    signal.signal(signal.SIGTERM, _handler)
    signal.signal(signal.SIGINT, _handler)


def main(argv=None) -> int:  # pragma: no cover
    """`python3 -m packages.spine.worker [--once] [--interval N]`.

    **IT ASSEMBLES WHAT IT MAY, AND NOTHING IT MAY NOT.** The env carries the
    two variables the API already reads (a worker that invented its own names
    meant copying the API's environment got a KeyError at boot) and, when the
    founder's funded key lands beside them, THE ROUTED PROVIDER'S key env
    (`FIREWORKS_API_KEY` under THE HANDOFF's ratified route — the gap list
    names the exact variable). The mind is assembled ONCE, at boot: a call, a
    breaker, a route and a release are boot facts, and re-deriving them every
    beat would ask `spine.releases` — and now `spine.ai_model_routing` — a
    question whose answer is a ratification act. (The corollary is named: a
    route the founder ratifies AFTER boot reaches the mind and the breaker
    key at the next boot, exactly as a new taxonomy release does.) Whatever is missing is named in one
    log line and the beat reports `unconfigured` — which is still what an
    honest first run of this process looks like: it folds the chain, sweeps
    the last inch, and says which seams it does not have.

    **THE BOOT READ IS ITS OWN CONNECTION, and the ceiling is the module's
    own posture:** `run_forever` reconnects around a world failure, this one
    does not — a database that is down at boot ends the process, and a
    supervisor restarting a dead worker is recoverable (this file's own rule
    for anything row-shaped).
    """
    ap = argparse.ArgumentParser(prog="packages.spine.worker",
                                 description="the dispatch worker's clock")
    ap.add_argument("--once", action="store_true",
                    help="run exactly one beat and exit")
    ap.add_argument("--interval", type=int, default=BEAT_SECONDS,
                    help=f"seconds between beats (default {BEAT_SECONDS})")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    _install_signal_handlers()
    dsn = os.environ["SPINE_DATABASE_URL"]
    tenant_id = os.environ["SPINE_TENANT_ID"]
    # **THE CALENDAR IS ITS OWN SEAM** — and it LANDED (R-3, ruled
    # 2026-08-28: "Prep + on-call page"), FOR BOTH ORGANS (the R-3
    # door's B2: a first cut handed the clock to routing alone and left
    # the mind's identical `calendar_window` gap welded — organ 1 could
    # never assemble from this function even with key, route, price and
    # release all landed, and the weld's only disclosure was the very
    # comment that cut deleted). The window assembles FIRST, on its own
    # connection, and feeds the MIND's assembly and the routing organ
    # alike. 0119 made the hours a RATIFIED ROW (08:00–18:00
    # tenant-local, weekdays — his own numbers); the clock is boot-once
    # like the mind and unconfigured-honest like the mind (no timezone /
    # no row / a malformed-by-ratification row → None with the reason,
    # printed aloud — never a guessed clock, Q-31's own refusal).
    conn = _connect(dsn, tenant_id)
    try:
        window_at, window_reason = assemble_window(conn,
                                                   tenant_id=tenant_id)
    finally:
        conn.close()
    if window_reason:
        print(f"worker: calendar unconfigured — {window_reason}",
              flush=True)
    conn = _connect(dsn, tenant_id)
    try:
        understanding = assemble_understanding(conn, window_at=window_at)
    finally:
        conn.close()
    run_forever(dsn, tenant_id=tenant_id, interval=args.interval,
                once=args.once, understanding=understanding,
                window_at=window_at)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
