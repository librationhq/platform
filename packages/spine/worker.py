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
     REAL pipeline (`walk.understand_and_route` → `run_pipeline`), then
     drafted (`notify.draft.assess_and_draft`). The trigger is the CARD's
     OWN STATE, which is why neither organ gets an HTTP route: see THE
     ROUTE QUESTION below.
  2. **THE CLOCK A HUMAN SET** — notices whose own expiry has passed are
     ENDED (`lifecycle.expire_due_notices`, Q-35), their held rows
     withdrawn with that clock as the reason. It runs BEFORE the wire so
     nothing that is over gets a chance at it.
  3. **DISPATCH** — approved notices are armed on §5.7's rail, the rail is
     drained through `notify.send.run_send`, and held rows whose clock has
     elapsed are released (`release_deferred`). Every one of those goes
     through the REAL fence: a freeze refuses, a revocation refuses, the
     cap refuses, a suppression is recorded per person.
  4. **THE LAST INCH** — `open_restore_reach_tasks` opens the tasks a named
     human must work, and seals that it did. First, in its own catch, the
     living audience (`notify.living_audience`, RA-1, 2026-10-01) compares
     each standing notice's audience with the approved one and parks a
     change beyond §7d row 6 for a named human — inside this organ, not as
     a new one, because the organ list is bound.
  5. **THE CHAIN** — `fold_staging` folds this beat's staged events into
     the hash chain, and (only when a TSA signer is configured) anchors
     the cards whose folded events are not yet under a Merkle leaf.
  9. **THE WORK ORDER** (organ 9, 2026-09-24; organs 6–8 are named at
     their `organ()` calls in `beat`) — §5.3's projection is drafted
     through `workorder.draft_work_order` + `OwnStore` for every routed
     card with no live one, idempotent under 0040's lease; elevated
     cards are WITHHELD and counted (founder ruling 75 of 2026-09-24).
 10. **THE TERMINAL** (organ 10, D-7; it runs right after the chain) — a
     card at `(active, verified_resolved, protect_complete)` whose guard
     holds on its REAL rows moves to `resolved_pending_proof`; the
     tenant's export is verified against the PINNED authority, and only a
     GREEN verdict seals `card.proof_finalized` — naming a checkpoint over
     the card's root whose token verifies against the pin — and reaches
     `resolved`. Anything less holds there, named with the layer that
     failed. A card whose protection reached nobody does not move while a
     draft is still armed or a recall still in flight on the rail: it
     stays `active`, held at layer `rest` with the reason (ruling 118).
     First, per tenant, the rail lets go of every pending item whose
     notice a human recalled (`complete_recalls`): it can never fly.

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

## WHAT THIS PROCESS MAY NOT INVENT — THE FIVE INJECTED SEAMS

Every seam below is an ARGUMENT with no default, and an unconfigured seam
makes its organ report `unconfigured` rather than pretend (§8.4: *"honest
visibility, never a pretended NOC"*; the email seam is named at boot
instead — its bullet says why). Each one is a value this repo has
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
  * `email_adapter` — the email seam (`email.py`), the fallback channel
    `cascade.py` staggers behind SMS unless the class fires in parallel.
    Founder ruling 71 of 2026-09-24 reads AC-1's two Phase-1 channels as
    these two, shown on fakes whose states are disclosed as a fake's; no
    provider here either (the SES adapter lands at the wire gate). It
    rides the SAME fence: `_dispatch` hands it to `run_send` and
    `release_deferred` beside the SMS seam. Unconfigured ⇒ `run_send`
    mints no email row (a row with no seam is stranded the day it is
    born) and the organ runs on SMS alone — so `main()`'s boot line
    names this gap, not the beat.
  * `sign` — the RFC-3161 TSA. `anchor.py`: *"which TSA is trusted is a
    FOUNDER/config choice, named here and never invented"*. Unconfigured ⇒
    the beat still FOLDS (the chain advances) and simply does not anchor.
    `main()` assembles a LOCAL test authority when `SPINE_LOCAL_TSA_DIR`
    names one (`assemble_signer`, D-8) and says `unconfigured` aloud when
    it does not; which REAL authority is trusted stays his configuration.
    Its twin, `trusted_ca_pem`, is THE PIN: `SPINE_TSA_CA`, else the
    local authority's own `ca.crt` (said aloud at boot), read ONCE as bytes
    by `assemble_signer` — every token the signer returns and every export
    the terminal judges is verified against those same bytes; either
    missing leaves the terminal organ `unconfigured`.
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
    *(AC-10, 2026-10-11: a row ALREADY `outcome_ambiguous` is now worked
    on every beat — `reconcile_ambiguous` in `_dispatch`, on the ratified
    15-minute window. The two above still are not run.)*
    *(AC-10 round 2, 2026-10-12: BOTH ARE RUN NOW — `_dispatch` resumes a
    stranded `dispatching` notice and sweeps a row stranded `sending`, on
    PS-5's PROVISIONAL 60 s (`send.SEND_UNKNOWN_SECONDS`), the number the
    hand set under ruling 72 and the founder may strike. The entry above
    stays as the record of the earlier call.)*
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
    *(2026-12-26: no longer so. `_redraft_owed`, at the end of the beat,
    finds a card the machine routed whose draft was lost and drafts again;
    `_draft_once` keeps that from becoming a second notice.)*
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
**The world is not an organ** (G-J4-d): a connection that died fails
every organ after it and every beat after that, so it leaves the beat for
`run_forever`'s reconnect.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import logging
import os
import signal
import subprocess
import tempfile
import time
import uuid
from collections import namedtuple
from contextlib import contextmanager, nullcontext, suppress
from datetime import datetime, timezone
from functools import partial

import psycopg
from psycopg.pq import TransactionStatus

from packages.spine import ride_back
from packages.spine.reasons import SQL_INVISIBLE_CHARS_REGEX
from packages.spine.intake.damper import WORLD
from packages.spine.escalation import (AppealClockPartial,
                                       sweep_appeal_clocks, sweep_stale)
from packages.spine.paging import sweep_pages
from packages.spine.notify.aggregate_cap import _UUID_REGEX
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget
from packages.spine.notify.templates import select_and_fill
from packages.spine.notify.wires import assemble_wires
from packages.spine.notify.compose import OFF_SPAN, URGENCY_CLASSES
from packages.spine.notify.dispatch import (
    EpochStale,
    prioritize_pending_dispatches,
    verify_hold_epoch,
)
from packages.spine.notify.draft import assess_and_draft
from packages.spine.notify.living_audience import observe_standing_notices
from packages.spine.notify.lifecycle import (complete_recalls,
                                             expire_due_notices, rest_holds)
from packages.spine.notify.correction import (BACK_TO_TRIAGE, DISPATCHED,
                                              active_correction_holds,
                                              correction_holds)
from packages.spine.notify.restore_reach import (RestoreReachPartial,
                                                 open_restore_reach_tasks)
from packages.spine.notify.send import (SEND_UNKNOWN_SECONDS, NotFictional,
                                        Unsendable, _any_fictional_only,
                                        _enclosure, _require_fictional,
                                        check_sendable, mark_ambiguous,
                                        reconcile_ambiguous,
                                        record_unsendable, release_deferred,
                                        resume_send, run_send, wall_clock)
from packages.spine.proof.export import verify_export_for_terminal_seal
from packages.spine.proof.verify import VerifyResult
from packages.spine.reasons import (
    has_visible_character,
    require_canonical_uuid,
    require_visible_single_line,
)
from packages.spine.route.apply import (ActionRefused, _actor,
                                        _card_is_elevated,
                                        _intake_distress_engaged, _literal,
                                        commit_action, route_card)
from packages.spine.route.resolve import Assignment
from packages.spine.store.anchor import (TimestampOutage, _validate_ca_pem,
                                         checkpoint_card, checkpoint_digest,
                                         local_tsa_signer, make_query,
                                         outage_as_refusal, verify_reply,
                                         verify_token)
from packages.spine.store.fold import fold_staging
from packages.spine.store.merkle import leaf_hash, merkle_root
from packages.spine.tenancy import assert_session_tenant
from packages.spine.triage.handoff import sweep
from packages.spine.triage.operator_commands import (
    expire as expire_operator_commands)
from packages.spine.triage.handoff_fake import GovernedHandoffFake
from packages.spine.triage.ratify import RATIFICATION_LITERALS
from packages.spine.understand.health_store import (
    HEALTH_PROVIDER, DbProviderHealth, health_provider)
from packages.spine.understand.pipeline import BUDGETS, _card_lease
from packages.spine.understand.prompts import (
    graph_release_in_force, prompts_for as ratified_prompts)
from packages.spine.understand.router import (NoRatifiedRoute, PROVIDERS,
                                              UnpricedPair, build_call,
                                              price_in_force, route_in_force)
from packages.spine.window import assemble_window
from packages.spine.walk import (_advance_to_triaged,
                                understand_and_route)
from packages.spine.workorder.contract import Refused
from packages.spine.workorder.store import OwnStore, draft_work_order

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
                     "window_at health provider", defaults=(None,))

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


def _sleep_unless_stopped(seconds: float) -> bool:
    """`run_forever`'s one sleep, between beats and in the backoff: the stop
    flag is read between 1 s slices, and True means a stop was asked for, so
    the caller returns instead of beating or reconnecting (door 4564 A1;
    door 4588 A1). A bare `time.sleep` resumes after the handler (PEP 475)
    and waits the whole span out."""
    # ponytail: 1 s slices, so a stop waits up to one; an Event the handler
    # sets if that second ever matters.
    deadline = time.monotonic() + seconds
    while not _stop_requested() and time.monotonic() < deadline:
        time.sleep(1)
    return _stop_requested()


_FATAL_WORLD_ERRORS = (
    psycopg.InterfaceError,
    psycopg.InternalError,
    OSError,
    MemoryError,
)


def _conn_is_dead(conn) -> bool:
    """True iff `conn.closed` or `conn.broken` is exact `True` (never
    truthy non-bool proxies, #3475)."""
    try:
        if getattr(conn, "closed", False) is True:
            return True
    except Exception:  # noqa: BLE001
        pass
    try:
        if getattr(conn, "broken", False) is True:
            return True
    except Exception:  # noqa: BLE001
        pass
    return False


def _find_fatal_world_error(
    exc: BaseException | None,
) -> BaseException | None:
    """Walk `exc` and its `__cause__` chain (cycle-safe), returning the first
    `_FATAL_WORLD_ERRORS` instance or `None` (#3475)."""
    seen: set[int] = set()
    cur = exc
    while cur is not None and id(cur) not in seen:
        seen.add(id(cur))
        if isinstance(cur, _FATAL_WORLD_ERRORS):
            return cur
        cur = cur.__cause__
    return None


def _is_fatal_world(conn, exc: BaseException | None = None) -> bool:
    """True when `conn` is closed/broken or `exc` (or any exception in its
    `__cause__` chain) is a fatal non-DB `WORLD` error that must escape inner
    loops and organ isolation (#3475)."""
    if _conn_is_dead(conn):
        return True
    return _find_fatal_world_error(exc) is not None


def _close_quietly(conn) -> None:
    """Close `conn` without letting cleanup failures mask prior `WORLD`
    errors or crash committed beat/boot teardown (#3478)."""
    if conn is None:
        return
    try:
        conn.close()
    except Exception:  # noqa: BLE001 — cleanup must never mask prior error
        log.debug("worker: connection close failed during cleanup", exc_info=True)


def _require_canonical_tenant_id(tenant_id: object) -> str:
    """Canonicalize `tenant_id` via `require_canonical_uuid`, defending
    against forged `object.__new__(uuid.UUID)`, `str`/`UUID` subclasses
    (`CrossTenantStr`), and `HostileRepr` (#3534)."""
    if type(tenant_id) is uuid.UUID:
        try:
            raw_int = object.__getattribute__(tenant_id, "int")
        except AttributeError:
            raise ValueError("tenant_id must be a valid UUID") from None
        if type(raw_int) is not int or not (0 <= raw_int < (1 << 128)):
            raise ValueError("tenant_id must be a valid UUID")
        return require_canonical_uuid(tenant_id, field="tenant_id")
    if type(tenant_id) is not str:
        raise ValueError(
            "tenant_id must be a valid UUID "
            f"(got {type(tenant_id).__name__})"
        )
    try:
        return require_canonical_uuid(tenant_id, field="tenant_id")
    except ValueError:
        raise ValueError(
            "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced)"
        ) from None


def _require_optional_callable(value: object, *, name: str) -> None:
    """Require `value is None or callable(value)` before any DB mutation."""
    if value is not None and not callable(value):
        raise TypeError(
            f"{name} must be callable or None, got {type(value).__name__}"
        )


@outage_as_refusal()
def _require_trusted_ca_pem(
    trusted_ca_pem: object, *, required: bool, caller: str = "worker",
) -> bytes | None:
    """Require exact non-empty immutable `bytes` validated once via
    `anchor._validate_ca_pem` before any DB write (#3476)."""
    if trusted_ca_pem is None:
        if required:
            raise ValueError(
                f"{caller} requires non-empty bytes trusted_ca_pem"
            )
        return None
    if type(trusted_ca_pem) is not bytes or not trusted_ca_pem:
        raise ValueError(
            f"{caller} requires exact non-empty bytes trusted_ca_pem "
            f"(got {type(trusted_ca_pem).__name__})"
        )
    return _validate_ca_pem(trusted_ca_pem)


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
    tenant_id = _require_canonical_tenant_id(tenant_id)
    conn = psycopg.connect(dsn, autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
    except Exception:
        _close_quietly(conn)
        raise
    return conn


# ── organ 1: understanding ───────────────────────────────────────────────
def _pending_cards(conn, *, tenant_id: str, limit: int) -> list[tuple]:
    """Cards on `received` with the reports that are their input refs.

    OLDEST FIRST: a queue that served the newest first would leave the
    first report of a flood permanently behind the last one.

    **AND OLDEST-FIRST IS NOT A TOTAL ORDER BY ITSELF, WHICH IS WHY BOTH
    ORDER BYs BELOW CARRY A FINAL TIEBREAK.** `spine.reports.received_at`
    and `spine.cards.created_at` are both `NOT NULL DEFAULT now()` —
    TRANSACTION START — so rows written in one transaction tie to the
    microsecond and the uuid keys break that tie AT RANDOM. That is
    0017's P2-1 on this exact table (`console.queue` tiebreaks on
    `r.report_id`; two reports tied on tier AND arrival otherwise let an
    unrelated UPDATE flip which one represented the card), and it is the
    defect 0093 cured on `spine.send_freeze_episodes` and 0096 on
    `spine.event_staging`. **THE TIEBREAK IS THE ONE THE SIBLING READERS
    ALREADY USE, not one chosen here:** `report_id`, as in `console.queue`
    (0017 → 0038) and `understand/prompts.py::_reports`. Driven on this
    schema with ten reports tied on one card: `ORDER BY r.received_at`
    alone disagreed with the order both siblings produce 200/200;
    with `r.report_id` appended, 0/200. It matters because this list is
    sealed into `spine.ai_runs.input_refs` / `source_refs`, and that row
    can never be repaired.

    **THE LIMIT, SAID PLAINLY: the tie is reachable at this query and is
    not yet PRODUCED by the live path.** No writer here builds a card
    with two reports — `intake/intake.py::intake_report` mints a FRESH
    card per report, and the damper's drain calls it once per queued row
    — so today every card reaching this queue carries exactly one. The
    writer that would make the tie live is the one `intake/damper.py`
    names for itself: *"many reports becoming ONE desk item carrying a
    corroboration count — needs §5.2's card merge, which is unbuilt."*
    The tiebreak is seated ahead of that because the row it protects is
    INSERT-only, not because the defect is live today.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT c.card_id, array_agg(r.report_id ORDER BY r.received_at, "
            "r.report_id) "
            "FROM spine.cards c "
            "JOIN spine.reports r ON r.tenant_id = c.tenant_id "
            "  AND r.card_id = c.card_id "
            # 'understanding' TOO (R-1, 2026-08-28 — REWRITTEN after
            # the R-1 door's B1: a first cut blamed the dirty prompt,
            # which F-11 cured 2026-08-15 — `run_pipeline`'s
            # except-BaseException lands every in-pass raise in
            # `triage_review`, witnessed by test_pii's later-round leg).
            # The TRUE strand classes this pick covers: (a) PROCESS DEATH
            # mid-pass (crash/OOM/SIGKILL — no except runs; no TERMINAL
            # EVENT staged, so the full re-run mints no duplicate event —
            # completed rounds' ai_runs step rows DO exist and a re-run
            # adds fresh ones, real re-spent calls the meter rightly
            # counts) and the
            # same-shaped case where `_land_for_a_human`'s best-effort
            # landing itself failed; (b) the seal/advance crash gap on
            # the CONTINUE route, which takes walk.py's RULED narrow path
            # (`_recover_sealed_strand`), never the re-run. With one
            # worker (`run_forever` sleeps only after the synchronous
            # beat returns) a card on 'understanding' at fetch time IS a
            # prior beat's leaving. MULTI-worker residue, credited
            # honestly: `_card_lease`'s advisory lock already refuses a
            # truly-concurrent second pass loudly; what remains is the
            # sequential-interleave duplicate (B picks, A finishes, B
            # re-runs through `_MAY_START`'s tolerance) — owed WITH that
            # deployment. A deterministic re-failing card burns real
            # calls each beat, BOUNDED by two standing walls (the spend
            # ceiling abstains the pass; an opening breaker degrades it
            # to a human) and TIMED by the waiting clock.
            "WHERE c.tenant_id = %s AND c.base IN ('received', "
            "'understanding') "
            # #2371: exclude erased/blanked/invisible-only reports so a member
            # who exercised erasure before Organ 1 runs does not burn metered
            # LLM calls on blank input or seal empty-input classifications.
            # Uses 0107 clause (1) (C* + Z*, matching reasons.has_visible_character
            # while still admitting lawful multi-line reports) so SQL and Python
            # never split on U+200B / U+202E / other invisibles.
            # Matches envelope._CONTENT_OF_CLASS's sentinel law for both
            # named reporters and NULL/empty/literal 'anonymous'.
            "  AND regexp_replace(r.content_text, %s, '', 'g') <> '' "
            "  AND NOT EXISTS ("
            "    SELECT 1 FROM spine.dek_registry d "
            "    WHERE d.tenant_id = r.tenant_id "
            "      AND d.card_id = r.card_id "
            "      AND d.data_class = 'report_content' "
            "      AND ("
            "        d.person_ref = COALESCE("
            "            NULLIF(r.reporter_ref, ''), 'anonymous')"
            "        OR (COALESCE(NULLIF(r.reporter_ref, ''), 'anonymous') = 'anonymous'"
            "            AND d.person_ref = '')"
            "      ) "
            "      AND d.shredded_at IS NOT NULL"
            "  ) "
            "GROUP BY c.card_id, c.created_at "
            "ORDER BY c.created_at, c.card_id LIMIT %s",
            (tenant_id, SQL_INVISIBLE_CHARS_REGEX, limit))
        return [(str(c), [f"report:{r}" for r in refs])
                for c, refs in cur.fetchall()]


def _recover_sealed_strand(conn, *, tenant_id: str, card_id: str) -> bool:
    """walk.py's OWN ruled recovery, built (R-1, 2026-08-28 — the door's
    B2): a crash between the pipeline's atomic seal+route and the
    orchestrator's advance leaves a card in `understanding` WITH
    `understand.pipeline_completed` already staged — and walk's residual
    rules "THE NARROW RECOVERY IS THIS FUNCTION ALONE — never a re-run of
    the whole orchestrator" (a re-run mints the forbidden SECOND completed
    event plus re-spent provider calls). The discriminator needs no
    payload read: the degraded and triage_review routes move the card in
    the SAME transaction as their seal (`_seal_pipeline`), so a card
    still in `understanding` beside a completed event can only be the
    continue-route gap. True → `_advance_to_triaged` alone, no re-run."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT EXISTS (SELECT 1 FROM spine.event_staging WHERE "
            "  tenant_id = %s AND card_id = %s "
            "  AND literal = 'understand.pipeline_completed') "
            "OR EXISTS (SELECT 1 FROM spine.events WHERE "
            "  tenant_id = %s AND card_id = %s "
            "  AND literal = 'understand.pipeline_completed')",
            (tenant_id, card_id, tenant_id, card_id))
        if not cur.fetchone()[0]:
            return False
    _advance_to_triaged(conn, tenant_id=tenant_id, card_id=card_id)
    # **WHERE THE RECOVERED CARD LANDS, SAID PLAINLY (the R-1 re-door's
    # B1):** `triaged` with no `claim.ratified` — the unclaimed backlog.
    # Organ 6 COUNTS it (`unclaimed`) and never works it; ~~no waiting
    # clock times `triaged`;~~ ~~no route
    # leads out but a human's ratify
    # from... nowhere (ratify CAS's from `triage_review`)~~
    # — DATED LIFT 2026-08-29 (the road-walk door's F-B3; old words kept
    # because they were true when written and the sweep that should have
    # caught them edited the lines above and below this one). FALSE
    # against `triage/ratify.py:_RATIFY_BASES = _lawful_bases(
    # "operator_ratify")`, which ASKS the statespec rather than naming a
    # base, and the statespec has said `triage_review | triaged` since
    # his ⌁ of the same morning. THE ROUTE OUT IS A HUMAN'S RATIFY FROM
    # RIGHT HERE: driven live, `ratify()` on a stale unratified `triaged`
    # card succeeds.
    # **AND THE FIRST OF THOSE TWO STRUCK CLAUSES WAS RESTORED 2026-08-29
    # (the arc's own door, F3): the same lift DELETED it outright while
    # striking its neighbour.** In `git show HEAD:packages/spine/worker.py`
    # the sentence spans lines 436-438: *"Organ 6 COUNTS it (`unclaimed`)
    # and never works it; no waiting clock times `triaged`; no route
    # leads out but a human's ratify from... nowhere"* — three clauses;
    # the tree kept two.
    # That is the in-place rewrite this very block calls out ("old words
    # kept because they were true when written"), at the line range it
    # calls it out at, committed by the act of calling it out. The
    # replacement verdict is TRUE and stands unchanged below —
    # `escalation.py`'s `_CARD_WAITING_BASES` really does contain
    # `triaged`, so a waiting clock really does time it now — so what was
    # owed here was the FORM and never the correction: the true new words
    # keep their place, and the old ones keep theirs beside them, struck.
    # And this
    # recovery typically fires on the FIRST beat after the crash — i.e.
    # it removes the card from the understanding clock's reach before
    # that clock can ever tell a human. The card is SAVED from a re-run
    # and PARKED, visibly counted, quietly unworked. The onward member
    # — a waiting-clock arm for unratified-`triaged`, or a
    # deterministic re-route from the sealed claims — was a FOUNDER-LANE
    # decision, and HE RULED IT on 2026-08-29 at the 4AM council:
    # "(a) the waiting-clock arm". `triaged` is now in
    # `escalation.py`'s `_CARD_WAITING_BASES`, so W14-4's birth-age
    # clock reaches this card and a named human is told. Corrected here
    # 2026-08-29 by this hand under his exemption — the arm landed the
    # same night and these words did not follow it until now.
    # ~~STILL TRUE AND STILL OWED: the clock TELLS someone; it does not
    # give them a lever. From unratified-`triaged` the only human acts
    # are `early_not_campus` and `merge`, and both are gated on
    # `terminals_unblocked`, which the very escalation this arm opens
    # blocks via `stale_pending`. Named, not smuggled.~~
    # — DATED LIFT 2026-08-29 (the road-walk door's F-T2; old words kept).
    # This paragraph was written into this file by the same change that
    # falsified it: `statespec/model.py` in the same tree already made
    # `operator_ratify` a human act from `triaged`. **HALF OF IT WAS
    # ALWAYS FALSE AND HALF OF IT IS STILL OWED, and both halves are
    # driven rather than reasoned:**
    #   · THE CARRYING-FORWARD HALF IS CURED. The clock now opens on a
    #     lever: `ratify()` on a stale unratified-`triaged` card
    #     SUCCEEDS — measured — because `operator_ratify`'s guard reads
    #     `base` alone and carries no `terminals_unblocked` clause to be
    #     blocked by. A human paged about this card can say "yes, this is
    #     ours, here is what it is" and organ 6 carries it on.
    #   · THE CLOSING HALF IS STILL OWED, exactly as written. Measured on
    #     a stale `triaged` card: `dispose_not_campus` → REFUSED,
    #     `merge` → REFUSED, both by 0115's `stale_blocks_terminals`
    #     CHECK at the write (never by the vacuous statespec guard this
    #     paragraph credited — `commit_action`'s own docstring says why).
    #     A human who reads this card and concludes it is NOT the
    #     campus's still cannot honestly close it while the clock its own
    #     escalation opened is running. That is the surviving half of the
    #     dead end, and it is the founder's.
    # Named, not smuggled — which is what the old sentence got right.
    return True


def _card_intake_distress(conn, tenant_id: str, card_id: str) -> bool:
    """Tenant-scoped check for §5.1a deterministic intake distress (#2471)."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        return _intake_distress_engaged(cur, tenant_id, card_id)


#: `r`: the newest routing of card `c`. By `staging_seq`, the order the rows
#: were written in, never by a clock (0096).
_NEWEST_ROUTING = (
    "CROSS JOIN LATERAL (SELECT s.payload, s.staging_seq, s.created_at "
    "FROM spine.event_staging s WHERE s.tenant_id = c.tenant_id "
    "AND s.card_id = c.card_id AND s.literal = 'route.resolved' "
    "ORDER BY s.staging_seq DESC LIMIT 1) r ")
#: Whether audience 0 of card `c` got its draft after routing `r`. The seal and
#: not `spine.notices`: a rejected or withdrawn draft was drafted all the same.
_DRAFTED_SINCE = (
    "EXISTS (SELECT 1 FROM spine.event_staging d WHERE "
    "d.tenant_id = c.tenant_id AND d.card_id = c.card_id "
    "AND d.literal = 'notice.drafted' AND d.staging_seq > r.staging_seq "
    "AND d.payload->>'audience_idx' = '0')")


def _draft_once(conn, *, tenant_id: str, card_id: str, draft=None, **how) -> dict:
    """`assess_and_draft`, once for one routing, whichever worker gets there
    first. `assess_and_draft` drafts again when it is called again, and since
    `_redraft_owed` a second worker (two overlap at every deploy) can be on a
    card this one has just routed. So each caller drafts under the card's lease
    for drafting and asks the record first; a card already drafted answers like
    a card with nobody to tell: no notice from this call. `draft` drafts in its
    place."""
    with _card_lease(conn, tenant_id, card_id, "draft"):
        with conn.cursor() as cur:
            cur.execute("SELECT " + _DRAFTED_SINCE + " FROM (SELECT "
                        "%s::uuid AS tenant_id, %s::uuid AS card_id) c "
                        + _NEWEST_ROUTING, (tenant_id, card_id))
            row = cur.fetchone()
        if row is not None and row[0] is True:
            return {"notice_id": None}
        return (draft or assess_and_draft)(
            conn, tenant_id=tenant_id, card_id=card_id, **how)


def _understand(conn, *, tenant_id: str, understanding: Understanding,
                now: datetime, se_now=None) -> dict:
    """Walk every pending card through the REAL pipeline, then draft.

    Per-card isolation inside the organ: one card whose model call dies
    must not cost the campus the rest of its queue. The card is left
    wherever the pipeline left it (`understanding` on a mid-pass failure,
    which `walk.py` already declares as a strand with no automated
    recovery), and the beat carries the reason.
    """
    _require_optional_callable(se_now, name="se_now")
    check_se_now = se_now if se_now is not None else (lambda: now)
    understood = drafted = 0
    to_a_human = 0
    recovered = 0
    failures = []
    # Canon E9.2 (ARCHITECTURE.md:1455, 2004): while campus-wide serious-event
    # mode is live, automated AI understanding & auto-drafting suspend so named
    # humans take the loop directly.
    from packages.spine.notify.serious_event import active_serious_event_mode
    live_se = active_serious_event_mode(
        conn, tenant_id=tenant_id, now=check_se_now(), scope_zone=None)
    if live_se is not None:
        return {
            "understood": 0, "recovered": 0, "drafted": 0,
            "to_a_human": 0, "failures": [],
            "suspended_by_serious_event_mode": live_se.mode_id,
        }
    suspended_mode_id: str | None = None
    for card_id, input_refs in _pending_cards(
            conn, tenant_id=tenant_id, limit=CARDS_PER_BEAT):
        # Canon E9.2 (#3533): re-check campus-wide serious-event mode at every
        # card boundary using a live clock in production so mid-batch activation
        # strictly after beat start suspends remaining cards.
        live_se = active_serious_event_mode(
            conn, tenant_id=tenant_id, now=check_se_now(), scope_zone=None)
        if live_se is not None:
            suspended_mode_id = live_se.mode_id
            break
        # the seal/advance crash gap takes the RULED narrow path — never
        # the full re-run (walk.py's own law; _recover_sealed_strand).
        try:
            if _recover_sealed_strand(conn, tenant_id=tenant_id,
                                      card_id=card_id):
                recovered += 1
                continue
        except Exception as exc:   # noqa: BLE001 — per-card isolation
            if _is_fatal_world(conn, exc):
                raise
            failures.append({"card_id": card_id,
                             "error": f"recover: {type(exc).__name__}: {exc}"})
            continue
        graph_release = graph_release_in_force(conn)
        try:
            walked = understand_and_route(
                conn, tenant_id=tenant_id, card_id=card_id,
                call=understanding.call,
                # **THE SEAM, NAMED — founder ruling P-1** (`A40-PROMPT-RAT
                # 2026-08-15`): `prompts_for(card_id, step, card_so_far)`,
                # PER STEP. This line is the whole wiring: `_round_prompts`
                # asks it at the top of every round with the claims the
                # PRIOR rounds committed, so §5.1's "Card so far" column
                # stops being a promise. The connection is bound here and
                # not in the bundle because `main` assembles the mind on a
                # connection it then CLOSES.
                # **ONE READ OF THE GRAPH RELEASE PER CARD, HANDED TO
                # BOTH HALVES** (the re-door's WAVE-3 f89d4c7 F-1). The
                # builder used to read it again, per step, two provider
                # rounds after the pass snapshotted it — so a release
                # ratified mid-pass made U8 echo an id its own prompt had
                # pasted and the seam seal a sentence whose every clause
                # was false. Read here, bound into the builder AND handed
                # to the pass: `taxonomy_release`'s discipline, applied to
                # its sibling.
                prompts=partial(understanding.prompts_for, conn, card_id,
                                taxonomy_release=understanding
                                .taxonomy_release,
                                graph_release=graph_release),
                input_refs=input_refs, model_for=understanding.model_for,
                taxonomy_release=understanding.taxonomy_release,
                graph_release=graph_release,
                calendar_window=understanding.window_at(now), now=now,
                health=understanding.health,
                provider=understanding.provider)
            understood += 1
            if walked["route"] != "continue":
                # The pipeline parked the card for a named human (§5.9
                # `pipeline_abstain`). The machine stops — auto-routing a
                # card it was not confident about is the guessed entity
                # §5.1 forbids.
                to_a_human += 1
                continue
            if not isinstance(walked["outcome"], Assignment):
                # A `RoutingException`: no owner resolved, so there is no
                # accountable name to hang §5.6's triad on and NOTHING is
                # drafted. The card is already in `routing_exception` with
                # its partial path sealed; a person takes it from there.
                continue
            # **THE CLASS U4 COMPUTED MUST REACH THE NOTICE, AND THE FIRST
            # CUT OF THIS CALL DROPPED IT — found by the expiry witness's
            # held leg, which could not hold a row because every notice
            # this loop drafted was UNCLASSIFIED.** 0075 is explicit that
            # NULL means "unclassified" and that an unclassified notice is
            # **NOT HELD** (the asymmetry is deliberate: never delay a gas
            # leak for a comfort feature). So a worker that dropped the
            # class made every notice it drafted immune to quiet hours,
            # and Q-38's opt-out carve-out unreachable — the machine
            # computing a person-facing classification and then throwing
            # it away one function later.
            effective_urgency = walked["urgency"]
            effective_safety_adjacent = walked["safety_adjacent"]
            if (walked.get("intake_distress") is True
                    or _card_intake_distress(conn, tenant_id, card_id)):
                effective_urgency = "critical"
                effective_safety_adjacent = True
            # Canon E9.2 (#3533): re-check immediately before auto-drafting
            # in case campus-wide serious-event mode activated during the
            # multi-round LLM understanding pass.
            live_se = active_serious_event_mode(
                conn, tenant_id=tenant_id, now=check_se_now(), scope_zone=None)
            if live_se is not None:
                suspended_mode_id = live_se.mode_id
                break
            out = _draft_once(
                conn, tenant_id=tenant_id, card_id=card_id,
                entities=walked["entities"],
                owner_ref=walked["outcome"].owner_ref, now=now,
                urgency=effective_urgency,
                safety_adjacent=effective_safety_adjacent)
            # `notice_id is None` is §5.5's RECORDED no-impact
            # determination — sealed, and deliberately not a notice to
            # nobody. It is not a failure and is not counted as a draft.
            drafted += 1 if out["notice_id"] else 0
        except Exception as exc:  # noqa: BLE001 — one card, never the campus
            if _is_fatal_world(conn, exc):
                raise
            # THE CARD ID IS A CARD, NOT A PERSON (γ-D2, now RULED — C3-4:
            # ids and counts in a log, never the people): the id and the
            # exception type are what a log may carry.
            failures.append({"card_id": card_id,
                             "error": f"{type(exc).__name__}: {exc}"})
    report = {"understood": understood, "recovered": recovered, "drafted": drafted,
              "to_a_human": to_a_human, "failures": failures}
    if suspended_mode_id is not None:
        report["suspended_by_serious_event_mode"] = suspended_mode_id
    return report


# ── organ 2: the clock a human set ───────────────────────────────────────
def _expire(conn, *, tenant_id: str) -> dict:
    """End the notices whose OWN expiry has passed (Q-35, ruled
    2026-08-08: *"a sweeper MAY expire a notice on the clock a human
    already set"*).

    **THE OTHER HALF OF THE ARC-δ DOOR'S P1.** The fence refuses to send
    past an expiry (`dispatch.py`, both legs); this ENDS the notice so the
    refusal is not a permanent strand, and its held rows are withdrawn with
    the human's own clock cited. An active notice ends `expired` (served).
    **Since #483 a `dispatching` notice whose clock passes before activation
    ends too, `dispatch_expired`, ~~unserved~~ served (design A, the
    founder's decision of 2026-11-24), every person its end did not show
    reached owed a last inch:** before it, the sweep read only
    `notice_active`, so a dispatch the clock overtook stayed `dispatching`
    forever and nobody was asked to walk its last inch. The count rides out
    as `dispatch_expired`, only when non-zero, so every exact
    `{"expired": n}` this organ answered before still reads the same.

    **IT USES THE WALL CLOCK, NOT THE BEAT'S `now`, AND THAT IS NOT A
    DETAIL.** The beat's `now` is a DOMAIN input — `assess_and_draft`'s
    impact window brackets it, and a witness or a replay legitimately walks
    a fixture date. Enforcing a human's real-world deadline against a
    fixture clock would expire live notices on a rehearsal's calendar.
    So the sweeper reads the process clock for an ACTIVE notice and the
    fence reads the database's; both are wall clocks, and a skew between
    them only decides WHICH of the two refuses first — the notice is refused
    either way. **A `dispatching` notice is the exception (#483):** its end
    races the activation and the wire handoff, which read the database's
    clock, so its end reads that clock too (`expiry <= clock_timestamp()`,
    inclusive), under the notice's parent lock, and the three cannot
    disagree about one instant.

    **AND THE RIDE-BACK ASK'S HOUSEKEEPING RUNS FIRST, IN ITS OWN CATCH
    (2026-09-30; PR-135 A1; plan v3 §1.5b).** This organ is ungated, so an
    ask no text can ever carry still ends here on every campus. Since #483
    `expire_due_notices` also isolates each notice: a notice that refuses is
    logged, counted as `expiry_refused`, and does not starve the rest. A
    dispatching notice whose activation held the parent lock before its end
    is no refusal: it is counted `activated_before_end` and ends on its own
    clock at a later sweep. Each count, and the housekeeping's report under
    `ride_back`, rides out only when non-zero.
    """
    try:
        asks = ride_back.housekeep(conn, tenant_id=tenant_id)
    except Exception as exc:  # noqa: BLE001 — the asks, never the notices
        if _is_fatal_world(conn, exc):
            raise
        asks = {"errors": [{"code": "housekeeping",
                            "error": type(exc).__name__}]}
    try:
        commands_expired = expire_operator_commands(conn, tenant_id=tenant_id)
    except Exception as exc:  # noqa: BLE001 — command retention, never notices
        if _is_fatal_world(conn, exc):
            raise
        commands_expired = {"error": type(exc).__name__}
    failures, activated = [], []
    try:
        ended = expire_due_notices(conn, tenant_id=tenant_id,
                                   now=datetime.now(timezone.utc), errors=failures,
                                   activated=activated)
    except Exception as exc:  # noqa: BLE001 — preserve committed ride_back (#3214)
        commands_committed = (
            isinstance(commands_expired, int) and commands_expired > 0
        )
        if (_is_fatal_world(conn, exc)
                or not (asks or commands_committed or activated or failures)):
            raise
        report = {
            "expired": 0,
            **({"activated_before_end": len(activated)} if activated else {}),
            **({"expiry_refused": len(failures)} if failures else {}),
            **({"ride_back": asks} if asks else {}),
            **({"operator_commands_expired": commands_expired}
               if commands_committed else {}),
        }
        raise _Partial(report, f"{type(exc).__name__}: {exc}") from exc
    # COUNT ONLY: each entry names a notice and its ending, and the record
    # already carries every one (`notice.expired`, sealed). γ-D2's
    # log-shape question is RULED and this is its answer (C3-4).
    active = sum(item["state"] == "expired" for item in ended)
    preactive = len(ended) - active
    return {"expired": active,
            **({"dispatch_expired": preactive} if preactive else {}),
            **({"activated_before_end": len(activated)} if activated else {}),
            **({"expiry_refused": len(failures)} if failures else {}),
            **({"ride_back": asks} if asks else {}),
            **({"operator_commands_expired": commands_expired}
               if commands_expired else {})}


# ── organ 3: dispatch ────────────────────────────────────────────────────
#: Canonical regex-guarded UUID casts for `_arm_approved()` (#3213, #3480):
#: requires JSONB object + string field, trims full PG `uuid_in` whitespace
#: (`E' \t\r\n\v\f'`), and matches `aggregate_cap._UUID_REGEX` (hyphenated or
#: 32-hex, optional balanced `{...}`, case-insensitive) before `::uuid` so
#: non-canonical outbox/approval spellings match without `22P02`.
_ARM_SNAPSHOT_UUID = (
    "(CASE WHEN jsonb_typeof(ap.artifact) = 'object' "
    "AND jsonb_typeof(ap.artifact->'snapshot_id') = 'string' "
    f"AND btrim(ap.artifact->>'snapshot_id', E' \\t\\r\\n\\v\\f') ~* '{_UUID_REGEX}' "
    "THEN btrim(ap.artifact->>'snapshot_id', E' \\t\\r\\n\\v\\f')::uuid END)"
)
_ARM_OUTBOX_NOTICE_UUID = (
    "(CASE WHEN jsonb_typeof(o.payload_ref) = 'object' "
    "AND jsonb_typeof(o.payload_ref->'notice_id') = 'string' "
    f"AND btrim(o.payload_ref->>'notice_id', E' \\t\\r\\n\\v\\f') ~* '{_UUID_REGEX}' "
    "THEN btrim(o.payload_ref->>'notice_id', E' \\t\\r\\n\\v\\f')::uuid END)"
)
def _arm_approved(conn, *, tenant_id: str, fictional_only: bool = False) -> int:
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

    **AND IT READS THE CARD (R-1, door 4482 A5).** An ordinary notice is
    armed only while its card is on the live span — never on the proof wait
    or a §5.9 terminal (`compose.py`'s `OFF_SPAN`, the set `record_approval`
    refuses by). `record_approval` was the only wall; this is the rail's
    own, for a second writer of `approved` or of the base.
    ponytail: `OFF_SPAN`, not the model's `active | reopened_for_correction`
    — the suite arms notices on `triaged` fixture cards (door 4471 W1's
    ceiling); take the model's set when the fixtures route their cards.
    """
    tx = conn.transaction() if fictional_only else nullcontext()
    with tx, conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
            "payload_ref, created_at) "
            "SELECT n.tenant_id, 'notice.dispatch', "
            "       jsonb_build_object('notice_id', n.notice_id::text), "
            # One statement has one `now()`, and every reader of the rail
            # breaks a tie of rank by `created_at`, then by a random id. A
            # microsecond a row, back from now, in the order of approval: an
            # instruction and its correction leave as a human approved them.
            "       now() - interval '1 microsecond' * row_number() OVER ("
            "         ORDER BY ap.approved_at DESC, n.notice_id DESC) "
            "FROM spine.notices n "
            "JOIN spine.cards c ON c.tenant_id = n.tenant_id "
            "  AND c.card_id = n.card_id "
            "JOIN spine.approvals ap ON ap.tenant_id = n.tenant_id "
            "  AND ap.approval_id = n.approval_id "
            "  AND ap.card_id = n.card_id "
            "  AND jsonb_typeof(ap.artifact) = 'object' "
            "  AND NOT (ap.artifact ? 'ride_back') "
            "LEFT JOIN spine.impact_snapshots s ON s.tenant_id = n.tenant_id "
            "  AND s.card_id = n.card_id "
            f"  AND s.snapshot_id = {_ARM_SNAPSHOT_UUID} "
            "WHERE n.tenant_id = %s AND c.tenant_id = %s "
            "  AND n.state = 'approved' "
            "  AND NOT n.harm_correction "
            "  AND n.correction_event_id IS NULL "
            "  AND ("
            "    (NOT (ap.artifact ? 'snapshot_id') AND s.snapshot_id IS NULL) "
            "    OR (s.snapshot_id IS NOT NULL AND NOT s.harm_correction)"
            "  ) "
            "  AND c.base <> ALL(%s) "
            "  AND NOT EXISTS (SELECT 1 FROM spine.outbox o "
            "                  WHERE o.tenant_id = n.tenant_id "
            "                    AND o.side_effect_type = 'notice.dispatch' "
            f"                    AND {_ARM_OUTBOX_NOTICE_UUID} = n.notice_id)",
            (tenant_id, tenant_id, sorted(OFF_SPAN)))
        armed = cur.rowcount
        if fictional_only:
            # #2299: lock `outbox -> tenants FOR SHARE` inside the arming tx
            # so a concurrent synthetic -> live cutover rolls back the INSERT.
            _require_fictional(cur, tenant_id=tenant_id, lock=True)
        return armed


def _pending_items(conn, *, tenant_id: str) -> list:
    """The rail's claimable notice dispatches, carrying each notice's priority
    flags `(outbox_id, harm_correction, safety_adjacent, urgency)` so
    `_partition_pending_tiers` never demotes a Tx-2 pending notice that was
    absent from Tx-1's `se_batch.scheduled` (#945).

    `side_effect_type = 'notice.dispatch'` is a FILTER, not a courtesy:
    §5.7's rail carries every external side effect, and `dispatch.py`
    refuses a non-notice item with a typed `EpochStale`. Handing this
    worker a `workorder.push` would make it report a refusal for an item
    it was never the right driver for.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT o.outbox_id, COALESCE(n.harm_correction, false), "
            "  COALESCE(n.safety_adjacent, false), n.urgency "
            "FROM spine.outbox o "
            "LEFT JOIN spine.notices n ON n.tenant_id = o.tenant_id "
            f"  AND n.notice_id = {_ARM_OUTBOX_NOTICE_UUID} "
            "WHERE o.tenant_id = %s "
            "AND o.state = 'pending' AND o.side_effect_type = 'notice.dispatch' "
            "ORDER BY COALESCE(n.harm_correction, false) DESC, "
            "  (COALESCE(n.safety_adjacent, false) "
            "   OR COALESCE(n.urgency, '') IN ('critical', 'urgent')) DESC, "
            "  COALESCE(n.safety_adjacent, false) DESC, "
            "  CASE n.urgency WHEN 'critical' THEN 0 "
            "    WHEN 'urgent' THEN 1 WHEN 'elevated' THEN 2 "
            "    WHEN 'routine' THEN 3 ELSE 4 END ASC, "
            "  o.created_at, o.outbox_id", (tenant_id,))
        out = []
        for row in cur.fetchall():
            if len(row) >= 4:
                out.append((str(row[0]), bool(row[1]), bool(row[2]), row[3]))
            else:
                out.append(str(row[0]))
        return out


def _budget_stopped(budget) -> bool:
    """True iff `budget` carries a stop signal that has fired (SIGTERM, F9)."""
    if budget is None:
        return False
    stopped_fn = getattr(budget, "stopped", None)
    return callable(stopped_fn) and bool(stopped_fn())


_PRIORITY_TIERS = frozenset({
    "harm_correction", "life_safety", "priority", "ordinary",
})


def _partition_pending_tiers(
    se_batch, pending_ids: list[str], *,
    pending_meta: dict[str, tuple[bool, bool, str | None]] | None = None,
) -> tuple[list[str], list[str], list[str]]:
    """Partition `pending_ids` into three unified priority tiers REGARDLESS of
    whether Serious-Event Mode is active (#945):
      - Tier 1 (`harm_correction = True`): Ruling 202 confessions, preserving
        FIFO order;
      - Tier 2 (`safety_adjacent = True` or `urgency in ('critical', 'urgent')`):
        life-safety notices ordered by `safety_adjacent DESC, urgency
        (critical=0, urgent=1, other=2) ASC`, FIFO tiebreak;
      - Tier 3 (`elevated` / `routine` / unclassified / orphan): ordinary
        notices ordered by `urgency (elevated=0, routine=1, other=2) ASC`,
        FIFO tiebreak.

    Falls back to `pending_meta` (loaded alongside `_pending_items` in Tx 2)
    whenever an outbox item is absent from Tx-1 `se_batch.scheduled`."""
    by_oid = {
        str(getattr(it, "outbox_id")).lower(): it
        for it in (getattr(se_batch, "scheduled", ()) or ())
        if getattr(it, "outbox_id", None) is not None
    }
    meta = pending_meta or {}
    tier1: list[tuple[int, str]] = []
    tier2: list[tuple[int, int, int, str]] = []
    tier3: list[tuple[int, int, str]] = []
    for idx, oid in enumerate(pending_ids):
        key = str(oid).lower()
        it = by_oid.get(key)
        if it is not None:
            is_hc = getattr(it, "harm_correction", False) is True
            is_sa = getattr(it, "safety_adjacent", False) is True
            urg = getattr(it, "urgency", None)
        elif key in meta:
            is_hc, is_sa, urg = meta[key]
        else:
            tier3.append((2, idx, oid))
            continue
        if is_hc:
            tier1.append((idx, oid))
        elif is_sa or urg in ("critical", "urgent"):
            urg_rank = 0 if urg == "critical" else (1 if urg == "urgent" else 2)
            tier2.append((0 if is_sa else 1, urg_rank, idx, oid))
        else:
            urg_rank = 0 if urg == "elevated" else (1 if urg == "routine" else 2)
            tier3.append((urg_rank, idx, oid))
    tier1.sort()
    tier2.sort()
    tier3.sort()
    return (
        [oid for _, oid in tier1],
        [oid for _, _, _, oid in tier2],
        [oid for _, _, oid in tier3],
    )


def _merge_released_entries(released: list, additions: list) -> None:
    """Merge Pass-2 release entries into `released` without duplicating any
    `notice_id` in `report['released']` (#945 [P1-1])."""
    by_notice = {
        entry["notice_id"].lower(): entry
        for entry in released
        if isinstance(entry, dict) and isinstance(entry.get("notice_id"), str)
    }
    for entry in additions:
        nid = (
            entry["notice_id"].lower()
            if isinstance(entry, dict) and isinstance(entry.get("notice_id"), str)
            else None
        )
        existing = by_notice.get(nid) if nid is not None else None
        if existing is None:
            released.append(entry)
            if nid is not None:
                by_notice[nid] = entry
            continue
        for k, v in entry.items():
            if k == "notice_id":
                continue
            if type(v) is int and type(existing.get(k, 0)) is int:
                existing[k] = existing.get(k, 0) + v
            elif k not in existing:
                existing[k] = v


def _dispatch(conn, *, tenant_id: str, adapter, claimant: str,
              email_adapter=None,
              send_clock: datetime | None = None, budget=None) -> dict:
    """Arm, drain, release. Every send rides the REAL fence — on BOTH
    wires (ruling 71): the email seam goes wherever the SMS seam goes.

    The pending set is read ONCE per beat and each item is attempted at
    most once, so an item the fence permanently refuses cannot spin inside
    a single beat (across beats it retries — the declared no-dead-letter
    gap, which is `dispatch.py`'s and not this worker's to invent a cure
    for).

    **THE RETURN'S AC-10 KEYS SAY WHAT IS THERE, NOT ONLY WHAT MOVED**
    (round 2, door 5074's A7): `resumed` appears when a stranded notice was
    resumed or refused; `swept` when a row stranded `sending` was called
    unknown; and `reconcile` whenever ANY of its counts is non-zero —
    including `waiting`, `exhausted` and `ended`, so a beat with an
    ambiguous row still inside its window, or one past its one resend,
    shows it on every beat until the row leaves. Each is absent otherwise.

    **ONE SEND CLOCK FOR ALL FIVE SEND PATHS.** `send_clock` is the
    instant the beat read for this organ; the send, the resume, the sweep,
    the reconcile and the release all compare and stamp with it. A direct
    caller that passes none gets `wall_clock()` once, here.
    """
    send_clock = send_clock or wall_clock()
    claimant = require_visible_single_line(claimant, field="claimant")
    adapters = {"sms": adapter, "email": email_adapter}
    fictional_only = _any_fictional_only(adapters)
    armed = 0
    dispatched, refused = [], []
    over_budget = 0
    unsendable: dict[str, str] = {}
    epoch_refused: set[str] = set()
    resumed: dict = {}
    swept: int | str = 0
    reconciled: dict = {}
    released: list = []

    def _enclosure_stop() -> dict:
        committed = (
            armed or dispatched or refused or over_budget or resumed
            or swept or (isinstance(reconciled, dict)
                         and any(reconciled.values()))
            or released or unsendable or epoch_refused
        )
        if not committed:
            return {"enclosure": "not_fictional"}
        partial_report = {
            "enclosure": "not_fictional",
            "armed": armed, "dispatched": dispatched, "refused": refused,
            "released": released,
            **({"over_budget": over_budget} if over_budget else {}),
            **({"resumed": resumed} if resumed else {}),
            **({"swept": swept} if swept else {}),
            **({"reconcile": reconciled}
               if isinstance(reconciled, dict) and any(reconciled.values())
               else {}),
        }
        if unsendable:
            raise _Partial(partial_report, (
                f"the wire refused {len(unsendable)} notice(s) whose words "
                "cannot be sent, recorded on each one's rows; every other "
                "notice was driven: " + "; ".join(
                    f"notice {nid!r} ({kind})"
                    for nid, kind in sorted(unsendable.items()))))
        return partial_report

    # **THE ENCLOSURE FIRST (#502 slice 2).** A wire that may carry only
    # fictional data, on a campus that is not synthetic: nothing is armed,
    # claimed, minted or moved, and the beat says why, in page delivery's
    # word. The send doors refuse the same way on their own
    # (`send._enclosure`); this answers for the whole organ at once.
    try:
        _enclosure(conn, tenant_id=tenant_id, adapters=adapters)
        armed = _arm_approved(conn, tenant_id=tenant_id,
                              fictional_only=fictional_only)
    except NotFictional:
        return _enclosure_stop()
    se_batch = prioritize_pending_dispatches(
        conn, tenant_id=tenant_id, now=send_clock)
    suppressed_dup_ids = {
        it.outbox_id.lower()
        for it in (getattr(se_batch, "suppressed_duplicates", ()) or ())
        if isinstance(it.outbox_id, str)
    }
    raw_pending = _pending_items(conn, tenant_id=tenant_id)
    pending_meta: dict[str, tuple[bool, bool, str | None]] = {}
    pending_raw_ids: list[str] = []
    for item in raw_pending:
        if isinstance(item, tuple):
            oid = str(item[0])
            pending_raw_ids.append(oid)
            if len(item) >= 4:
                pending_meta[oid.lower()] = (
                    bool(item[1]), bool(item[2]), item[3],
                )
        else:
            pending_raw_ids.append(str(item))
    if se_batch.mode_applied:
        scheduled_ids = [
            it.outbox_id for it in se_batch.scheduled
            if it.outbox_id is not None
        ]
        deferred_ids = {
            it.outbox_id.lower() for it in se_batch.deferred_ordinary
            if it.outbox_id is not None
        }
        scheduled_set = {oid.lower() for oid in scheduled_ids}
        # Keep any orphan/malformed pending outbox item behind scheduled rows
        # so the fence still refuses it honestly instead of hiding it, while
        # excluding deferred ordinary rows and suppressed duplicate outbox rows
        # (#3228, #3428).
        pending_ids = scheduled_ids + [
            oid for oid in pending_raw_ids
            if oid.lower() not in scheduled_set
            and oid.lower() not in deferred_ids
            and oid.lower() not in suppressed_dup_ids
        ]
    else:
        pending_ids = [
            oid for oid in pending_raw_ids
            if oid.lower() not in suppressed_dup_ids
        ]
    # #945: when the beat runs under a per-beat send budget, unify strict
    # priority tiers across normal mode AND Serious-Event Mode, running
    # `_resume_stranded` BEFORE `release_deferred` in each tier so crashed
    # `dispatching` notices resume and activate on the same beat instead of
    # stalling `>= 60s`:
    #   Tier 1 (`harm_correction = TRUE`): stranded -> queued -> pending
    #   Tier 2 (`safety_adjacent` or `critical`/`urgent`): stranded -> queued -> pending
    #   Tier 3 (`elevated` / `routine`): stranded -> queued -> pending
    pass1_notice_ids: set[str] = set()
    outbox_notice_ids: dict[str, str] = {
        str(it.outbox_id).lower(): str(it.notice_id).lower()
        for it in (getattr(se_batch, "scheduled", ()) or ())
        if getattr(it, "outbox_id", None) is not None
        and getattr(it, "notice_id", None) is not None
    }
    refused_outbox_ids: list[str] = []

    def _record_release_entries(entries: list) -> None:
        for entry in entries:
            if isinstance(entry, dict) and isinstance(entry.get("notice_id"), str):
                pass1_notice_ids.add(entry["notice_id"].lower())
                if "words_refused" in entry:
                    unsendable.setdefault(
                        entry["notice_id"], entry["words_refused"]
                    )
                elif "epoch_refused" in entry:
                    epoch_refused.add(entry["notice_id"])
        _merge_released_entries(released, entries)

    def _run_resume_pass(
        *, priority_tier: str | None = None,
        defer_lower_tiers: dict[str, list[str]] | None = None,
        preloaded_notice_ids: list[str] | None = None,
    ) -> bool:
        nonlocal resumed
        if _budget_stopped(budget):
            return False
        kw: dict = {}
        if priority_tier is not None:
            kw["priority_tier"] = priority_tier
        if budget is not None:
            kw["handled_notice_ids"] = pass1_notice_ids
        if defer_lower_tiers is not None:
            kw["defer_lower_tiers"] = defer_lower_tiers
        if preloaded_notice_ids is not None:
            kw["preloaded_notice_ids"] = preloaded_notice_ids
        try:
            got = _resume_stranded(
                conn, tenant_id=tenant_id, adapter=adapter,
                email_adapter=email_adapter, send_clock=send_clock,
                unsendable=unsendable, epoch_refused=epoch_refused,
                budget=budget, **kw,
            )
        except NotFictional:
            return True
        except Exception as exc:  # noqa: BLE001 — the resume, never the release
            if _is_fatal_world(conn, exc):
                raise
            resumed["error"] = f"{type(exc).__name__}: {exc}"
            return False
        if isinstance(got, dict) and any(got.values()):
            resumed["resumed"] = (
                resumed.get("resumed", 0) + got.get("resumed", 0)
            )
            resumed["refused"] = (
                resumed.get("refused", 0) + got.get("refused", 0)
            )
        return False

    def _run_release_pass(*, priority_tier: str | None = None,
                          exclude: set[str] | None = None) -> bool:
        if _budget_stopped(budget):
            return False
        kw: dict = {}
        if priority_tier is not None:
            kw["priority_tier"] = priority_tier
        if exclude:
            kw["exclude_notice_ids"] = exclude
        try:
            entries = release_deferred(
                conn, tenant_id=tenant_id, adapter=adapter,
                email_adapter=email_adapter, send_clock=send_clock,
                budget=budget, **kw,
            )
        except NotFictional:
            return True
        _record_release_entries(entries)
        return False

    def _drive_pending_batch(batch_ids: list[str]) -> tuple[bool, set[str]]:
        nonlocal over_budget
        driven_nids: set[str] = set()
        for outbox_id in batch_ids:
            # THE BUDGET (#502): an item not begun once the beat's budget is
            # spent stays `pending`, and the next beat's fence re-validates it.
            if budget is not None and budget.spent():
                over_budget += 1
                continue
            try:
                out = run_send(conn, tenant_id=tenant_id, outbox_id=outbox_id,
                               claimant=claimant, adapter=adapter,
                               email_adapter=email_adapter,
                               send_clock=send_clock, budget=budget)
            except NotFictional:
                return True, driven_nids
            except EpochStale as exc:
                # THE FENCE REFUSED — a freeze, a revocation, a lowered cap, a
                # lost claim. It is a refusal to send, never an ending: the
                # item is back on `pending` and the next beat re-validates it.
                refused.append({"outbox_id": outbox_id, "refused": str(exc)})
                refused_outbox_ids.append(outbox_id)
                continue
            except Exception as exc:  # noqa: BLE001 — one item, never the beat
                if _is_fatal_world(conn, exc):
                    raise
                refused.append({"outbox_id": outbox_id,
                                "error": f"{type(exc).__name__}: {exc}"})
                refused_outbox_ids.append(outbox_id)
                continue
            dispatched.append(out)
            if isinstance(out, dict) and isinstance(out.get("notice_id"), str):
                driven_nids.add(out["notice_id"].lower())
        return False, driven_nids

    released_early = False
    if budget is not None:
        tier1_pending, tier2_pending, tier3_pending = _partition_pending_tiers(
            se_batch, pending_ids, pending_meta=pending_meta,
        )
        # Scan stranded `dispatching` notices ONCE: resume Tier-1
        # (`harm_correction`) immediately and hold Tier-2 (`life_safety`) /
        # Tier-3 (`ordinary`) stranded notices for their own tiers so a lower-
        # tier stranded notice can NEVER invert ahead of higher-tier queued
        # rows (#945 Side-Kick R2 Finding 1).
        deferred_stranded: dict[str, list[str]] = {
            "life_safety": [], "ordinary": [],
        }
        if _run_resume_pass(defer_lower_tiers=deferred_stranded):
            return _enclosure_stop()
        has_interleaved = bool(
            tier1_pending
            or tier2_pending
            or deferred_stranded["life_safety"]
            or deferred_stranded["ordinary"]
        )
        if not has_interleaved:
            # No Tier-1/Tier-2 pending AND no Tier-2/Tier-3 stranded notices:
            # one `release_deferred` pass (already ordered Tier 1 -> Tier 2 ->
            # Tier 3) is strictly equivalent to the 3-tier loop with zero
            # priority inversion, ahead of `tier3_pending`.
            if _run_release_pass(exclude=pass1_notice_ids):
                return _enclosure_stop()
            if not _budget_stopped(budget):
                released_early = True
            if tier3_pending:
                cutover, tier3_nids = _drive_pending_batch(tier3_pending)
                if cutover:
                    return _enclosure_stop()
                pass1_notice_ids.update(tier3_nids)
        else:
            # Strict 3-tier execution (`harm_correction` -> `life_safety` ->
            # `ordinary`): stranded -> queued -> pending per tier.
            # Tier 1 (`harm_correction`): stranded already ran above.
            if _run_release_pass(priority_tier="harm_correction",
                                 exclude=pass1_notice_ids):
                return _enclosure_stop()
            if tier1_pending:
                cutover, tier1_nids = _drive_pending_batch(tier1_pending)
                if cutover:
                    return _enclosure_stop()
                pass1_notice_ids.update(tier1_nids)
            # Tier 2 (`life_safety`): deferred stranded -> queued -> pending.
            if deferred_stranded["life_safety"]:
                if _run_resume_pass(
                    priority_tier="life_safety",
                    preloaded_notice_ids=deferred_stranded["life_safety"],
                ):
                    return _enclosure_stop()
            if _run_release_pass(priority_tier="life_safety",
                                 exclude=pass1_notice_ids):
                return _enclosure_stop()
            if tier2_pending:
                cutover, tier2_nids = _drive_pending_batch(tier2_pending)
                if cutover:
                    return _enclosure_stop()
                pass1_notice_ids.update(tier2_nids)
            # Tier 3 (`ordinary`): deferred stranded -> queued -> pending.
            if deferred_stranded["ordinary"]:
                if _run_resume_pass(
                    priority_tier="ordinary",
                    preloaded_notice_ids=deferred_stranded["ordinary"],
                ):
                    return _enclosure_stop()
            if _run_release_pass(priority_tier="ordinary",
                                 exclude=pass1_notice_ids):
                return _enclosure_stop()
            if not _budget_stopped(budget):
                released_early = True
            if tier3_pending:
                cutover, tier3_nids = _drive_pending_batch(tier3_pending)
                if cutover:
                    return _enclosure_stop()
                pass1_notice_ids.update(tier3_nids)
    else:
        cutover, _ = _drive_pending_batch(pending_ids)
        if cutover:
            return _enclosure_stop()
        # THE STRANDED (AC-10 round 2, item 3: door 5074's A1, fork 2 settled by
        # the hand on PS-5's PROVISIONAL 60 s, `SEND_UNKNOWN_SECONDS`). When
        # `budget is None`, preserve the exact classic order (pending -> resume
        # -> mark_ambiguous -> reconcile -> release).
        if _run_resume_pass():
            return _enclosure_stop()
    if not _budget_stopped(budget):
        try:
            swept = mark_ambiguous(conn, tenant_id=tenant_id,
                                   older_than_seconds=SEND_UNKNOWN_SECONDS,
                                   send_clock=send_clock,
                                   fictional_only=fictional_only)
        except NotFictional:
            return _enclosure_stop()
        except Exception as exc:  # noqa: BLE001 — the sweep, never the release
            if _is_fatal_world(conn, exc):
                raise
            swept = f"{type(exc).__name__}: {exc}"
    # THE AMBIGUOUS ROWS (AC-10; §5.6/B-14), BEFORE THE RELEASE, so a row
    # the window sends back to `queued` is driven by the release below on
    # this same beat. In its own catch, like the asks: a reconcile that
    # raises must not stop the held rows' release.
    resent_notice_ids: set[str] = set()
    if not _budget_stopped(budget):
        try:
            if released_early:
                reconciled = reconcile_ambiguous(
                    conn, tenant_id=tenant_id, adapter=adapter,
                    email_adapter=email_adapter, now=send_clock,
                    resent_notice_ids=resent_notice_ids,
                )
            else:
                reconciled = reconcile_ambiguous(
                    conn, tenant_id=tenant_id, adapter=adapter,
                    email_adapter=email_adapter, now=send_clock,
                )
        except NotFictional:
            return _enclosure_stop()
        except Exception as exc:  # noqa: BLE001 — the reconcile, never the release
            if _is_fatal_world(conn, exc):
                raise
            reconciled = {"error": f"{type(exc).__name__}: {exc}"}
    # THE HELD ROWS. `release_deferred` re-verifies the epoch per notice
    # across the hold (Q-33) and refuses LOUDLY-IN-ITS-RETURN, so its own
    # per-notice isolation is the one that matters and this call needs no
    # loop of its own.
    # In this worker it is also the only door to a CASCADING notice's
    # email leg: `run_send` mints it held behind SMS, and this drives it
    # once due.
    if not _budget_stopped(budget):
        if not released_early:
            try:
                released = release_deferred(conn, tenant_id=tenant_id,
                                            adapter=adapter,
                                            email_adapter=email_adapter,
                                            send_clock=send_clock,
                                            budget=budget)
            except NotFictional:
                return _enclosure_stop()
        else:
            skip_refused = {nid.lower() for nid in (epoch_refused | set(unsendable))}
            need_resent = bool(
                isinstance(reconciled, dict) and reconciled.get("resent")
                and not (budget is not None and budget.spent())
            )
            need_post_pending_refused = bool(refused_outbox_ids)
            if need_resent or need_post_pending_refused:
                # #945 [P1-1] + #873: Pass 2 drives notices newly resent by
                # `reconcile_ambiguous` (while budget remains) AND notices whose
                # `run_send` raised after Pass 1 (e.g., a newly minted refused-seal
                # notice whose `words_refused` must be recorded and alarmed on
                # Beat 1, with any DB error on the refusal write propagating),
                # never re-visiting Pass-1 epoch-refused or unsendable notices
                # so `delivery.release_refused` seals and `report["released"]`
                # entries are never duplicated.
                exact_targets: set[str] | None = set()
                if need_resent:
                    if resent_notice_ids:
                        exact_targets.update(
                            {nid.lower() for nid in resent_notice_ids} - skip_refused
                        )
                    else:
                        exact_targets = None
                if need_post_pending_refused and exact_targets is not None:
                    for oid in refused_outbox_ids:
                        nid = outbox_notice_ids.get(oid.lower())
                        if nid is None:
                            exact_targets = None
                            break
                        if nid not in skip_refused and nid not in pass1_notice_ids:
                            exact_targets.add(nid)
                if exact_targets is not None:
                    if exact_targets:
                        try:
                            more_released = release_deferred(
                                conn, tenant_id=tenant_id, adapter=adapter,
                                email_adapter=email_adapter, send_clock=send_clock,
                                budget=budget, only_notice_ids=exact_targets,
                            )
                        except NotFictional:
                            return _enclosure_stop()
                        _record_release_entries(more_released)
                else:
                    resent_lower = (
                        {nid.lower() for nid in resent_notice_ids}
                        if need_resent
                        else set()
                    )
                    exclude_pass2 = (pass1_notice_ids - resent_lower) | skip_refused
                    try:
                        more_released = release_deferred(
                            conn, tenant_id=tenant_id, adapter=adapter,
                            email_adapter=email_adapter, send_clock=send_clock,
                            budget=budget,
                            **({"exclude_notice_ids": exclude_pass2}
                               if exclude_pass2 else {}),
                        )
                    except NotFictional:
                        return _enclosure_stop()
                    _record_release_entries(more_released)
    # THE RIDE-BACK ASK'S SEND (2026-09-30; plan v3 §1.5c), after the
    # notices and in its own catch: at most `RATIFIED_PER_BEAT` approved
    # asks, each isolated, reported under `ride_back` only when non-zero.
    asks: dict = {}
    if not _budget_stopped(budget):
        try:
            asks = ride_back.send_due(conn, tenant_id=tenant_id,
                                      adapter=adapter, claimant=claimant,
                                      limit=RATIFIED_PER_BEAT, budget=budget)
        except Exception as exc:  # noqa: BLE001 — the asks, never the notices
            if _is_fatal_world(conn, exc):
                raise
            asks = {"errors": [{"code": "send", "error": type(exc).__name__}]}
    report = {"armed": armed, "dispatched": dispatched, "refused": refused,
              "released": released, **({"ride_back": asks} if asks else {}),
              **({"over_budget": over_budget} if over_budget else {}),
              **({"resumed": resumed} if resumed else {}),
              **({"swept": swept} if swept else {}),
              **({"reconcile": reconciled} if any(reconciled.values())
                 else {}),
              **({"serious_event_mode": {
                  "mode_id": se_batch.serious_event_mode_id,
                  "deferred_ordinary": len(se_batch.deferred_ordinary),
              }} if se_batch.mode_applied else {})}
    # **THE ALARM STAYS (#873, decision 4).** A notice whose words cannot be
    # sent no longer stops the release or the resume, so it no longer raises
    # out of this organ; but it was the beat's only alarm for the people it
    # was approved for, so this organ still reports it as its error, on
    # every beat it meets one, AFTER all its work is done: `_Partial` keeps
    # the whole report beside the sentence. The sentence names each notice
    # and the refusal's kind, never a person.
    for entry in released:
        if "words_refused" in entry:
            unsendable.setdefault(entry["notice_id"], entry["words_refused"])
        elif "epoch_refused" in entry:
            epoch_refused.add(entry["notice_id"])
    # #898 round one, finding 1: both loops ask the epoch FIRST, so a notice
    # whose epoch is stale (its own expiry passed, a freeze, a revocation, a
    # cap) is never asked about its words there, and its alarm fell silent.
    # So each epoch-refused notice is asked the words question here, WRITING
    # NOTHING (the record stays the epoch arm's, unchanged, #890), and named
    # by its kind if its words are refused. Outside every catch: a database
    # error here is this organ's error, never a "sendable" answer. A beat
    # with no epoch refusal asks nothing.
    for notice_id in sorted(epoch_refused - set(unsendable)):
        try:
            check_sendable(conn, tenant_id=tenant_id, notice_id=notice_id)
        except Unsendable as refused:
            unsendable[notice_id] = refused.kind
    if unsendable:
        raise _Partial(report, (
            f"the wire refused {len(unsendable)} notice(s) whose words "
            "cannot be sent, recorded on each one's rows; every other "
            "notice was driven: " + "; ".join(
                f"notice {nid!r} ({kind})"
                for nid, kind in sorted(unsendable.items()))))
    return report


def _resume_stranded(conn, *, tenant_id: str, adapter,
                     email_adapter=None, send_clock: datetime,
                     unsendable: dict | None = None,
                     epoch_refused: set | None = None, budget=None,
                     priority_tier: str | None = None,
                     handled_notice_ids: set[str] | None = None,
                     defer_lower_tiers: dict[str, list[str]] | None = None,
                     preloaded_notice_ids: list[str] | None = None) -> dict:
    """`resume_send` for every `dispatching` notice none of whose rows has
    moved for `SEND_UNKNOWN_SECONDS` — the notice a dead worker left mid
    fan-out, which `release_deferred` drives row by row but never
    activates. Returns `{resumed, refused}` counts, empty when nothing
    was stranded. A notice another worker activated or moved first is
    skipped (`ValueError` from `resume_send`'s own state check), and an
    `EpochStale` — an epoch refusal (Q-33), or a row lost to a concurrent
    driver that is finishing the notice itself — is counted `refused` and
    met again on the next beat, as the release's own refusals are.

    ponytail: "none of its rows moved for 60 s" is how a dead worker is
    told from a live one; a live `run_send` whose every row waits longer
    than that on one provider call is taken for dead, which is
    `mark_ambiguous`'s own operational floor one clock over (PS-5).

    "Moved for" is measured on `send_clock`, the beat's send clock, which
    the resume it starts runs on too."""
    if priority_tier is not None and (
        type(priority_tier) is not str
        or priority_tier not in _PRIORITY_TIERS
    ):
        raise ValueError(
            f"unknown priority_tier {priority_tier!r}; expected one of "
            f"{sorted(_PRIORITY_TIERS)} or None"
        )
    if preloaded_notice_ids is not None:
        stranded = [str(n) for n in preloaded_notice_ids]
    else:
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            if defer_lower_tiers is not None and priority_tier is None:
                cur.execute(
                    "SELECT n.notice_id, "
                    "  CASE WHEN COALESCE(n.harm_correction, false) "
                    "    THEN 'harm_correction' "
                    "    WHEN COALESCE(n.safety_adjacent, false) "
                    "      OR COALESCE(n.urgency, '') IN ('critical', 'urgent') "
                    "    THEN 'life_safety' ELSE 'ordinary' END "
                    "FROM spine.notices n "
                    "WHERE n.tenant_id = %s AND n.state = 'dispatching' "
                    "AND NOT EXISTS (SELECT 1 FROM spine.delivery_projections d "
                    "  WHERE d.tenant_id = n.tenant_id AND d.notice_id = n.notice_id "
                    "  AND d.updated_at >= %s - make_interval(secs => %s)) "
                    "ORDER BY COALESCE(n.harm_correction, false) DESC, "
                    "  (COALESCE(n.safety_adjacent, false) "
                    "   OR COALESCE(n.urgency, '') IN ('critical', 'urgent')) DESC, "
                    "  COALESCE(n.safety_adjacent, false) DESC, "
                    "  CASE n.urgency WHEN 'critical' THEN 0 "
                    "    WHEN 'urgent' THEN 1 WHEN 'elevated' THEN 2 "
                    "    WHEN 'routine' THEN 3 ELSE 4 END ASC, n.notice_id",
                    (tenant_id, send_clock, SEND_UNKNOWN_SECONDS))
            elif priority_tier == "harm_correction":
                cur.execute(
                    "SELECT n.notice_id FROM spine.notices n "
                    "WHERE n.tenant_id = %s AND n.state = 'dispatching' "
                    "AND n.harm_correction IS TRUE "
                    "AND NOT EXISTS (SELECT 1 FROM spine.delivery_projections d "
                    "  WHERE d.tenant_id = n.tenant_id AND d.notice_id = n.notice_id "
                    "  AND d.updated_at >= %s - make_interval(secs => %s)) "
                    "ORDER BY COALESCE(n.harm_correction, false) DESC, "
                    "  (COALESCE(n.safety_adjacent, false) "
                    "   OR COALESCE(n.urgency, '') IN ('critical', 'urgent')) DESC, "
                    "  COALESCE(n.safety_adjacent, false) DESC, "
                    "  CASE n.urgency WHEN 'critical' THEN 0 "
                    "    WHEN 'urgent' THEN 1 WHEN 'elevated' THEN 2 "
                    "    WHEN 'routine' THEN 3 ELSE 4 END ASC, n.notice_id",
                    (tenant_id, send_clock, SEND_UNKNOWN_SECONDS))
            elif priority_tier == "life_safety":
                cur.execute(
                    "SELECT n.notice_id FROM spine.notices n "
                    "WHERE n.tenant_id = %s AND n.state = 'dispatching' "
                    "AND NOT COALESCE(n.harm_correction, false) "
                    "AND (n.safety_adjacent IS TRUE OR COALESCE(n.urgency, '') IN ('critical', 'urgent')) "
                    "AND NOT EXISTS (SELECT 1 FROM spine.delivery_projections d "
                    "  WHERE d.tenant_id = n.tenant_id AND d.notice_id = n.notice_id "
                    "  AND d.updated_at >= %s - make_interval(secs => %s)) "
                    "ORDER BY COALESCE(n.harm_correction, false) DESC, "
                    "  (COALESCE(n.safety_adjacent, false) "
                    "   OR COALESCE(n.urgency, '') IN ('critical', 'urgent')) DESC, "
                    "  COALESCE(n.safety_adjacent, false) DESC, "
                    "  CASE n.urgency WHEN 'critical' THEN 0 "
                    "    WHEN 'urgent' THEN 1 WHEN 'elevated' THEN 2 "
                    "    WHEN 'routine' THEN 3 ELSE 4 END ASC, n.notice_id",
                    (tenant_id, send_clock, SEND_UNKNOWN_SECONDS))
            elif priority_tier == "priority":
                cur.execute(
                    "SELECT n.notice_id FROM spine.notices n "
                    "WHERE n.tenant_id = %s AND n.state = 'dispatching' "
                    "AND (n.harm_correction IS TRUE OR n.safety_adjacent IS TRUE "
                    "     OR COALESCE(n.urgency, '') IN ('critical', 'urgent')) "
                    "AND NOT EXISTS (SELECT 1 FROM spine.delivery_projections d "
                    "  WHERE d.tenant_id = n.tenant_id AND d.notice_id = n.notice_id "
                    "  AND d.updated_at >= %s - make_interval(secs => %s)) "
                    "ORDER BY COALESCE(n.harm_correction, false) DESC, "
                    "  (COALESCE(n.safety_adjacent, false) "
                    "   OR COALESCE(n.urgency, '') IN ('critical', 'urgent')) DESC, "
                    "  COALESCE(n.safety_adjacent, false) DESC, "
                    "  CASE n.urgency WHEN 'critical' THEN 0 "
                    "    WHEN 'urgent' THEN 1 WHEN 'elevated' THEN 2 "
                    "    WHEN 'routine' THEN 3 ELSE 4 END ASC, n.notice_id",
                    (tenant_id, send_clock, SEND_UNKNOWN_SECONDS))
            elif priority_tier == "ordinary":
                cur.execute(
                    "SELECT n.notice_id FROM spine.notices n "
                    "WHERE n.tenant_id = %s AND n.state = 'dispatching' "
                    "AND NOT COALESCE(n.harm_correction, false) "
                    "AND NOT COALESCE(n.safety_adjacent, false) "
                    "AND COALESCE(n.urgency, '') NOT IN ('critical', 'urgent') "
                    "AND NOT EXISTS (SELECT 1 FROM spine.delivery_projections d "
                    "  WHERE d.tenant_id = n.tenant_id AND d.notice_id = n.notice_id "
                    "  AND d.updated_at >= %s - make_interval(secs => %s)) "
                    "ORDER BY COALESCE(n.harm_correction, false) DESC, "
                    "  (COALESCE(n.safety_adjacent, false) "
                    "   OR COALESCE(n.urgency, '') IN ('critical', 'urgent')) DESC, "
                    "  COALESCE(n.safety_adjacent, false) DESC, "
                    "  CASE n.urgency WHEN 'critical' THEN 0 "
                    "    WHEN 'urgent' THEN 1 WHEN 'elevated' THEN 2 "
                    "    WHEN 'routine' THEN 3 ELSE 4 END ASC, n.notice_id",
                    (tenant_id, send_clock, SEND_UNKNOWN_SECONDS))
            else:
                cur.execute(
                    "SELECT n.notice_id FROM spine.notices n "
                    "WHERE n.tenant_id = %s AND n.state = 'dispatching' "
                    "AND NOT EXISTS (SELECT 1 FROM spine.delivery_projections d "
                    "  WHERE d.tenant_id = n.tenant_id AND d.notice_id = n.notice_id "
                    "  AND d.updated_at >= %s - make_interval(secs => %s)) "
                    "ORDER BY COALESCE(n.harm_correction, false) DESC, "
                    "  (COALESCE(n.safety_adjacent, false) "
                    "   OR COALESCE(n.urgency, '') IN ('critical', 'urgent')) DESC, "
                    "  COALESCE(n.safety_adjacent, false) DESC, "
                    "  CASE n.urgency WHEN 'critical' THEN 0 "
                    "    WHEN 'urgent' THEN 1 WHEN 'elevated' THEN 2 "
                    "    WHEN 'routine' THEN 3 ELSE 4 END ASC, n.notice_id",
                    (tenant_id, send_clock, SEND_UNKNOWN_SECONDS))
            raw_rows = cur.fetchall()
        stranded = []
        for row in raw_rows:
            nid = str(row[0])
            tier = row[1] if len(row) >= 2 else None
            if defer_lower_tiers is not None and tier in defer_lower_tiers:
                defer_lower_tiers[tier].append(nid)
            else:
                stranded.append(nid)
    fictional_only = _any_fictional_only(
        {"sms": adapter, "email": email_adapter})
    out = {"resumed": 0, "refused": 0}
    for notice_id in stranded:
        if _budget_stopped(budget):
            break
        # #873: THE RELEASE'S ORDER — the epoch first, then the words. An
        # epoch refusal counts `refused` and writes nothing, as it did inside
        # `resume_send`; a notice whose words waiting never cures is recorded
        # once on its rows (the release's own recorder), counted `refused`,
        # named in `unsendable` for the organ's alarm, and passed: it no
        # longer raises out of this loop. Caught by TYPE: a database error
        # is no refusal.
        try:
            verify_hold_epoch(
                conn, tenant_id=tenant_id, notice_id=notice_id,
                stamp_thaw=False,
                **({"fictional_only": True} if fictional_only else {}))
            check_sendable(conn, tenant_id=tenant_id, notice_id=notice_id)
        except EpochStale:
            out["refused"] += 1
            # named for the organ, which asks its words, writing nothing
            # (#898 round one, finding 1)
            if epoch_refused is not None:
                epoch_refused.add(notice_id)
            continue
        except Unsendable as refused:
            record_unsendable(conn, tenant_id=tenant_id,
                              notice_id=notice_id, refused=refused,
                              fictional_only=fictional_only)
            if unsendable is not None:
                unsendable.setdefault(notice_id, refused.kind)
            out["refused"] += 1
            continue
        try:
            resume_send(conn, tenant_id=tenant_id, notice_id=notice_id,
                        adapter=adapter, email_adapter=email_adapter,
                        send_clock=send_clock, budget=budget)
        except EpochStale:
            out["refused"] += 1
            continue
        except ValueError as exc:
            if "resume_send is for a stranded 'dispatching'" in str(exc):
                continue  # another worker finished it first
            raise
        if handled_notice_ids is not None:
            handled_notice_ids.add(notice_id.lower())
        out["resumed"] += 1
    return out if any(out.values()) else {}


# ── organ 6: the ratified card ───────────────────────────────────────────
#: The same courtesy bound organ 1 uses, and for the same reason: a beat
#: that routed an unbounded backlog would starve every organ after it.
RATIFIED_PER_BEAT = 10

#: THE RETURN THAT DISOWNS (J-1.outsider, ruling 117): the word
#: `reopen_verdict_error` seals, asked of the model's REFINEMENT. It is also
#: `reterminalize`'s word, and on a `triaged` card that changes nothing: no
#: other act returns a card to `triaged`, so a return newer than a
#: ratification on a `triaged` card is always the verdict error's.
_REENTRY = _literal("reopen_verdict_error")

#: DOES CARD `c` CARRY A LIVE RATIFICATION — one spelling, asked by the window
#: and the backlog count in `_route_ratified` and by `_ratified_claims`, so the
#: three cannot answer one card two ways (the RATIFICATION_LITERALS lesson).
#: Live: a ratification with no return sealed AFTER it (the seal the verdict
#: error leaves, which disowns every ratification before it), and no return
#: STAGED and not yet folded (an unfolded row is newer than every sealed one:
#: `seq` is assigned at the fold). Parameters: `_LIVE_PARAMS`.
#: ponytail: a return the fold QUARANTINES is marked folded and never sealed,
#: so it would disown nothing; the fold quarantines no row `commit_action`
#: stages today — read `spine.staging_quarantine` here the day one does.
_LIVE_RATIFICATION = (
    "EXISTS (SELECT 1 FROM spine.events e WHERE e.tenant_id = c.tenant_id "
    "AND e.card_id = c.card_id AND e.literal = ANY(%s) AND NOT EXISTS "
    "(SELECT 1 FROM spine.events r WHERE r.tenant_id = c.tenant_id "
    "AND r.card_id = c.card_id AND r.literal = %s AND r.seq > e.seq)) "
    "AND NOT EXISTS (SELECT 1 FROM spine.event_staging s "
    "WHERE s.tenant_id = c.tenant_id AND s.card_id = c.card_id "
    "AND s.literal = %s AND NOT s.folded)")
_LIVE_PARAMS = (list(RATIFICATION_LITERALS), _REENTRY, _REENTRY)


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
    ~~The OTHER hazard, named rather than guarded and unchanged by that
    ruling: `reopen_verdict_error` returns a card to `triaged` still
    carrying the ratification that preceded the error, so this read would
    hand routing a claim a human has since disowned. It has no performer
    today; the day one is wired, that act owes a fresh ratification.~~ —
    **THE DAY CAME (J-1.outsider, ruling 117): the terminal organ performs
    the act, and the fresh ratification is owed by THIS read.** Newest
    still wins, and only a LIVE ratification is read (`_LIVE_RATIFICATION`:
    none when a return is sealed after it, or staged and not yet folded),
    so a card back in triage waits, counted `unclaimed`, until a named
    human ratifies it afresh — `claim.reratified`, pointing at the one it
    supersedes. The choice between a seal that supersedes and a read that
    refuses was the read's: the return's seal already exists and every
    read of the chain honours seal order, where a machine-made
    supersession would be a ratification no human made.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT e.payload FROM spine.cards c JOIN spine.events e "
            "ON e.tenant_id = c.tenant_id AND e.card_id = c.card_id "
            "WHERE c.tenant_id = %s AND c.card_id = %s "
            "AND e.literal = ANY(%s) AND " + _LIVE_RATIFICATION
            + " ORDER BY e.seq DESC LIMIT 1",
            (tenant_id, card_id, list(RATIFICATION_LITERALS), *_LIVE_PARAMS))
        row = cur.fetchone()
    return row[0] if row else None


def _route_ratified(conn, *, tenant_id: str, window_at, now) -> dict:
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
    with conn.cursor() as cur:
        cur.execute(
            # **ONLY CARDS THAT CARRY A RATIFICATION ENTER THE WINDOW.**
            # The first cut selected every `triaged` card and counted the
            # rest `unclaimed` — leaving them to occupy the ten slots
            # FOREVER, because nothing in this organ moves them: ten
            # unratified cards and no ratified card is ever routed again.
            # Organ 1 has no such shape (`_understand` always moves a card
            # off `received`), and a door caught the difference. The
            # EXISTS is what makes this window self-clearing.
            # BOTH ratification words, from the one asked constant the
            # writer seals with (`triage/ratify.py`): "does this card
            # carry a ratification" must mean the same thing in all three
            # places that ask it, or a supersession would answer one and
            # not the next. **And a LIVE one (J-1.outsider):** a card
            # back in triage whose ratification its return disowned would
            # otherwise sit in the window unrouted, the starvation above.
            "SELECT c.card_id FROM spine.cards c WHERE c.tenant_id = %s "
            "AND c.base = 'triaged' AND " + _LIVE_RATIFICATION
            # OLDEST FIRST, by the card's own clock, with `card_id` as the
            # deterministic tiebreaker when two cards share `created_at`
            # (matching sibling card-queue queries, #3151).
            + " ORDER BY c.created_at, c.card_id LIMIT %s",
            (tenant_id, *_LIVE_PARAMS, RATIFIED_PER_BEAT))
        cards = [str(r[0]) for r in cur.fetchall()]
        # COUNTED, NEVER WORKED: a `triaged` card with no ratification is
        # the machine path's own momentary state, or one whose routing
        # raised. Reported so a standing backlog is visible in the beat log
        # instead of silent — and never guessed at.
        cur.execute(
            "SELECT count(*) FROM spine.cards c WHERE c.tenant_id = %s "
            "AND c.base = 'triaged' AND NOT (" + _LIVE_RATIFICATION + ")",
            (tenant_id, *_LIVE_PARAMS))
        unclaimed = int(cur.fetchone()[0])
    routed = drafted = 0
    failures: list[dict] = []
    for card_id in cards:
        try:
            claims = _ratified_claims(conn, tenant_id=tenant_id,
                                      card_id=card_id)
            if claims is None:  # raced away between the two reads
                continue
            intake_distress = _card_intake_distress(conn, tenant_id, card_id)
            effective_urgency = (
                "critical" if intake_distress else claims["urgency"]
            )
            effective_safety_adjacent = (
                True if intake_distress else bool(claims.get("safety_adjacent"))
            )
            def _mark_distress() -> None:
                nonlocal intake_distress
                intake_distress = True

            outcome = route_card(
                conn, tenant_id=tenant_id, card_id=card_id,
                issue_class=claims["issue_class"],
                entities=list(claims["entities"]),
                urgency=effective_urgency,
                calendar_window=window_at(now), now=now,
                on_distress=_mark_distress)
            routed += 1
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
                continue
            # Sticky distress from route_card's FOR UPDATE lock + re-check
            # before drafting in case an overlay or tripwire report landed
            # between routing and drafting (#2471).
            if (intake_distress
                    or _card_intake_distress(conn, tenant_id, card_id)):
                effective_urgency = "critical"
                effective_safety_adjacent = True
            # The class the human ratified must reach the notice — the same
            # seam `_understand` drops a card's work on if it forgets it
            # (`safety_adjacent` is what overrides a ROUTINE opt-out to
            # reach someone in danger, so losing it silently un-reaches
            # exactly the person the carve-out exists for).
            out = _draft_once(
                conn, tenant_id=tenant_id, card_id=card_id,
                entities=list(claims["entities"]),
                owner_ref=outcome.owner_ref, now=now,
                urgency=effective_urgency,
                safety_adjacent=effective_safety_adjacent)
            drafted += 1 if out["notice_id"] else 0
        except Exception as exc:  # noqa: BLE001 — one card, never the campus
            if _is_fatal_world(conn, exc):
                raise
            # IDS AND COUNTS IN A LOG, NEVER THE PEOPLE (C3-4).
            failures.append({"card_id": card_id,
                             "error": f"{type(exc).__name__}: {exc}"})
    return {"routed": routed, "drafted": drafted, "unclaimed": unclaimed,
            "failures": failures}


# ── the draft a routed card is still owed ────────────────────────────────
#: How long a card rests after its second assessment without a draft; twice as
#: long after each further one, up to 16 minutes, and after two hours up to 64.
#: An assessment is sealed for good. A card for whose notice there are no words
#: gets no second one (`_draft_again`); a card that fails in any other way gets
#: one at every try: at most 33 on the first day, 23 on each later one.
OWED_DRAFT_REST_S = 60
#: A try that ends the worker, or the beat, before the snapshot leaves no trace
#: on the record. So a card is tried only when this process has gone on
#: undisturbed for half as long as the card is routed, or this long: a card
#: that ends the worker does so every ten minutes at worst, not at every beat.
OWED_DRAFT_PROOF_S = 600
_undisturbed_since = time.monotonic()
#: How long the late try waits for a lock that somebody takes in the middle of
#: it: as long as the living audience and the governed handoff do. A request
#: can stay open on one card for hours, and the pass serves the whole campus.
OWED_DRAFT_LOCK_WAIT = "250ms"

#: THE QUESTION: which cards did the machine route, and no draft followed? `n`
#: counts the snapshots since that routing: the tries the record knows. The
#: order is by chance so that neither ten cards that fail for ever nor one that
#: ends the worker can stand in front of the others at every pass.
_OWED_DRAFTS = (
    "SELECT c.card_id::text, r.payload FROM (SELECT tenant_id, card_id, resolve, "
    "protect FROM spine.cards WHERE tenant_id = %(tenant)s AND base = 'active' "
    "AND protect IN ('impact_assessing', 'guiding') "
    "AND (%(card)s::uuid IS NULL OR card_id = %(card)s::uuid)) c "
    + _NEWEST_ROUTING +
    "CROSS JOIN LATERAL (SELECT count(*) AS tries, max(s.created_at) AS last, "
    "(array_agg(s.payload->>'recipient_count' "
    "ORDER BY s.staging_seq DESC))[1] AS found "
    "FROM spine.event_staging s WHERE s.tenant_id = c.tenant_id "
    "AND s.card_id = c.card_id AND s.literal = 'impact.assessed' "
    "AND s.staging_seq > r.staging_seq) n "
    # a card a person placed by hand (`override`) gets no draft yet: #2156
    "WHERE r.payload #>> '{_actor,type}' = 'system_job' "
    "AND NOT " + _DRAFTED_SINCE + " "
    # its audience was seated, and at the newest look nobody of it was left:
    # recorded, as on a first look, and a person can discharge it
    "AND (c.protect <> 'guiding' OR n.found IS DISTINCT FROM '0') "
    # a person discharged this audience, so no draft could be approved for it;
    # or the repair is confirmed and a person can discharge it. Without a slot
    # there is nothing to discharge, and only a draft lets the card end.
    "AND NOT EXISTS (SELECT 1 FROM spine.audiences a "
    "WHERE a.tenant_id = c.tenant_id AND a.card_id = c.card_id "
    "AND a.audience_idx = 0 AND (a.status = 'discharged' "
    "OR a.status = 'unserved' AND c.resolve = 'verified_resolved')) "
    "AND %(lived)s >= LEAST(%(proof)s, "
    "extract(epoch FROM now() - r.created_at) / 2) "
    "AND (n.tries < 2 OR now() - n.last >= make_interval(secs => "
    "%(rest)s * 2 ^ LEAST(n.tries - 2, "
    "CASE WHEN n.tries > 12 THEN 6 ELSE 4 END))) "
    "ORDER BY random() LIMIT %(limit)s")


def _owed_drafts(conn, *, tenant_id: str, card_id: str | None = None) -> list:
    """`(card_id, the routing's payload)` of up to ten cards owed a draft; with
    `card_id`, that card alone. Bounded in time: a question asked at every beat
    may fail, never hang."""
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT set_config('statement_timeout', '5s', true)")
        cur.execute(_OWED_DRAFTS, {
            "tenant": tenant_id, "card": card_id,
            "lived": time.monotonic() - _undisturbed_since,
            "proof": OWED_DRAFT_PROOF_S, "rest": OWED_DRAFT_REST_S,
            "limit": CARDS_PER_BEAT})
        return cur.fetchall()


#: What the record said of a card's claims, and how many acts of a person the
#: card had by then, and how many of them were folded. Emptied at a thousand.
_claims_told: dict = {}


def _claims_again(conn, *, tenant_id: str, card_id: str) -> dict:
    """What `_ratified_claims` answers, in the words a draft needs, asked once
    for each state of the card. No index finds a sealed event by its card, so
    that question walks the whole record, and the late try comes back to a card
    at every pass while somebody holds it or no sentence fits it.

    The answer changes only when an act is added to this card or folded: a
    staged row is kept as it was written, and folded once (0131). The staged
    copy has an index by card, so the acts are counted there at every pass, and
    the record is asked again when the count has moved. The class itself always
    comes from the record."""
    with conn.cursor() as cur:
        cur.execute("SELECT count(*), count(*) FILTER (WHERE folded) "
                    "FROM spine.event_staging WHERE tenant_id = %s "
                    "AND card_id = %s AND literal = ANY(%s)",
                    (tenant_id, card_id, [*RATIFICATION_LITERALS, _REENTRY]))
        acts = cur.fetchone()
    told = _claims_told.get((tenant_id, card_id))
    if told is None or told[0] != acts:
        said = _ratified_claims(
            conn, tenant_id=tenant_id, card_id=card_id) or {}
        if len(_claims_told) >= 1000:
            _claims_told.clear()
        told = _claims_told[tenant_id, card_id] = acts, {
            word: said.get(word) for word in (
                "entities", "urgency", "safety_adjacent")}
    return told[1]


def _lost_draft(conn, *, tenant_id: str, card_id: str, routing: dict) -> dict:
    """What the first try drafted from, read back from the record: the owner
    and the places the routing sealed; the class from the ratification when a
    person's claims were routed (no model run named), else from U4's answer.
    Distress at the routing raises it, as in both organs; distress since then
    `assess_and_draft` asks about itself. A class nobody can read is `None`:
    the approver sees the unclassified sentence, and such a notice is never
    held for quiet hours (0075)."""
    if routing.get("issue_class_run") is None:
        said = _claims_again(conn, tenant_id=tenant_id, card_id=card_id)
    else:
        with conn.cursor() as cur:
            cur.execute("SELECT output FROM spine.ai_runs WHERE tenant_id = %s "
                        "AND card_id = %s AND step = 'u4' "
                        "ORDER BY created_at DESC, run_id DESC LIMIT 1",
                        (tenant_id, card_id))
            row = cur.fetchone()
        said = row[0] if row else None
    said = said if isinstance(said, dict) else {}
    distress = routing.get("intake_distress") is True
    urgency = said.get("urgency")
    return {
        "entities": list(said.get("entities") or (
            *routing["reached"], *routing["unknown_entities"])),
        "owner_ref": routing["owner_ref"],
        "urgency": ("critical" if distress else
                    urgency if urgency in URGENCY_CLASSES else None),
        "safety_adjacent": distress or said.get("safety_adjacent") is True}


def _draft_again(conn, *, tenant_id: str, card_id: str, entities: list,
                 urgency: str | None, **how) -> dict:
    """`assess_and_draft` for a card that lost its draft. A card at `guiding`
    got as far as its seat, so it was the notice that failed: ask first, by
    reading alone, whether there are words for it, and raise if there are none.
    Only then is the card assessed again, so nothing is sealed in vain, and the
    draft is for those who are there now, not for those of the first try."""
    with conn.cursor() as cur:
        # Asked as strictly as the draft will lock the card, and without
        # waiting: a card that somebody holds ends its try here, before an
        # assessment is sealed for good. The row is let go at once (autocommit).
        cur.execute("SELECT protect FROM spine.cards WHERE tenant_id = %s "
                    "AND card_id = %s FOR NO KEY UPDATE NOWAIT",
                    (tenant_id, card_id))
        seated = cur.fetchone() == ("guiding",)
    if seated:
        distress = _card_intake_distress(conn, tenant_id, card_id)
        select_and_fill(conn, tenant_id=tenant_id, entities=entities,
                        urgency="critical" if distress else urgency,
                        harm_correction=False)
    return assess_and_draft(conn, tenant_id=tenant_id, card_id=card_id,
                            entities=entities, urgency=urgency, **how)


@contextmanager
def _short_lock_waits(conn):
    """In here no statement waits longer than `OWED_DRAFT_LOCK_WAIT` for a
    lock. Afterwards, also after an error, the connection waits as it did
    before: the first try and every other step count on that. A connection that
    cannot be set back is closed, and `run_forever` opens a new one."""
    def wait(limit):
        conn.execute("SELECT set_config('lock_timeout', %s, false)", (limit,))
    [before] = conn.execute("SELECT current_setting('lock_timeout')").fetchone()
    wait(OWED_DRAFT_LOCK_WAIT)
    try:
        yield
    finally:
        for _ in range(2):
            with suppress(psycopg.Error):
                wait(before)
                break
        else:
            _close_quietly(conn)


def _redraft_owed(conn, *, tenant_id: str, now: datetime, se_now=None) -> dict:
    """Draft for the cards that were routed and lost their draft: to an error,
    to a worker that died, or to a serious-event mode that began in between.
    Until 2026-12-26 nothing looked at such a card again: it stood on its desk
    and nobody was asked whether to warn anyone.

    It rests while a serious-event mode is live, as `_understand` does
    (`_route_ratified` never asks for the mode, so it drafts during one). Each
    card is asked about again when its turn comes, so what a person did while
    the others were drafted is seen.

    Unlike the first try it comes to cards that people already work on, so it
    waits for nobody: a card that somebody holds is named in `held` and has its
    turn again in the next pass."""
    global _undisturbed_since
    from packages.spine.notify.serious_event import active_serious_event_mode
    clock = se_now if se_now is not None else (lambda: now)
    drafted, failures, held = 0, [], []
    owed = _owed_drafts(conn, tenant_id=tenant_id)
    with _short_lock_waits(conn) if owed else nullcontext():
        for card_id, _ in owed:
            if _stop_requested() or active_serious_event_mode(
                    conn, tenant_id=tenant_id, now=clock(),
                    scope_zone=None) is not None:
                break
            try:
                # The machine routes no shielded card (W6-3, `route_card`), so
                # it drafts for none that was shielded since its routing.
                if _card_is_elevated(conn, tenant_id, card_id):
                    continue
                for _, routing in _owed_drafts(conn, tenant_id=tenant_id,
                                               card_id=card_id):
                    out = _draft_once(
                        conn, tenant_id=tenant_id, card_id=card_id, now=now,
                        draft=_draft_again,
                        **_lost_draft(conn, tenant_id=tenant_id,
                                      card_id=card_id, routing=routing))
                    drafted += 1 if out["notice_id"] else 0
            except psycopg.errors.LockNotAvailable:
                held.append(card_id)
            except Exception as exc:  # noqa: BLE001 — one card, not the campus
                if _is_fatal_world(conn, exc):
                    _undisturbed_since = time.monotonic()
                    raise
                failures.append({"card_id": card_id,
                                 "error": f"{type(exc).__name__}: {exc}"})
    return {"drafted": drafted, "failures": failures,
            **({"held": held} if held else {})}


# ── organ 9: the work order (§5.3) ───────────────────────────────────────
def _draft_work_orders(conn, *, tenant_id: str,
                       now: datetime | None = None, se_now=None) -> dict:
    """Draft §5.3's projection for every routed card that has no live one
    (Journey 2 G1, 2026-09-24; design: `exchange/journey2-wiring-2026-09-24/
    DESIGN-INVESTIGATION.md` §3.1).

    **A SET READ, NOT A CALL SITE, AND IDEMPOTENT BY THE SCHEMA.** A card
    reaches `(active, owner_assigned)` through organ 1, organ 6, a named
    human's override, or a crash before this organ ran; a set over "active
    cards with no live work order" drafts for all four, where a call beside
    `assess_and_draft` would cover two — and would inherit that function's
    non-idempotence (its own F4) for nothing. `draft_work_order` is
    idempotent under 0040's per-card lease (`WHERE state <> 'closed'`); the
    pre-filter below mirrors the lease's own predicate, so a healthy beat
    never re-enters a drafted card, and a racing second writer gets the
    typed `Refused(in_flight)` — counted, never an error.

    **THE PORT IS `OwnStore`, FOR EVERY TENANT.** GROUNDWORK §6 Phase 1:
    "work order in our own store (CMMS adapter built to the contract,
    stubbed at the wire)". `OwnStore.create` is a SELECT on our own lease
    row — no external side effect, so §5.7's rail does not bind it; the
    rail's `workorder.push` belongs to the live adapter.

    **ELEVATED CARDS ARE WITHHELD AND COUNTED, NEVER DRAFTED HERE — founder
    ruling 75 of 2026-09-24** (`exchange/RULINGS_2026-09-24.md`). §5.0(iii)
    batches a non-urgent elevated push to the campus's work-order cadence
    and sends an urgent one to shield-officer judgment; neither the cadence
    value nor the seat exists in any migration, and `elevated` sits on the
    routine branch (D-136) — so the machine may not choose the push's
    timing. The wait is visible: the count rides every beat, and the
    routed-unassigned clock (`escalation.py`'s fourth arm) tells a named
    human. **The split is made in the SET READ, not only per card:** the
    design's per-card `_card_is_elevated` alone would leave withheld cards
    in the window forever, oldest first, until ten of them starved every
    younger card — the exact shape organ 6 was refused for. The SQL restates
    that reader's aggregation (`bool_or` over ALL the card's reports, i.e.
    EXISTS), and the reader itself stays as the belt inside the loop.

    Returns counts and card ids, never a person: `drafted`, `in_flight`,
    `push_failed` (unreachable through `OwnStore`; reachable the day a live
    adapter is the port), `elevated_withheld`, `stranded` (rows at
    `draft`/`pushed` — a crash between the store's own transactions; the
    exit is a named operator's `released` close, never a sweeper),
    `failures`.
    """
    _require_optional_callable(se_now, name="se_now")
    active_serious_event_mode = None
    check_se_now = None
    if now is not None or se_now is not None:
        check_se_now = se_now if se_now is not None else (lambda: now)
        # Canon E9.2 (ARCHITECTURE.md:1455, 2004): suspend automated work-order
        # drafting while campus-wide serious-event mode is live.
        from packages.spine.notify.serious_event import active_serious_event_mode
        live_se = active_serious_event_mode(
            conn, tenant_id=tenant_id, now=check_se_now(), scope_zone=None)
        if live_se is not None:
            return {
                "drafted": 0, "in_flight": 0, "push_failed": 0,
                "elevated_withheld": 0, "stranded": 0, "failures": [],
                "suspended_by_serious_event_mode": live_se.mode_id,
            }
    owed = (
        "c.tenant_id = %s AND c.base = 'active' "
        "AND c.resolve IN ('owner_assigned', 'acknowledged', 'in_progress') "
        "AND NOT EXISTS (SELECT 1 FROM spine.work_orders w "
        "  WHERE w.tenant_id = c.tenant_id AND w.card_id = c.card_id "
        "    AND w.state <> 'closed')")
    elevated = (
        "EXISTS (SELECT 1 FROM spine.reports r "
        "  WHERE r.tenant_id = c.tenant_id AND r.card_id = c.card_id "
        "    AND r.shield_level = 'elevated')")
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(f"SELECT count(*) FROM spine.cards c WHERE "
                    f"c.tenant_id = %s AND {owed} AND {elevated}",
                    (tenant_id, tenant_id))
        withheld = int(cur.fetchone()[0])
        # OLDEST FIRST with the sibling organs' own tiebreak (organ 1's P2-1).
        # ponytail: a card that raises BEFORE the lease INSERT stays owed and
        # keeps its place at the head of this window, so ten such cards
        # would hold all ten slots every beat and starve every younger card.
        # No deterministic cause is known (packet strings are name-shaped by
        # schema; a port error lands after the INSERT and leaves a `stranded`
        # row, which exits the set). Upgrade: a per-card failure backoff, or
        # an `attempted_at` column the window orders by — a migration.
        cur.execute(f"SELECT c.card_id FROM spine.cards c WHERE "
                    f"c.tenant_id = %s AND {owed} AND NOT {elevated} "
                    "ORDER BY c.created_at, c.card_id LIMIT %s",
                    (tenant_id, tenant_id, CARDS_PER_BEAT))
        cards = [str(r[0]) for r in cur.fetchall()]
        cur.execute("SELECT count(*) FROM spine.work_orders WHERE "
                    "tenant_id = %s AND state IN ('draft', 'pushed')",
                    (tenant_id,))
        stranded = int(cur.fetchone()[0])
    # ponytail: one port for every campus; a per-tenant port column is a
    # migration and lands with the live adapter.
    port = OwnStore(conn, tenant_id)
    drafted = in_flight = push_failed = 0
    failures: list[dict] = []
    import inspect
    _draft_params = inspect.signature(draft_work_order).parameters
    _draft_kwargs = (
        {"refuse_elevated": True}
        if ("refuse_elevated" in _draft_params
            or any(p.kind is inspect.Parameter.VAR_KEYWORD
                   for p in _draft_params.values()))
        else {}
    )
    suspended_mode_id: str | None = None
    for card_id in cards:
        if check_se_now is not None and active_serious_event_mode is not None:
            # Canon E9.2 (#3533): re-check campus-wide serious-event mode at
            # every card boundary using a live clock in production so mid-batch
            # activation suspends drafting.
            live_se = active_serious_event_mode(
                conn, tenant_id=tenant_id, now=check_se_now(), scope_zone=None)
            if live_se is not None:
                suspended_mode_id = live_se.mode_id
                break
        try:
            if _card_is_elevated(conn, tenant_id, card_id):
                withheld += 1  # elevated since the set read: fast-path belt
                continue
            out = draft_work_order(conn, tenant_id=tenant_id,
                                   card_id=card_id, port=port,
                                   **_draft_kwargs)
            if isinstance(out, Refused):
                if out.cause == "elevated_withheld":
                    withheld += 1
                else:
                    in_flight += 1
            elif isinstance(out[1], Refused):
                push_failed += 1
            else:
                drafted += 1
        except Exception as exc:  # noqa: BLE001 — one card, never the campus
            if _is_fatal_world(conn, exc):
                raise
            # IDS AND COUNTS IN A LOG, NEVER THE PEOPLE (C3-4): the card id
            # and the exception's TYPE (design §3.1), never its message — a
            # sentence this organ does not own (a port's refusal echoes the
            # value it refused).
            failures.append({"card_id": card_id,
                             "error": type(exc).__name__})
    report = {"drafted": drafted, "in_flight": in_flight,
              "push_failed": push_failed, "elevated_withheld": withheld,
              "stranded": stranded, "failures": failures}
    if suspended_mode_id is not None:
        report["suspended_by_serious_event_mode"] = suspended_mode_id
    return report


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


class _Partial(Exception):
    """An organ moved SOME rows and was then refused: `report` is what
    moved, and the sentence is why the rest did not. `organ` records both
    (door 4465 A1)."""

    def __init__(self, report: dict, sentence: str):
        super().__init__(sentence)
        self.report = report


def _appeal_clock(conn, *, tenant_id: str) -> dict:
    """The appeal-clock organ (issue #634): `sweep_appeal_clocks`, with its
    partial report kept beside its refusal, as every organ's is."""
    try:
        return sweep_appeal_clocks(conn, tenant_id=tenant_id)
    except AppealClockPartial as exc:
        if _is_fatal_world(conn, exc):
            fatal = _find_fatal_world_error(exc)
            if fatal is not None:
                raise fatal from exc
            raise
        raise _Partial(exc.report, str(exc)) from exc


def _page_lane(conn, *, tenant_id: str, window_at, now=None) -> dict:
    """The page organ: `sweep_pages`, whose arms are each guarded (round two
    of #528), with its partial report kept beside the arms' errors. When the
    campus has no `calendar_window` (`window_at is None`) or no
    `oncall_contacts` row, any-hour harm-risk triggers (and overdue harm-risk
    stale sealing when `window_at is None`) still evaluate so harm-risk
    episodes are recorded, paged, and escalated rather than silently dropped,
    while the honest `unconfigured` disclosure for skipped arms is preserved."""
    from packages.spine.paging import PageLanePartial, sweep_stale_pages  # ponytail: local; the import block is a hot file
    from packages.spine.harm_risk_paging import (
        HARM_RISK_SUBJECT_KINDS,
        sweep_harm_risk_pages,
    )

    def _run_harm_risk(report: dict, lane_error: str | None) -> str | None:
        moment = now if now is not None else datetime.now(timezone.utc)
        try:
            hr = sweep_harm_risk_pages(conn, tenant_id=tenant_id, now=moment)
            if hr["harm_risk_pages"]:
                report["harm_risk_pages"] = hr["harm_risk_pages"]
            if hr["harm_risk_resolved"]:
                report["harm_risk_resolved"] = hr["harm_risk_resolved"]
            if hr["harm_risk_unpaged"]:
                report["harm_risk_unpaged"] = hr["harm_risk_unpaged"]
                if hr.get("unconfigured"):
                    report["harm_risk_unconfigured"] = hr["unconfigured"]
            if hr["harm_risk_suppressed"]:
                report["harm_risk_suppressed"] = hr["harm_risk_suppressed"]
            if hr["harm_risk_roster_unconfigured"]:
                report["harm_risk_roster_unconfigured"] = True
            if hr["detector_errors"]:
                hr_err = "harm risk: " + "; ".join(
                    f"{k}: {v}" for k, v in sorted(hr["detector_errors"].items()))
                lane_error = hr_err if lane_error is None else f"{lane_error}; {hr_err}"
        except Exception as exc:  # noqa: BLE001 — isolated harm-risk sweep
            if _is_fatal_world(conn, exc):
                raise
            # Type name only (never raw DB DETAIL/PII text)
            hr_err = f"harm risk: {type(exc).__name__}"
            lane_error = hr_err if lane_error is None else f"{lane_error}; {hr_err}"
        return lane_error

    if window_at is None:
        report: dict = {
            "unconfigured": "calendar_window (the page fires after hours)"
        }
        lane_error: str | None = None
        try:
            stale_pages = sweep_stale_pages(
                conn,
                tenant_id=tenant_id,
                subject_kinds=tuple(sorted(HARM_RISK_SUBJECT_KINDS)),
            )
            if stale_pages:
                report["stale_pages"] = stale_pages
        except Exception as exc:  # noqa: BLE001 — isolated stale sealing
            if _is_fatal_world(conn, exc):
                raise
            lane_error = f"stale: {type(exc).__name__}"
        lane_error = _run_harm_risk(report, lane_error)
        if lane_error is not None:
            raise _Partial(report, lane_error) from None
        return report

    report, lane_error = None, None
    try:
        report = sweep_pages(conn, tenant_id=tenant_id, window_at=window_at,
                             now=now)
    except PageLanePartial as exc:
        if _is_fatal_world(conn, exc):
            fatal = _find_fatal_world_error(exc)
            if fatal is not None:
                raise fatal from exc
            raise
        report, lane_error = exc.report, str(exc)
    if report is not None and report.get("unconfigured") == "oncall_contact":
        # Keep report["unconfigured"] = "oncall_contact" intact because
        # sweep_pages already skipped arms 1-3, while still running harm-risk.
        lane_error = _run_harm_risk(report, lane_error)
    if lane_error is not None:
        raise _Partial(report, lane_error) from None
    return report


def _record_request_clock(conn, *, tenant_id: str) -> dict:
    """The record request's clock-and-scrub organ (issue #528):
    `record_requests.sweep`, a module-level seam like its siblings so the
    beat's in-memory witnesses stub it by name."""
    from packages.spine import record_requests  # ponytail: local; the import block is a hot file
    return record_requests.sweep(conn, tenant_id=tenant_id)


def _retention_clock(conn, *, tenant_id: str, now: datetime) -> dict:
    """The institutional retention clock and shredder organ (issue #854):
    `retention.sweep_retention`, with its partial report kept beside its
    refusal so committed progress and errors both survive in `beat()` (#3209)."""
    from packages.spine import retention  # ponytail: local; the import block is a hot file
    try:
        return retention.sweep_retention(conn, tenant_id=tenant_id, now=now)
    except retention.RetentionSweepPartial as exc:
        if _is_fatal_world(conn, exc):
            fatal = _find_fatal_world_error(exc)
            if fatal is not None:
                raise fatal from exc
            raise
        raise _Partial(exc.report, str(exc)) from exc


def _seal(conn, *, tenant_id: str, sign,
          trusted_ca_pem: bytes | None = None) -> dict:
    """Fold, then anchor. Folding always runs; anchoring runs only when a
    TSA signer is configured (`anchor.py`: which authority is trusted is a
    founder/config choice).

    **A REFUSAL KEEPS WHAT MOVED** (door 4465 A1). The fold commits before
    the first sign, and each card's checkpoint commits on its own, so a
    refusal at card N leaves the fold and cards 1..N-1 in the record. The
    first cut raised through, and the beat dropped every count: measured,
    events went 0 to 1 and no beat line ever said `sealed`. Now `_Partial`
    carries the counts of what committed beside the refusal. The sentence
    is `sign`'s own when the refusal is a plain `ValueError` (worded here,
    fixed); otherwise it is the class alone, as at the boot: never
    openssl's argv (the authority's directory), never a driver's DETAIL.

    **THEN THE TENANT'S HEAD**: after
    the cards, `checkpoint_tenant` signs one checkpoint over the whole chain
    whenever the chain's head has moved past the newest one and every row
    it already signed still matches the chain, so a card-free event (a
    page over a fold quarantine, an
    emergency-handoff artifact) rides inside a green proof, and a version
    2 verdict on an export of the campus names the tenant checkpoint it is
    verified as of whenever one verifies (ARCHITECTURE.md, the
    forever-compatibility paragraph), a campus without card-free events
    included. The cadence is derived as the
    cards' is (`_unanchored_cards`): anchor what is not yet anchored, here
    a head not yet under a tenant checkpoint, read from the record, never
    a number. After the cards, so its head is at or past every card anchor
    of the beat. Cost: at most ONE more signature per `_seal` call that
    finds the head moved, none on a call whose head is already under a
    tenant row (an idle beat once one is: a chain no tenant row covers yet
    owes one on its first call with a signer, as on landing, and on the
    first call after the authority refused one), none over a chain that no
    longer matches a row already signed, and one O(n) read of the chain's
    `row_hash`es per call (the ponytail on `checkpoint_tenant`), plus, on a
    call that owes a row, one pass over that read for every row of the
    tenant, O(n + rows log n) for the rows the product writes (the ponytail
    on `_signed_rows_still_match`).
    A beat whose terminal seals calls
    `_seal` twice, the chain organ's and the terminal's trailing one after
    its seals, and the second finds the head moved by the seal it just
    folded, so that beat may sign TWO tenant rows (measured: W22 in
    `test_proof_tenant_checkpoint.py`). The report gains `tenant_anchored:
    1` only from the chain organ's call that signed one: the terminal's
    `_seal` report is discarded, as its card re-anchors already were, so
    the beat reports one of the two. A row whose token later fails to
    verify still counts as written; the next beat that moves the head
    signs again. It
    runs under the same refusal discipline: a refusal there keeps the fold
    and the cards in the report. That includes `checkpoint_tenant`'s own
    refusal: when a row already signed
    no longer matches the chain the store holds (an event rewritten at
    rest), it signs nothing and its `ValueError` lands in `errors["chain"]`
    on every later beat that owes a row, since nothing the beat does makes
    the row match again; a row INSERTed at the head over the rewritten root
    defers it until the head moves.
    """
    # local, so this unit's worker hunk stays inside `_seal`
    from packages.spine.store.anchor import checkpoint_tenant
    _require_optional_callable(sign, name="sign")
    try:
        trusted_ca_pem = _require_trusted_ca_pem(
            trusted_ca_pem, required=False, caller="_seal")
    except TimestampOutage:
        pass  # the fold needs no pin; each checkpoint below checks it before using it
    report = {**fold_staging(conn, tenant_id=tenant_id), "anchored": 0,
              "anchoring": "on" if sign is not None else "unconfigured"}
    if sign is None:
        return report
    # ponytail: stops at the first refusal. Every refusal measured is the
    # authority's, and each later card would meet it too (one openssl each);
    # the rest stay unanchored and `_unanchored_cards` retries them. A
    # skip-and-continue lands with the first card-shaped refusal.
    try:
        for card_id in _unanchored_cards(conn, tenant_id=tenant_id):
            checkpoint_card(conn, tenant_id=tenant_id, card_id=card_id,
                            sign=sign, trusted_ca_pem=trusted_ca_pem)
            report["anchored"] += 1
        if checkpoint_tenant(conn, tenant_id=tenant_id, sign=sign,
                             trusted_ca_pem=trusted_ca_pem):
            report["tenant_anchored"] = 1
    except Exception as exc:  # noqa: BLE001 — what moved is still reported
        if _is_fatal_world(conn, exc):
            raise
        raise _Partial(report, f"ValueError: {exc}" if type(exc) is ValueError
                       else type(exc).__name__) from exc
    return report


# ── organ 10: the terminal (D-7) ─────────────────────────────────────────
_TERMINAL_LOCK_ERRORS = (psycopg.errors.DeadlockDetected, psycopg.errors.LockNotAvailable)


class _Unsealable(Exception):
    """No checkpoint the seal may name: the card holds at `seal`, and the
    reason is this sentence, said in words (door 4481 A5)."""


def _checkpoint_over(conn, *, tenant_id: str, card_id: str,
                     trusted_ca_pem: bytes) -> str:
    """The checkpoint the seal names: its root IS the card's current root
    (`checkpoint_card`'s own root, recomputed, never re-signed) AND its
    token VERIFIES against the pin — newest first by `issued_at`, then
    `checkpoint_id`, so two rows at one instant still have an order.

    **A POINTER INSIDE A SEALED EVENT IS CHECKED BEFORE IT IS WRITTEN**
    (door 4481 A1). The first cut named the newest row and checked nothing:
    one INSERT into `spine.checkpoints` put a token that does not verify
    into the append-only `card.proof_finalized` while the verdict beside it
    was honest. Each candidate is checked as the verifier checks it — the
    token over `checkpoint_digest(root, seq_from, seq_to)` against the pin,
    written to a scratch file as `assemble_signer`'s `sign` writes it. A row
    that does not verify, or cannot be decoded, is passed over;
    `_Unsealable` says in words when none is left, or none was there."""
    trusted_ca_pem = _require_trusted_ca_pem(
        trusted_ca_pem, required=True, caller="_checkpoint_over")
    with conn.cursor() as cur:
        cur.execute("SELECT row_hash FROM spine.events WHERE tenant_id = %s "
                    "AND card_id = %s ORDER BY seq", (tenant_id, card_id))
        root = merkle_root([leaf_hash(bytes(h)) for (h,) in cur.fetchall()])
        cur.execute("SELECT checkpoint_id::text, seq_from, seq_to, tsa1_ref "
                    "FROM spine.checkpoints WHERE tenant_id = %s "
                    "AND root_hash = %s "
                    "ORDER BY issued_at DESC, checkpoint_id DESC",
                    (tenant_id, root))
        candidates = cur.fetchall()
    if not candidates:
        raise _Unsealable("no checkpoint is over this card's current root")
    # ponytail: one openssl per candidate walked, and a root normally
    # carries one; a flood of rows over one root costs CPU, never a false
    # seal (the same INSERT reaches event_staging, a larger power). A bound
    # on the walk lands with the first measured flood.
    with outage_as_refusal(), tempfile.TemporaryDirectory() as d:  # openssl reads a file
        pinned = os.path.join(d, "pin.crt")
        with open(pinned, "wb") as f:
            f.write(trusted_ca_pem)
        for checkpoint_id, seq_from, seq_to, token in candidates:
            try:
                der = base64.b64decode(token)
                digest = checkpoint_digest(root, seq_from, seq_to)
            except (TypeError, ValueError, OverflowError):
                continue  # this row proves nothing; another may
            if verify_token(der, digest, pinned):
                return checkpoint_id
    raise _Unsealable("no checkpoint over this card's root verifies against "
                      "the pinned authority")


def _corrected(conn, *, tenant_id: str) -> dict[str, list[str]]:
    """The reopened cards whose correction has COMPLETED, each with the
    sealed corrections it returns from (U11i, door 4471 A4) — §5.9's row
    (ARCHITECTURE.md:1443): *"every correction-notice terminal +
    confession-ordering guard satisfied → the card re-terminalizes to the
    state it reopened from, sealed `card.reterminalized{from_correction}`"*.

    **THE STATESPEC'S GUARD CANNOT SAY WHEN; THE CHAIN AND THE REACH CAN.**
    `reterminalize` is already enabled the instant a card is reopened —
    every slot ended at the terminal and nothing is in flight — so a
    performer that asked only the model would return every reopened card on
    the next beat. ~~A card is listed here once a confession tied to a
    sealed correction has its honest end sealed AFTER the card's latest
    `card.reopened`.~~ **Door 4525 (B1, B2) refused that as half of canon's
    condition: it read neither the harmed person's reach nor a second
    correction sealed in the same stretch.** A card is listed here now only
    when `notify/correction.py::correction_holds` — the ONE read the card's
    own `GET /cards/{id}/holds` also shows — finds nothing holding it:
    ~~every harm correction sealed since the latest reopen~~ **every harm
    correction on the card, sealed or still staged, before the reopen or
    after it (door 4525 B3, A6),** confessed and ended, at least one
    confession ended since the latest reopen, and every harmed person of
    ~~every confession that ended since it~~ **every confession that ever
    ended on the card (B4)** reached, or their last inch resolved by a
    named human — and no correction the record cannot read (A11). A card held there is not at the
    gate and is not in this organ's `held`; its reason is on its own read.

    ponytail: read before the engine's lock. It is monotone while the card
    stays reopened only as long as ONE worker per campus ends reopened
    stretches (door 4522 A1; door 4525 A1 drove the two-process window: a
    second worker's return and a human's re-reopen inside this read's
    window). The statespec's guard is asked again under the lock; re-read
    this under the card lock (a caller transaction around `commit_action`)
    if a second worker process may ever run on a campus."""
    with conn.cursor() as cur:
        cur.execute("SELECT card_id::text FROM spine.cards "
                    "WHERE tenant_id = %s AND base = 'reopened_for_correction' "
                    "ORDER BY created_at, card_id", (tenant_id,))
        reopened = [c for (c,) in cur.fetchall()]
    out: dict[str, list[str]] = {}
    for card_id in reopened:
        corrections, holds = correction_holds(conn, tenant_id=tenant_id,
                                              card_id=card_id)
        if not holds:
            out[card_id] = corrections
    return out


def _verdict_errors(conn, *, tenant_id: str) -> list[str]:
    """The reopened cards that go back to TRIAGE (J-1.outsider, ruling 117:
    *"a card with no dispatched audience re-enters triage with the reporter
    told so; the reporter is never left with silence"*).

    **THE CONDITION, NAMED:** `base = reopened_for_correction`,
    `prior_terminal = closed_not_campus`, and no notice on the card was
    ever dispatched (`notify/correction.py::BACK_TO_TRIAGE`, the one
    spelling the card's own holds read also asks, where such a card says
    `returns_to_triage`). Guard note G-4 decides it on exactly
    that predicate — *"No dispatched audience → reporter-facing (a wrong
    disposition corrected to them, re-entering triage …); a dispatched
    audience-of-record → a `harm_correction` reaches those
    `harmed_recipients[]` through the full confession machinery"* — so a
    card that DID dispatch stays on U11i's return (`_corrected`), and the
    two sets cannot meet: that return needs a confession that ended, and a
    confession ends only after it dispatched. The reopen is a named
    human's act with its reason; with no audience there is nothing left to
    correct but the verdict, so the reopen IS the finding that the verdict
    was the error, and the machine performs the statespec's return.
    ponytail: the corner canon does not draw — a harm correction naming
    people on a card that never dispatched goes back to triage with the
    card, its confession waiting for the card's next live span (read, not
    driven); ask him if such a card ever appears."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT c.card_id::text FROM spine.cards c WHERE c.tenant_id = %s "
            "AND c.base = 'reopened_for_correction' AND " + BACK_TO_TRIAGE
            + " ORDER BY c.created_at, c.card_id", (tenant_id, DISPATCHED))
        return [c for (c,) in cur.fetchall()]


def _current_machine_selection(conn, tenant_id: str, card_id: str) -> str | None:
    """Return the current selection's local identity if it owes a source proof."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT CASE WHEN payload->>'leaf_source' = 'machine' "
            "AND payload ? 'leaf_proof_version' THEN staging_id::text END "
            "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'verification.class_selected' "
            "ORDER BY created_at DESC, staging_seq DESC LIMIT 1",
            (tenant_id, card_id),
        )
        row = cur.fetchone()
        return row[0] if row is not None else None


class _RestHeld(Exception):
    """A zero-audience card's rest hold found under the committing card lock."""

    def __init__(self, waits: list[dict]):
        super().__init__("rest hold")
        self.waits = waits


class _SourceUnproved(Exception):
    """A card's current machine verification selection lacks a proved source in this export."""


def _require_in_transaction(conn, what: str) -> None:
    if conn.info.transaction_status != TransactionStatus.INTRANS:
        raise RuntimeError(f"{what} requires the committing transaction")


class _CorrectionHoldRefused(Exception):
    """An active or `resolved_pending_proof` card carries an unconfessed harm
    correction or an ended confession with unreached harmed people (#2849)."""

    def __init__(self, holds: list[dict]):
        super().__init__(_format_correction_holds(holds))
        self.holds = holds


def _format_correction_holds(holds: list[dict]) -> str:
    return "; ".join(
        f"{h['reason']} {h['notice_id'] or h['correction_event_id'] or h['people']}"
        for h in holds
    )


def _active_correction_belt(conn, tenant_id: str, card_id: str, _card) -> bool:
    """Under the card's lock inside `commit_action`: refuse closing an active
    or `resolved_pending_proof` card while any harm correction is unconfessed
    (sealed, staged, or quarantined) or any ended confession still holds
    unreached harmed people under HR-2 (`confession_told_first`)."""
    _require_in_transaction(conn, "active_correction belt")
    holds = active_correction_holds(conn, tenant_id=tenant_id, card_id=card_id)
    if holds:
        raise _CorrectionHoldRefused(holds)
    return True


def _rest_belt(conn, tenant_id: str, card_id: str, _card) -> bool:
    """Re-verify ruling 118's zero-audience rest hold and active harm-correction
    holds under `commit_action`'s card lock."""
    _require_in_transaction(conn, "resolve_pending_proof belt")
    with conn.cursor() as cur:
        waits = rest_holds(cur, tenant_id=tenant_id, card_id=card_id)
    if waits:
        raise _RestHeld(waits)
    return _active_correction_belt(conn, tenant_id, card_id, _card)


def _source_belt(conn, tenant_id: str, card_id: str,
                 proved_selections: set[tuple[str, str]], _card) -> bool:
    """Re-verify the card's current machine verification selection and active
    harm-correction holds under `commit_action`'s card lock."""
    _require_in_transaction(conn, "seal_proof belt")
    selection = _current_machine_selection(conn, tenant_id, card_id)
    if selection is not None and (card_id, selection) not in proved_selections:
        raise _SourceUnproved
    return _active_correction_belt(conn, tenant_id, card_id, _card)


def _reterminalize_belt(conn, tenant_id: str, card_id: str,
                        locked_ids: list[str], _card) -> bool:
    """Re-verify `correction_holds` under `commit_action`'s card lock before `reterminalize`."""
    _require_in_transaction(conn, "reterminalize belt")
    corrections, holds = correction_holds(conn, tenant_id=tenant_id,
                                          card_id=card_id)
    if holds:
        return False
    locked_ids[:] = corrections
    return True


def _verdict_error_belt(conn, tenant_id: str, card_id: str, _card) -> bool:
    """Re-verify `BACK_TO_TRIAGE` under `commit_action`'s card lock before `reopen_verdict_error`."""
    _require_in_transaction(conn, "reopen_verdict_error belt")
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT 1 FROM spine.cards c WHERE c.tenant_id = %s "
            "AND c.card_id = %s AND c.base = 'reopened_for_correction' "
            "AND " + BACK_TO_TRIAGE,
            (tenant_id, card_id, DISPATCHED))
        return cur.fetchone() is not None


def _close_unverified_belt(conn, tenant_id: str, card_id: str, ask: str,
                           proved_selections: set[tuple[str, str]],
                           card) -> bool:
    """Under the card's lock: enforce fictional ride-back enclosure, newest
    lapsed ask, machine selection source proof, and active harm-correction /
    HR-2 reach holds before `close_unverified`."""
    _require_in_transaction(conn, "close_unverified belt")
    ride_back.terminal_close_belt(conn, tenant_id, card)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        latest = ride_back.newest_ask(cur, tenant_id, card_id)
    if latest is None or latest["ask_id"] != ask or latest["state"] != "lapsed":
        return False
    selection = _current_machine_selection(conn, tenant_id, card_id)
    if selection is not None and (card_id, selection) not in proved_selections:
        raise _SourceUnproved
    return _active_correction_belt(conn, tenant_id, card_id, card)


def _terminal(conn, *, tenant_id: str, sign, trusted_ca_pem: bytes) -> dict:
    """§5.9's ending: `(active, verified_resolved, protect_complete)` →
    `resolved_pending_proof` → the export VERIFIED against the pinned
    authority → `card.proof_finalized` → `resolved`. Anything less HOLDS at
    `resolved_pending_proof`, named in `held` with the layer that failed
    (§5.9: a terminal that cannot finalize holds visibly) and retried next
    beat — never skipped, never sealed on a verdict that was not GREEN.

    ~~`resolve_pending_proof` is written HERE, not through `commit_action`:
    its guard reads protect, and the engine's fiction reads protect `none`
    and refuses it outright — the same wall D-6's `complete_protect`
    (U11d) meets. The guard is still the statespec's, asked of the real
    rows under the card's lock, and the write is a CAS on the base it
    read. `seal_proof` rides the engine, after the same real guard.~~
    **R-1 (2026-09-24, door 4471 A3): both moves ride the engine, which
    reads the real card under its lock.** `resolve_pending_proof` moves
    `(active, verified_resolved, protect_complete)` and nothing else — the
    expectations and the guard, asked of the card as read — and seals
    nothing (INTERNAL); `seal_proof` names its checkpoint only once its
    guard has passed. Either refusal holds the card at `guard`.

    ONE export per beat: it carries the tenant's whole chain, so one GREEN
    verdict proves every pending card, and one refusal holds them all.

    **AND THE RETURN FROM A CORRECTION (U11i, door 4471 A4) — the engine's
    fifth mover.** A reopened card whose correction completed (`_corrected`)
    goes back to the base it left: `reterminalize`, through `commit_action`
    (the statespec's guard and effect asked of the card under its lock;
    `base = prior_terminal`, `prior_terminal` cleared, every other axis as
    read), sealed `card.reterminalized{from_correction, prior_terminal}`
    under the same GREEN verdict and a checkpoint that verifies (X-11:
    *"each `card.reterminalized` … requires the sealed per-card proof export
    generated and verifier-valid before the terminal commits"*,
    ARCHITECTURE.md:1519-1525). The organ's own act, `worker.terminal`, as
    `seal_proof` is: the correcting human's record stays theirs
    (`correction.issued`, `card.reopened`, the confession's end) and the
    return points back at it. The returns run AFTER the pending leg's
    selection, so a card returned to `resolved_pending_proof` seals its
    proof on the next beat, over a checkpoint that covers its return.
    A refusal holds the card at `guard` (`reterminalize`), like the rest.

    **AND THE OTHER RETURN ON THAT ROW (J-1.outsider, ruling 117).** Canon's
    row reads *"prior terminal (or `triaged`, if the not-campus verdict
    itself was the error)"* (ARCHITECTURE.md §5.9). A card `_verdict_errors`
    names goes back to `triaged` by the statespec's own
    `reopen_verdict_error`, through the same engine and the same gate,
    sealed `card.reterminalized{verdict_error, prior_terminal}` and counted
    in `returned`. The statespec calls that move *"NOT a terminal commit"*
    (the overlay rides along); it rides the proof gate anyway, because X-11
    names *"each `card.reterminalized`"* — the conservative reading, whose
    cost is that a tenant whose export does not verify holds this return
    too, named in `held`. The ratification the wrong verdict followed is
    disowned by the same seal (`_ratified_claims`), and the reporter's read
    says the card is back (`api/app.py::report_read`).

    **AND THE WINDOW'S END (U-CU, 2026-09-30; plan v3 §1.8 as Errata 1,
    revision 2 re-derives it).** A card `ride_back.closable` names — at
    `(active, work_done, protect_complete)`, its newest ride-back ask
    `lapsed` — is closed by the statespec's `close_unverified` through the
    same engine and the same gate, sealed `verification.unobtainable{ask_id,
    checkpoint_id, export_sha256}` as this organ's own act, and counted in
    `closed`, which rides out only when non-zero. The reporter was asked
    and did not answer inside the ratified window; D-058: a card cannot
    wait out a person-facing window and call silence an attestation. A
    card whose protect track still owes people is not named, so it holds
    nowhere here and its reason is on its own holds read.

    **IT VERIFIES WHAT IS ALREADY ANCHORED, AND SIGNS NOTHING FIRST** (door
    4470 A1, A3). The first cut folded and re-anchored every pending card
    BEFORE exporting, so its own fresh signature over what the rows say now
    laundered what it should have caught — a flipped byte in the card's own
    token (the same root, a newer checkpoint) and a rewritten tail event
    with its leaf rewritten (a new root, freshly signed): RED a moment
    before the beat, `resolved` and GREEN after, the tampered row
    invisible. And a held card earned a new permanent checkpoint row and a
    TSA sign every beat. So the export is the chain as the chain organ left
    it (no fold here: a row folded now is unanchored and would hold the
    card), a verdict short of GREEN re-anchors nothing, and the seal names
    a checkpoint whose root IS the card's current root and whose token
    verifies against the pin (`_checkpoint_over`). The only anchors this
    organ causes are `_seal`'s, after a seal — `_unanchored_cards`' rule
    for the cards and `checkpoint_tenant`'s for the head the seal moved,
    each anchoring what is not yet anchored and nothing else (so a sealing
    beat may sign a second tenant row; `_seal`'s cost). A card-free
    event has no leaf, so its laundering would come from the chain organ,
    not here: rewritten at rest, it was signed over by the beat's own
    tenant checkpoint before this organ exported. `checkpoint_tenant`
    refuses that now, so, within the
    ceiling `anchor._signed_rows_still_match` names, the rewritten event
    stays under no verified tenant checkpoint, the export stays RED and the
    card holds.

    **EACH HOLD CARRIES ITS OWN LINES; A STRAY ROW IS NEVER SILENT** (door
    4481 A2). After its first line a verdict may name cards line by line
    (the any-verifies verifier's `anchored:` and `unverified:`). A hold
    carries the first line and only its own card's lines, never every
    card's in every hold. On GREEN, an `unverified:` line naming a card
    this beat seals — a garbage or tampered row over its root — is
    reported under `unverified`, a key present only when there is one.
    """
    # ponytail: every attempt exports and verifies the WHOLE tenant (one
    # openssl per card) and the gate has no per-beat bound (a bound would
    # let ten guard-blocked cards starve every younger one — organ 9's
    # lesson); ~~a per-tenant head checkpoint (export.py's named residual) and
    # a skip while the chain head has not moved are the upgrades.~~ —
    # NARROWED 2026-10-31 (proof-tenant-checkpoint round 2): the per-tenant
    # head checkpoint exists (`anchor.checkpoint_tenant`, signed by `_seal`)
    # and bounds none of this work; a skip while the chain head has not
    # moved is the upgrade.
    # RULING 118 (door 4613 A3): the rail lets go of every recall first,
    # here and not in the dispatch organ, which is gated on the SMS seam — a
    # campus without one would otherwise hold its zero-audience cards on a
    # recall nothing ever completes. The count rides out only when non-zero
    # (`unverified`'s shape), so a beat that let nothing go reads as before.
    _require_optional_callable(sign, name="sign")
    trusted_ca_pem = _require_trusted_ca_pem(
        trusted_ca_pem, required=True, caller="_terminal")
    recalled = complete_recalls(conn, tenant_id=tenant_id)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT card_id::text, base FROM spine.cards WHERE tenant_id = %s "
            "AND base IN ('active', 'resolved_pending_proof') "
            "AND resolve = 'verified_resolved' "
            "AND protect = 'protect_complete' "
            "ORDER BY created_at, card_id", (tenant_id,))
        rows = cur.fetchall()
        # THE WINDOW'S END (U-CU): the cards whose newest ride-back ask
        # lapsed, each with that ask.
        candidates = ride_back.terminal_close_candidates(cur, tenant_id)
    enclosure = {"enclosure": "not_fictional"} if candidates is None else {}
    closing = candidates or {}
    held, pending = [], []
    for card_id, base in rows:
        if base == "active":
            # RULING 118: a card whose protection reached nobody rests only
            # when nothing it armed is still on the rail — otherwise it
            # stays `active` and the hold says which (`rest_holds`, checked
            # inside `commit_action`'s transaction under the card row lock
            # alongside active harm-correction holds).
            try:
                commit_action(conn, tenant_id, card_id,
                              "resolve_pending_proof", None,
                              expect_base="active",
                              expect_resolve="verified_resolved",
                              belt=partial(_rest_belt, conn, tenant_id,
                                           card_id))
            except _RestHeld as exc:
                held.append({"card_id": card_id, "layer": "rest",
                             "detail": "; ".join(
                                 f"{w['reason']} {w['notice_id']}"
                                 for w in exc.waits)})
                continue
            except _CorrectionHoldRefused as exc:
                held.append({"card_id": card_id, "layer": "correction",
                             "detail": _format_correction_holds(exc.holds)})
                continue
            except _TERMINAL_LOCK_ERRORS as exc:
                if _is_fatal_world(conn, exc):
                    raise
                held.append({"card_id": card_id, "action": "resolve_pending_proof",
                             "layer": "contention", "detail": f"{type(exc).__name__}: {exc}"})
                continue
            except ActionRefused as exc:
                if "unreadable_audience" in exc.holds:
                    held.append({"card_id": card_id,
                                 "layer": "unreadable_audience",
                                 "detail": str(exc)})
                else:
                    held.append({"card_id": card_id, "layer": "guard",
                                 "detail": "resolve_pending_proof"})
                continue
        pending.append(card_id)
    returning = _corrected(conn, tenant_id=tenant_id)
    reentering = _verdict_errors(conn, tenant_id=tenant_id)
    if not pending and not returning and not reentering and not closing:
        return {"resolved": 0, "returned": 0, "held": held, **enclosure,
                **({"recalled": recalled} if recalled else {})}
    proved_selections = set()
    try:
        # Internal non-exporting self-verification (never returns bundle bytes
        # or person data) so campus-wide terminal sealing never deadlocks once
        # cumulative subjects exceed `blast_radius_cap`.
        verdict, export_sha256, proved_selections = (
            verify_export_for_terminal_seal(
                conn,
                tenant_id=tenant_id,
                card_id=(pending or list(returning) or reentering
                         or list(closing))[0],
                trusted_ca_pem=trusted_ca_pem,
            )
        )
    except Exception as exc:  # noqa: BLE001 — no proof is a hold, named
        if _is_fatal_world(conn, exc):
            raise
        verdict = VerifyResult(False, "export", f"{type(exc).__name__}: {exc}")
    reterminalize_moves = []
    for card_id, ids in returning.items():
        locked_ids = list(ids)
        reterminalize_moves.append((
            card_id, "reterminalize",
            lambda card, locked=locked_ids: {
                "from_correction": list(locked),
                "prior_terminal": card.prior_terminal.value},
            {"expect_base": "reopened_for_correction",
             "belt": partial(_reterminalize_belt, conn, tenant_id, card_id,
                             locked_ids)},
        ))
    moves = ([(card_id, "seal_proof", lambda _card: {},
               {"expect_base": "resolved_pending_proof",
                "expect_resolve": "verified_resolved",
                "belt": partial(_source_belt, conn, tenant_id, card_id,
                                proved_selections)})
              for card_id in pending]
             + reterminalize_moves
             + [(card_id, "reopen_verdict_error",
                 lambda card: {"verdict_error": True,
                               "prior_terminal": card.prior_terminal.value},
                 {"expect_base": "reopened_for_correction",
                  "belt": partial(_verdict_error_belt, conn, tenant_id,
                                  card_id)})
                for card_id in reentering]
             + [(card_id, "close_unverified",
                 lambda _card, ask=ask: {"ask_id": ask},
                 {"expect_base": "active", "expect_resolve": "work_done",
                  "belt": partial(_close_unverified_belt, conn,
                                  tenant_id, card_id, ask,
                                  proved_selections)})
                for card_id, ask in closing.items()])
    done = {"seal_proof": 0, "reterminalize": 0, "reopen_verdict_error": 0,
            "close_unverified": 0}
    first, *lines = verdict.detail.split("\n")
    for card_id, action, words, expect in moves:
        if not verdict.ok:
            held.append({"card_id": card_id, "layer": verdict.failed_layer,
                         "detail": "\n".join(
                             [first, *(ln for ln in lines if card_id in ln)])})
            continue
        try:
            # the checkpoint is named only for a card the guard and locked
            # belt admit (a payload function runs after both): a held card
            # holds at `guard`/`enclosure`/`source`/`correction`, never at
            # `seal`.
            commit_action(conn, tenant_id, card_id, action,
                          lambda card: {
                              **words(card),
                              "checkpoint_id": _checkpoint_over(
                                  conn, tenant_id=tenant_id, card_id=card_id,
                                  trusted_ca_pem=trusted_ca_pem),
                              "export_sha256": export_sha256,
                              **_actor("worker.terminal")},
                          **expect)
            done[action] += 1
        except _SourceUnproved:
            held.append({"card_id": card_id, "layer": "source",
                         "detail": "the verification selection has no source proof in this export"})
        except ride_back.TerminalCloseRefused:
            held.append({"card_id": card_id, "layer": "enclosure",
                         "detail": "not_fictional"})
        except _CorrectionHoldRefused as exc:
            held.append({"card_id": card_id, "layer": "correction",
                         "detail": _format_correction_holds(exc.holds)})
        except ActionRefused as exc:
            if "unreadable_audience" in exc.holds:
                held.append({"card_id": card_id,
                             "layer": "unreadable_audience",
                             "detail": str(exc)})
            else:
                held.append({"card_id": card_id, "layer": "guard",
                             "detail": action})
        except _Unsealable as exc:
            held.append({"card_id": card_id, "layer": "seal",
                         "detail": str(exc)})
        except _TERMINAL_LOCK_ERRORS as exc:
            if _is_fatal_world(conn, exc):
                raise
            # The terminal move rolled back. Its card stays eligible next beat.
            held.append({"card_id": card_id, "layer": "contention",
                         "detail": f"{type(exc).__name__}: {exc}"})
        except Exception as exc:  # noqa: BLE001 — one card, never the beat
            if _is_fatal_world(conn, exc):
                raise
            held.append({"card_id": card_id, "layer": "seal",
                         "detail": f"{type(exc).__name__}: {exc}"})
    resolved = done["seal_proof"]
    returned = done["reterminalize"] + done["reopen_verdict_error"]
    closed = done["close_unverified"]
    # `returned` beside `resolved`, at zero too (door 4525 A3): a beat line
    # that omitted it could not say whether the return leg ran at all.
    # `closed` rides out only when non-zero (`recalled`'s shape), so every
    # beat that closed nothing reads exactly as before.
    out = {"resolved": resolved, "returned": returned, "held": held, **enclosure,
           **({"closed": closed} if closed else {}),
           **({"recalled": recalled} if recalled else {})}
    # and one over the TENANT chain whenever the beat moves a card: every
    # seal's proof rests on that chain (proof-tenant-checkpoint round 2,
    # door 4481 A2's law; W2b), so a failing tenant row is never silent
    unverified = [ln for ln in lines if verdict.ok
                  and ln.startswith("unverified:")
                  and (any(c in ln for c, *_ in moves)
                       or (moves and " over the tenant chain " in ln))]
    if unverified:
        out["unverified"] = unverified
    # the seals just staged, folded and anchored
    if resolved or returned or closed:
        try:
            _seal(conn, tenant_id=tenant_id, sign=sign,
                  trusted_ca_pem=trusted_ca_pem)
        except Exception as exc:  # noqa: BLE001 — the seals stand, and so
            if _is_fatal_world(conn, exc):
                raise
            # does their count; the chain organ retries what was refused
            raise _Partial(out, str(exc) if isinstance(exc, _Partial)
                           else type(exc).__name__) from exc
    return out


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


# ── the governed emergency handoff's organ (PR-117 Cut C) ───────────────
def _handoff(conn, *, tenant_id: str, fake, claimant: str) -> dict:
    """`sweep`, keeping its report beside its error (PR-125 R4; doors 4679
    A4, 4678 A1). Once `sweep`'s entry checks pass, its passes commit row by
    row, so an error that escapes later — pass 5 unable to run, or
    `not_fictional` found mid-sweep — leaves both true: `_Partial` carries
    the counts taken so far beside the error, in the beat's own
    `TypeName: sentence` form. An entry refusal moved nothing and stays a
    plain error; a closed connection leaves by the world path, unchanged."""
    claimant = require_visible_single_line(claimant, field="claimant")
    report: dict = {}
    try:
        return sweep(conn, tenant_id=tenant_id, fake=fake, claimant=claimant,
                     out=report)
    except Exception as exc:  # noqa: BLE001 — what moved is still reported
        if not report or _is_fatal_world(conn, exc):
            raise
        raise _Partial(report, f"{type(exc).__name__}: {exc}") from exc


def _waiting_too_long(conn, *, tenant_id: str, out: dict) -> None:
    """An approved notice that is not sent, and a chain that takes nothing in,
    page the on-call. Each is asked on its own, and an error in one is the
    beat's to report, never the other's to pay for. Not an `organ()`, for the
    serious-event expiry's reason: the organ list is bound."""
    from packages.spine import waiting_alarm  # ponytail: local; the import block is a hot file

    for ask in (waiting_alarm.record_stands, waiting_alarm.notice_not_sent):
        if _stop_requested():
            return
        name = ask.__name__
        try:
            rang = ask(conn, tenant_id=tenant_id)
            if rang:
                out[name] = rang
        except Exception as exc:  # noqa: BLE001 — one alarm, never the beat
            fatal = _find_fatal_world_error(exc)
            if fatal is not None:
                raise fatal
            out["errors"][name] = f"{type(exc).__name__}: {exc}"
        if _conn_is_dead(conn):
            raise psycopg.OperationalError(
                f"the connection closed during {name}")


#: The campuses whose latest beat in this process has ended.
_ENDED: set[str] = set()


# ── the beat ─────────────────────────────────────────────────────────────
def beat(conn, *, tenant_id: str, adapter=None, email_adapter=None,
         understanding: Understanding | None = None, sign=None,
         window_at=None,
         now: datetime | None = None, claimant: str | None = None,
         trusted_ca_pem: bytes | None = None,
         send_clock: datetime | None = None, send_budget=None,
         member_code_budget=None) -> dict:
    """ONE beat. Returns what moved, per organ, plus what refused.

    Nothing here is a schedule: this is the unit, and `run_forever` is the
    clock. An organ whose seam is not configured reports `unconfigured`
    and drives nothing — never a zero that reads like a quiet campus.

    **ISOLATION IS THE CONTRACT.** Each organ runs inside its own
    `try`, and a failure lands in `errors` under the organ's own name with
    the exception TYPE and its sentence. The beat continues: a campus whose
    chain stopped folding because one card's model call raised would be a
    worse machine than one that says so and keeps going. An organ that
    moved some rows and was then refused (`_Partial`) keeps its report
    beside its error, because both are true (door 4465 A1). The one
    exception is the world: a connection closed under an organ raises out
    of the beat, as `OperationalError`, for `run_forever` to reconnect.

    **`send_clock` IS NOT `now`.** It is the one instant the dispatch
    organ's five send paths compare and stamp with. Left out (as
    `run_forever` leaves it), the organ reads the wall clock once, when it
    runs; a test may inject one, and it must carry a UTC offset. It is
    never derived from `now`, so a fixture date never decides a person's
    quiet hours.
    """
    if send_clock is not None and send_clock.utcoffset() is None:
        raise ValueError(
            "beat: the injected send clock has no UTC offset; the send "
            "paths would read it as this host's local time when they convert "
            "it to campus time, so it must be an aware datetime")
    _require_optional_callable(sign, name="sign")
    _require_optional_callable(window_at, name="window_at")
    if understanding is not None:
        if not callable(getattr(understanding, "prompts_for", None)):
            raise TypeError("beat: understanding.prompts_for must be callable")
        if not callable(getattr(understanding, "window_at", None)):
            raise TypeError("beat: understanding.window_at must be callable")
    try:
        trusted_ca_pem = _require_trusted_ca_pem(
            trusted_ca_pem, required=False, caller="beat")
    except TimestampOutage:
        pass  # nobody in danger waits for it: `_seal` and `_terminal` check the pin before using it
    now_injected = now is not None
    now = now or datetime.now(timezone.utc)
    se_now_kw = (
        {} if now_injected else {"se_now": lambda: datetime.now(timezone.utc)}
    )
    if claimant is None:
        claimant = f"spine.worker:{os.getpid()}"
    else:
        claimant = require_visible_single_line(claimant, field="claimant")
    out: dict = {"errors": {}}
    after_break = tenant_id not in _ENDED
    _ENDED.discard(tenant_id)
    # THE GOVERNED HANDOFF FAKE RIDES THE EXISTING SEAM, recognised by its
    # exact concrete type — never a subclass, never a `wire` string a caller
    # chooses (Contract §5). With it in the seam the ordinary SMS organ gets
    # no adapter and says so; every other adapter reaches it as before.
    handoff_fake = adapter if type(adapter) is GovernedHandoffFake else None
    sms_adapter = None if handoff_fake is not None else adapter

    def organ(name, fn, seam=None, seam_name="", merge=None):
        # A stop asked for BETWEEN organs is honored between organs: the
        # current organ finishes, and nothing new is started. Never
        # mid-transaction, because there is no transaction open here — the
        # organs own theirs.
        if _stop_requested():
            stopped = out.setdefault("stopped_before", [])
            if name not in stopped:  # an organ that runs twice is named once
                stopped.append(name)
            return
        if seam_name and seam is None:
            out[name] = {"unconfigured": seam_name}
            return
        report, error = None, None
        try:
            report = fn()
        except _Partial as exc:  # some moved, then refused: both are true
            fatal = _find_fatal_world_error(exc)
            if fatal is not None:
                raise fatal
            report, error = exc.report, str(exc)
        except Exception as exc:  # noqa: BLE001 — one organ, never the beat
            # what moved before and after an item's error (`work.raise_first`);
            # one about the world never brings it (`work._about_the_world`)
            report = getattr(exc, "walked", None)
            fatal = _find_fatal_world_error(exc) if report is None else None
            if fatal is not None:
                if fatal is exc:
                    raise
                raise fatal
            error = f"{type(exc).__name__}: {exc}"
        # AN ORGAN THAT RUNS TWICE IN A BEAT (#502: page delivery) reports
        # once: its second report is merged into its first by its own rule,
        # and a second error is told beside the first, never over it.
        if report is not None:
            out[name] = (merge(out[name], report)
                         if merge is not None and name in out else report)
        if error is not None:
            prior = out["errors"].get(name)
            out["errors"][name] = error if prior is None else f"{prior}; {error}"
        # THE WORLD, NOT THE ORGAN (G-J4-d; maker 4547, door 4553, #3475):
        # a dead/broken connection fails every organ and every beat after this
        # one, and only `run_forever` reconnects, so it leaves the beat in
        # `WORLD`'s class. Keyed on exact-bool `closed`/`broken` (never truthy
        # proxies or OperationalError on a LIVE connection).
        if _conn_is_dead(conn):
            raise psycopg.OperationalError(
                f"the connection closed during the {name} organ")

    # ── the governed emergency handoff (PR-117 Cut C) ── FIRST, before
    # understanding, and with NO seam gate: it discovers, ages, manualizes
    # and pages whether or not a seam, a window or a contact is configured
    # (Contract §5 and its "Actual worker order"). The chain organ stays
    # where it is; this organ never folds, so a callback committed in beat N
    # is discovered as waiting_proof in N and can be sent in N+1.
    organ("emergency_handoff",
          lambda: _handoff(conn, tenant_id=tenant_id, fake=handoff_fake,
                           claimant=claimant))
    # ── WHAT WAITS TOO LONG (`waiting_alarm.py`) ── asked HERE, after the
    # handoff and before every step that can hang, or kill, this worker: the
    # page lane runs after them, so what stops them would silence it too. The
    # beat's last page delivery sends what it writes; the first one does when
    # the beat before this did not end.
    _waiting_too_long(conn, tenant_id=tenant_id, out=out)
    # ── PAGES FIRST (#502 slice 2) ── page delivery runs HERE, before every
    # slow organ and above all before the dispatch organ's fan-out, and again
    # after the page lane below. A page owed from an earlier beat (a try 2, a
    # page the wire could not reach, the governed handoff's manual page this
    # beat just wrote) never waits behind the residents' sends: measured by
    # the design's attack, ten stalled sends delayed a page 15 s, and 400 at
    # a 20 s deadline would delay the on-call human over two hours. Two
    # passes are lawful: the one-try unique and the page lock serialize
    # them, and a try 2 after `unknown` is the documented second buzz. The
    # beat reports them as one organ (`page_delivery.merge_passes`).
    from packages.spine import page_delivery  # ponytail: local; the import block is a hot file

    # ONE FINDING PER ROUND (#946; the founder's answer R4 A): one judgment
    # for the whole beat, handed to every call of page delivery in it, on
    # the handed budget's clock (else the process's) and the worker's stop.
    # Made inside the organ, so a fault in making it is the organ's error,
    # never the beat's; kept by nothing past this beat.
    judgment = []

    def deliver_pages(*, last_pass):
        if not judgment:
            budget_clock = (
                getattr(send_budget, "clock", None)
                if send_budget is not None else None
            )
            clock = budget_clock if callable(budget_clock) else time.monotonic
            judgment.append(page_delivery.Judgment(
                clock=clock,
                stop=_stop_requested))
            judgment[0].after_break = after_break
        # The late round waits for the last pass: a text that hangs in the
        # first would hold back what the organs between them send and page.
        judgment[0].last_pass = last_pass
        return page_delivery.beat(conn, tenant_id=tenant_id,
                                  wire=sms_adapter, now=now,
                                  judgment=judgment[0])
    organ("page_delivery", lambda: deliver_pages(last_pass=False),
          merge=page_delivery.merge_passes)
    # ── serious-event mode auto-expiry (Phase 3 [P1], R2-4) ── BEFORE
    # understanding (so automation resumes cleanly on the exact expiry beat)
    # and BEFORE chain (so `degrade.exited` folds into `spine.events` on this
    # beat). Not a separate `organ()` because the organ list is bound.
    if not _stop_requested():
        try:
            expired_se = _expire_serious_event_modes(
                conn, tenant_id=tenant_id, now=now)
            if expired_se:
                out["serious_event_expired"] = len(expired_se)
        except Exception as exc:  # noqa: BLE001 — never abort the beat
            fatal = _find_fatal_world_error(exc)
            if fatal is not None:
                if fatal is exc:
                    raise
                raise fatal
            out["errors"]["serious_event_expiry"] = (
                f"{type(exc).__name__}: {exc}")
        if _conn_is_dead(conn):
            raise psycopg.OperationalError(
                "the connection closed during serious-event expiry")
    organ("understanding",
          lambda: _understand(conn, tenant_id=tenant_id,
                              understanding=understanding, now=now,
                              **se_now_kw),
          understanding,
          "understanding (call · prompts · model · release · breaker)")
    # BEFORE DISPATCH, deliberately: nothing whose clock has run out gets a
    # chance at the wire on this beat. The fence would refuse it anyway —
    # this is the half that ENDS it instead of leaving it refused forever.
    organ("lifecycle", lambda: _expire(conn, tenant_id=tenant_id))
    # ponytail: gated on the SMS seam alone. SMS is the primary and
    # `run_send` mints an SMS row for every person, so an email-only
    # campus would strand them `unroutable`; an email-only gate lands with
    # the first campus that has no SMS provider.
    # THE SEND CLOCK IS READ HERE, inside the organ's own call, so only a
    # dispatch organ that runs reads it, after the slow organs above.
    # ponytail: one instant serves the whole organ, so each statement's
    # stamp is early by the organ's elapsed time at it (milliseconds with
    # the fakes, and growing with a real provider's fan-out); the upgrade is
    # a per-item read, which the one-clock-per-beat rule does not allow today.
    organ("dispatch",
          lambda: _dispatch(conn, tenant_id=tenant_id, adapter=sms_adapter,
                            email_adapter=email_adapter, claimant=claimant,
                            send_clock=(send_clock if send_clock is not None
                                        else wall_clock()),
                            budget=(send_budget if send_budget is not None
                                    else SendBudget(SEND_BUDGET_SECONDS,
                                                    stop=_stop_requested))),
          sms_adapter, "adapter (the SMS seam — no provider exists at T0)")
    organ("last_inch",
          lambda: _sweep(conn, tenant_id=tenant_id, now=now))
    # ── institutional retention clock & shredder (issue #854) ── BEFORE
    # `chain` so `retention.clock_paused`, `retention.clock_resumed`, and
    # `retention.shredded` staged on this beat fold and anchor on this beat.
    organ("retention",
          lambda: _retention_clock(conn, tenant_id=tenant_id, now=now))
    organ("chain", lambda: _seal(conn, tenant_id=tenant_id, sign=sign,
                                 trusted_ca_pem=trusted_ca_pem))
    # ── organ 10: the terminal (D-7) ── RIGHT AFTER THE CHAIN, so the
    # tenant it exports is the one this beat just folded and anchored. Its
    # seam is BOTH halves of the proof: a signer to anchor with and the
    # pinned authority to verify against — an unanchored export cannot
    # verify, so either missing moves nothing.
    organ("terminal",
          lambda: _terminal(conn, tenant_id=tenant_id, sign=sign,
                            trusted_ca_pem=trusted_ca_pem),
          trusted_ca_pem if sign is not None else None,
          "sign + trusted_ca_pem (the anchor, and the authority the "
          "export is verified against)")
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
                                  window_at=window_at, now=now),
          window_at, "calendar_window (which seat answers now)")
    # ── organ 9: the work order (§5.3; Journey 2 G1, 2026-09-24) ──
    # AFTER `ratified`, BEFORE `stale`: it drafts for what organs 1 and 6
    # routed on THIS beat, and it moves no card — so organ 7 stays the
    # last of the card-moving organs and organ 8 still pages only what
    # organ 7 left. No seam: the port is our own store (ruling 75 holds
    # the elevated cards back; the organ counts them).
    organ("workorder",
          lambda: _draft_work_orders(conn, tenant_id=tenant_id, now=now,
                                     **se_now_kw))
    # ── organ 7: the clock over waiting (E5.3 floor 4) ── ~~LAST~~ LAST
    # OF THE CARD-MOVING ORGANS (the page organ below, added 2026-08-28,
    # only READS what this one left), deliberately: it measures what this
    # beat's own organs LEFT waiting (a draft the approval organ armed
    # but nobody signed; a card no organ moved), so it must see the
    # beat's end-state, not its start.
    # No seam: 0115 seeds its two policy rows, and a missing row raises
    # LOUDLY into the beat's errors rather than sweeping with a guessed
    # number.
    organ("stale", lambda: sweep_stale(conn, tenant_id=tenant_id, now=now,
                                       stop=_stop_requested))
    # ── the appeal's own clock (issue #634, 2026-11-22) ── its OWN organ,
    # after the stale organ and BEFORE the page lane, deliberately: a
    # missing `appeal_answer_escalation` row refuses loudly HERE alone and
    # cannot stop floor 4's other clocks, and the page lane pages on this
    # beat the appeals this organ just escalated. No seam: the policy row is
    # its configuration.
    organ("appeal_clock",
          lambda: _appeal_clock(conn, tenant_id=tenant_id))
    # ── a record request's own clock and scrub (issue #528, 2026-11-25) ──
    # its OWN organ, beside the appeal's and for its reasons: before the page
    # lane, which pages on this beat what it escalates; a missing policy row
    # refuses here alone. No seam: the policy row is its configuration.
    organ("record_request_clock",
          lambda: _record_request_clock(conn, tenant_id=tenant_id))
    # ── organ 8: the page lane (the "Prep + on-call page" ruling) ──
    # AFTER the stale organ, deliberately: the breaches it pages are the
    # tasks that organ just opened, so paging before sweeping would
    # always run one beat behind the clock it serves. The window seam
    # gates only the after-hours arms inside `_page_lane`; any-hour
    # harm-risk triggers still run when `window_at is None` while keeping
    # the honest `unconfigured` disclosure for after-hours paging.
    organ("page",
          lambda: _page_lane(conn, tenant_id=tenant_id,
                             window_at=window_at, now=now))
    # ── organ 11: page delivery (PG-1) ── AFTER the page lane, so a page
    # organ 8 wrote on this beat is delivered on this beat. No seam gate at
    # the organ: `page_delivery.beat` reports the missing SMS seam itself.
    # Its first pass ran before the dispatch organ (PAGES FIRST, above).
    organ("page_delivery", lambda: deliver_pages(last_pass=True),
          merge=page_delivery.merge_passes)
    # ── the member's code lane (#504 slice 1.1) ── LAST, after every notice and both page passes, and on a budget
    # of its own (`member_code_budget`, as `send_budget`): a code never holds back a person in harm's way.
    organ("member_code",
          lambda: _member_code(conn, tenant_id=tenant_id, adapter=sms_adapter, budget=member_code_budget),
          sms_adapter, "adapter (the SMS seam — no provider exists at T0)")
    # ── the draft a routed card is still owed ── after every organ, so an
    # error, a slow card or a card that ends the worker costs this beat nothing
    # else; before the mark, so a beat that dies here is not marked completed.
    # Not a separate `organ()` because the organ list is bound. In the report
    # only when it drafted, failed or met a card that somebody holds. Where
    # neither organ that routes and drafts is configured, this one does not
    # draft either.
    if (understanding or window_at) and not _stop_requested():
        try:
            owed = _redraft_owed(conn, tenant_id=tenant_id, now=now,
                                 **se_now_kw)
            if any(owed.values()):
                out["owed_draft"] = owed
        except Exception as exc:  # noqa: BLE001 — never abort the beat
            fatal = _find_fatal_world_error(exc)
            if fatal is not None:
                if fatal is exc:
                    raise
                raise fatal
            out["errors"]["owed_draft"] = f"{type(exc).__name__}: {exc}"
        if _conn_is_dead(conn):
            raise psycopg.OperationalError(
                "the connection closed during owed_draft")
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
        fatal = _find_fatal_world_error(exc)
        if fatal is not None:
            if fatal is exc:
                raise
            raise fatal
        out["errors"]["last_beat"] = f"{type(exc).__name__}: {exc}"
    if _conn_is_dead(conn):
        raise psycopg.OperationalError(
            "the connection closed during last_beat")
    _ENDED.add(tenant_id)
    return out


def _expire_serious_event_modes(conn, *, tenant_id: str, now: datetime) -> list:
    """Auto-expire past-TTL serious-event episodes (Phase 3 [P1], R2-4)."""
    from packages.spine.notify.serious_event import expire_serious_event_modes
    return expire_serious_event_modes(conn, tenant_id=tenant_id, now=now)


def _member_code(conn, *, tenant_id: str, adapter, budget=None) -> dict:
    """The member's code lane (`member_sign_in.lane`). Its budget is built here, when the organ starts, unless the
    beat was handed one."""
    from packages.spine import member_sign_in  # ponytail: local; the import block is a hot file
    if budget is None:
        budget = SendBudget(member_sign_in.MEMBER_CODE_BUDGET_SECONDS, stop=_stop_requested)
    return member_sign_in.lane(conn, tenant_id=tenant_id, adapter=adapter, budget=budget)


def _sweep(conn, *, tenant_id: str, now: datetime) -> dict:
    """The restore-reach sweep, counted rather than quoted.

    **AND THE LIVING AUDIENCE RUNS FIRST, IN ITS OWN CATCH (RA-1,
    2026-10-01; `_expire`'s ride-back pattern).** `observe_standing_notices`
    compares each standing notice's audience with the approved one at the
    beat's domain `now` (the first look's window rule), and its report rides
    out under `living_audience` only when something was recorded, parked,
    unobservable, errored or enclosed — so every exact
    `{"opened", "standing", "refused"}` this organ answered before still
    reads the same. Counts and notice ids, never a person.
    2026-10-29 (RA-1), a dated line; the words above are kept: that exact
    earlier return does not recur where `living_audience` rides on every
    beat: on a tenant that is not synthetic, as `enclosed` (pinned by
    `test_living_audience.py:419-420`); on a synthetic one, for as long as
    any notice standing from before 0139 reads `seeds_unrecorded`. No
    product reader depends on the exact shape.

    **THE RETURN IS COUNTS AND NOTHING ELSE, DELIBERATELY.** Every row
    `open_restore_reach_tasks` returns names a PERSON (`member_ref`), and
    this dict is what a beat logs. **γ-D2 IS RULED AND THIS WAS ALREADY
    ITS ANSWER** (C3-4, THE THIRD COUNCIL 2026-08-13: *"notice_id+count in
    logs; refs stay in the return"*) — the conservative shape this organ
    chose is now the law, and `restore_reach.py`'s own refusal log was
    brought to it in the same act. The record already carries who is owed
    (`restore_reach_tasks` + the sealed `restore_reach.opened`), and the
    console's gated `/escalations` is where a witnessed seat reads them.
    An unreadable signed audience, need trace, or suppression meaning is
    counted by notice; no task receives a guessed person, high-need mark,
    or obligation, and other notices on the campus still sweep.
    """
    try:
        living = observe_standing_notices(conn, tenant_id=tenant_id, now=now)
    except Exception as exc:  # noqa: BLE001 — the comparison, never the reach
        if _is_fatal_world(conn, exc):
            raise
        living = {"errors": [{"notice_id": None, "error": type(exc).__name__}]}
    unreadable = []
    living_report = (
        {"living_audience": living}
        if any(living.get(k) for k in ("recorded", "parked", "unobservable",
                                       "errors", "enclosed"))
        else {}
    )
    try:
        tasks = open_restore_reach_tasks(conn, tenant_id=tenant_id,
                                         errors=unreadable)
    except RestoreReachPartial as exc:
        if _is_fatal_world(conn, exc):
            fatal = _find_fatal_world_error(exc)
            if fatal is not None:
                raise fatal from exc
            raise
        out = {
            "opened": sum(1 for t in exc.opened if t.get("opened")),
            "standing": sum(1 for t in exc.opened
                            if not t.get("opened") and not t["refused"]),
            "refused": sum(1 for t in exc.opened if t["refused"]),
            "failed": exc.failed,
            **({"unreadable_notices": len(unreadable)} if unreadable else {}),
            **living_report,
        }
        raise _Partial(out, str(exc)) from exc
    except Exception as exc:  # noqa: BLE001 — preserve committed living_audience (#3214)
        if (_is_fatal_world(conn, exc)
                or not (living_report or unreadable)):
            raise
        out = {
            "opened": 0,
            "standing": 0,
            "refused": 0,
            **({"unreadable_notices": len(unreadable)} if unreadable else {}),
            **living_report,
        }
        raise _Partial(out, f"{type(exc).__name__}: {exc}") from exc
    # `t["refused"]` rather than `.get` since F-09: `derive_unreached` sets
    # the key on EVERY row, so a missing one is now a real defect and should
    # raise here instead of silently counting as "not refused".
    out = {"opened": sum(1 for t in tasks if t.get("opened")),
           "standing": sum(1 for t in tasks
                           if not t.get("opened") and not t["refused"]),
           "refused": sum(1 for t in tasks if t["refused"])}
    if unreadable:
        out["unreadable_notices"] = len(unreadable)
    out.update(living_report)
    return out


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
    return DbProviderHealth(dsn,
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
    _require_optional_callable(window_at, name="window_at")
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
    key_val = os.environ.get(key_env, "")
    if type(key_val) is not str or not has_visible_character(key_val):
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
    db_url = os.environ.get("SPINE_DATABASE_URL", "")
    if type(db_url) is not str or not has_visible_character(db_url):
        gaps.append("SPINE_DATABASE_URL")
    return gaps, release, route


def assemble_understanding(conn, *, model=None, prompts_for=None,
                           window_at=None, host=None,
                           port=None) -> Understanding | None:
    """The mind, or `None` and the reason — founder ruling C3-1a, THE THIRD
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
    _require_optional_callable(prompts_for, name="prompts_for")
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
            and all(type(p) is str and p for p in model)):
        raise ValueError(
            "model must be (model_id, model_version) — both non-empty "
            "strings; they are sealed into `spine.ai_runs`, which cannot be "
            f"repaired, and {type(model).__name__} is not that")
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
        prompts_for=(
            prompts_for if prompts_for is not None else ratified_prompts
        ),
        model_for=lambda step: model,
        taxonomy_release=release,
        window_at=window_at,
        # THE CREDENTIALED DSN, from the one variable this process already
        # cannot run without (`main` reads it to connect at all); the KEY is
        # the routed provider's (`health_provider(conn)`, inside).
        health=durable_health(os.environ["SPINE_DATABASE_URL"], conn),
        # SEALED with every run this bundle produces (`ai_runs.provider`).
        provider=provider)


def assemble_signer(env=os.environ):
    """`(sign, None)` or `(None, the-honest-reason)` — the TSA seam (D-8:
    *"a local test-TSA when configured, `unconfigured` when not"*).

    `SPINE_LOCAL_TSA_DIR` names a LOCAL test authority for the fictional
    campus — `anchor.local_tsa_signer`, `openssl ts -reply` against the
    `tsa.cnf` in that directory — and the beat then anchors every card whose
    folded events no leaf covers. Unset, the beat still folds and reports
    `anchoring: unconfigured`, and `main()` prints the reason. Which REAL
    authority is trusted is his configuration (`proof/TSA_CHARTER.md`'s
    ruled pair), never a default here.

    **NAMED BUT BROKEN REFUSES THE BOOT.** A worker told to anchor that
    runs unanchored is a lie, so a directory with no `tsa.cnf` raises
    `SystemExit` rather than degrading to `unconfigured` — and so does one
    whose authority cannot sign (a missing key, no `openssl`) or signs a
    token the pin below does not verify: ONE TRIAL SIGN over a fixed
    digest, at boot, is what makes this heading true of more than a file.
    (A relative spelling is cured inside `local_tsa_signer`, where the
    `cwd` that needs it lives.)

    **EVERY TOKEN IS VERIFIED BEFORE ANYTHING CAN STORE IT** (door 4460
    A1). The boot proves the authority once; a key, a cert or a CA swapped
    or expired AFTER it would otherwise be anchored forever, because the
    checkpoint row is INSERT-only and its card is not revisited until a new
    event arrives (measured: the beat reported `anchored: 1`). So the
    `sign` returned here checks each reply against its own query and THE
    PIN (`anchor.verify_reply`) and RAISES on a refusal — `beat` records it
    in `errors["chain"]`, nothing is stored, and the card stays unanchored
    for a later beat. The trial sign is this same `sign`.

    **THE PIN IS READ ONCE, HERE, AT BOOT** (door 4470 A5; door 4465 A2):
    `SPINE_TSA_CA`, else the local authority's own `ca.crt`, as BYTES. The
    first cut verified each token against the directory's CURRENT `ca.crt`,
    so a whole authority swapped after boot (`tsa.crt` + `tsa.key` +
    `ca.crt`) vouched for itself and was stored (door 4465 A2); and a
    `SPINE_TSA_CA` that was not a certificate, or was another authority's,
    booted and then held every pending card at `timestamp` on every beat
    (door 4470 A5). Now a pin that cannot be read, or that refuses the
    trial token, refuses the boot; after it, the directory's files are
    never consulted for trust again. `sign.pin` carries the same bytes to
    `main`, which hands them to the terminal: one read, one authority, for
    the anchor and the verdict alike.
    """
    tsa_dir = env.get("SPINE_LOCAL_TSA_DIR")
    if tsa_dir is None or (type(tsa_dir) is str and not tsa_dir):
        return None, ("no SPINE_LOCAL_TSA_DIR (a local test authority for "
                      "the fictional campus; the production authority is "
                      "the founder's configuration — proof/TSA_CHARTER.md)")
    if type(tsa_dir) is not str or "\x00" in tsa_dir:
        raise SystemExit(
            "worker: SPINE_LOCAL_TSA_DIR must be a plain string path without "
            f"NUL bytes (got {type(tsa_dir).__name__}) — a worker told to "
            "anchor refuses to run unanchored")
    # As spelled, and where it resolved when that differs (door 4460 A5).
    try:
        where = os.path.abspath(tsa_dir)
        named = repr(tsa_dir) + (f" ({where})" if where != tsa_dir else "")
        has_cnf = os.path.isfile(os.path.join(tsa_dir, "tsa.cnf"))
    except (ValueError, TypeError, OSError) as exc:
        raise SystemExit(
            "worker: SPINE_LOCAL_TSA_DIR is not a valid path "
            f"({type(exc).__name__}) — a worker told to anchor refuses to "
            "run unanchored") from None
    if not has_cnf:
        raise SystemExit(
            f"worker: SPINE_LOCAL_TSA_DIR names {named}, which holds no "
            "tsa.cnf — a worker told to anchor refuses to run unanchored")
    ca_env = env.get("SPINE_TSA_CA")
    if ca_env is None or (type(ca_env) is str and not ca_env):
        ca = os.path.join(where, "ca.crt")
    else:
        if type(ca_env) is not str or "\x00" in ca_env:
            raise SystemExit(
                "worker: SPINE_TSA_CA must be a plain string path without NUL "
                f"bytes (got {type(ca_env).__name__}) — a worker told to "
                "anchor refuses to run without the authority it verifies "
                "against")
        ca = ca_env
    try:
        with open(ca, "rb") as f:
            pin = f.read()
    except (OSError, ValueError, TypeError) as exc:
        raise SystemExit(
            f"worker: the pin {ca!r} cannot be read ({type(exc).__name__}) — "
            "a worker told to anchor refuses to run without the authority "
            "it verifies against") from None
    try:
        reply = local_tsa_signer(tsa_dir, load_pin=False)
    except (ValueError, TypeError, OSError) as exc:
        raise SystemExit(
            f"worker: SPINE_LOCAL_TSA_DIR names {named}, whose signer could "
            f"not be initialized ({type(exc).__name__}) — a worker told to "
            "anchor refuses to run on a broken authority") from None

    def sign(query_der: bytes) -> bytes:
        token = reply(query_der)
        with tempfile.TemporaryDirectory() as d:  # openssl reads a file
            pinned = os.path.join(d, "pin.crt")
            with open(pinned, "wb") as f:
                f.write(pin)
            if not verify_reply(query_der, token, pinned):
                raise ValueError("the pinned authority refused the token")
        return token

    sign.pin = pin
    try:
        sign(make_query(hashlib.sha256(b"boot").digest()))
        failure = None
    except ValueError as exc:  # `sign`'s own refusal, its own sentence
        failure = str(exc)
    except (subprocess.SubprocessError, OSError, TypeError) as exc:
        failure = type(exc).__name__  # the class only, never openssl's bytes
    if failure:
        raise SystemExit(
            f"worker: SPINE_LOCAL_TSA_DIR names {named}, whose trial sign "
            f"failed ({failure}; the pin is {ca!r}) — a worker told to anchor "
            "refuses to run on a broken authority")
    return sign, None


def _log_beat(out: dict) -> None:
    """One line per beat, and the whole report only when something moved,
    failed or waits on a person — a heartbeat that printed it on every idle
    tick would bury the beat that mattered. Counts and ids of RECORDS,
    never a person.

    **AN IDLE BEAT PRINTS ONLY `kept`**: the elevated cards organ 9
    withheld, because ruling 75 says that count "is in every beat", and the
    terminal organ's `resolved` and `returned`, because a line without them
    "could not say whether the return leg ran at all" (`_terminal`, door
    4525 A3). An organ that did not run has no figure, so none is printed.
    Idle is read from the values (#2000): zeros, empties and the words in
    `quiet`, at any depth. Any other value is news, a word this function
    does not know included, and so is a count under `unconfigured` (the
    handoff's unsent pages) or that word beside an organ's counts (no
    on-call contact)."""
    quiet = (("anchoring", "on"), ("anchoring", "unconfigured"),
             ("reason", "window_open"))  # `_seal`'s; the page lane's by day

    def news(key, value) -> bool:
        if isinstance(value, dict):
            return any(news(k, v) for k, v in value.items())
        return bool(value) and (key, value) not in quiet

    interesting = {k: v for k, v in out.items()
                   if k != "errors" and v and not (
                       isinstance(v, dict) and set(v) <= {"unconfigured"})}
    if not out["errors"] and not news("", interesting):
        kept = {"terminal": ("resolved", "returned"),
                "workorder": ("elevated_withheld",)}
        interesting = {organ: {k: v for k, v in report.items()
                               if k in kept[organ]}
                       for organ, report in interesting.items()
                       if organ in kept}
        if not interesting:
            return
    log.info("beat: %s", json.dumps(
        {**interesting, **({"errors": out["errors"]} if out["errors"]
                           else {})}, default=str))


def _a_notice_stands_cut(conn, tenant_id: str) -> bool:
    """A notice still `dispatching` after a beat: a lost connection, a crash
    or an error cut its fan-out in the middle (or a second worker is in it)."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT EXISTS (SELECT 1 FROM spine.notices "
                    "WHERE tenant_id = %s AND state = 'dispatching')",
                    (tenant_id,))
        return cur.fetchone()[0]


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
    tenant_id = _require_canonical_tenant_id(tenant_id)
    conn = None
    try:
        while True:
            try:
                if conn is None:
                    conn = _connect(dsn, tenant_id)
                out = beat(conn, tenant_id=tenant_id, **seams)
                _log_beat(out)
                if once or _stop_requested():
                    return out
                # Page delivery's late round comes out of the pause, so that
                # it does not hold back the next beat's first texts: a new
                # emergency is found at the START of a beat, so it waits out
                # both passes and the pause. EXCEPT, while a notice stands cut
                # in the middle, what the round took before the dispatch: the
                # notice's rows moved only after that, and unless they stand
                # still for the whole minute `_resume_stranded` asks for, no
                # human can say "it is over".
                pause = interval
                try:
                    pages = out.get("page_delivery", {})
                    late = pages.get("late_seconds", 0)
                    early = pages.get("late_first_pass", 0)
                    if early and _a_notice_stands_cut(conn, tenant_id):
                        late -= early
                    pause -= late
                except Exception as exc:  # noqa: BLE001 — no answer, no proof
                    # The whole pause stays; the next beat meets what broke.
                    log.warning("beat: the next one waits its interval (%s)",
                                type(exc).__name__)
                # A STOP BETWEEN BEATS IS HONOURED NOW (door 4588 A1), and no
                # further beat runs: the mark stays the last completed one's.
                if _sleep_unless_stopped(max(0, pause)):
                    log.info("beat: stop requested between beats — exiting")
                    return out
            except WORLD as exc:
                log.warning("beat: the world failed (%s) — reconnecting "
                            "in %ss", type(exc).__name__, BACKOFF_SECONDS)
                _close_quietly(conn)
                conn = None
                if once:
                    raise
                # A STOP IN THE BACKOFF IS HONOURED (door 4564 A1): the
                # flag is read between slices and before the reconnect, so
                # a SIGTERM with the server down exits now, not once it
                # answers. No connection is open here; nothing is cut.
                if _sleep_unless_stopped(BACKOFF_SECONDS):
                    log.info("beat: stop requested during the reconnect "
                             "backoff — exiting")
                    return {}  # no beat ran
    finally:
        _close_quietly(conn)


def _install_signal_handlers() -> None:  # pragma: no cover
    def _handler(_signum, _frame):
        global _STOPPING
        _STOPPING = True
        log.info("beat: stop requested — finishing the current organ")
    signal.signal(signal.SIGTERM, _handler)
    signal.signal(signal.SIGINT, _handler)
    if hasattr(signal, "pthread_sigmask"):
        signal.pthread_sigmask(signal.SIG_UNBLOCK, {signal.SIGTERM, signal.SIGINT})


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
    if args.interval < 0:  # door 4603 A4: 0 beats without pause, as before
        ap.error(f"--interval must be 0 or more seconds, not {args.interval}")
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    # THE WIRES, FIRST (#502 slice 2): a port and nothing else, checked
    # before anything is read or connected, so a configuration that is not a
    # port refuses the boot naming its variable, and touches no database.
    sms, wires_line = assemble_wires(os.environ)
    _install_signal_handlers()
    dsn = os.environ["SPINE_DATABASE_URL"]
    tenant_id = _require_canonical_tenant_id(os.environ["SPINE_TENANT_ID"])
    # THE ANCHOR, SAID ALOUD LIKE THE CALENDAR (D-8), and FIRST: a local
    # test authority when one is named, the reason when not — and a named
    # one that is absent or cannot sign ends the boot inside
    # `assemble_signer` BEFORE any connection, so a broken authority never
    # touches the database. `None` is `beat`'s own default, so the
    # unconfigured campus runs exactly as it did before.
    sign, sign_reason = assemble_signer()
    if sign_reason:
        print(f"worker: anchoring unconfigured — {sign_reason}", flush=True)
    # THE PINNED AUTHORITY the terminal verifies an export against (D-7,
    # D-8; door 4460 A3; door 4470 A5; door 4465 A2): `SPINE_TSA_CA`, a PEM
    # path pinned out of band — else the local authority's own `ca.crt`,
    # said aloud — read ONCE inside `assemble_signer`, whose trial sign and
    # every later token answer to the same bytes (`sign.pin`); named but
    # unreadable, or refusing the trial token, ends the boot there, before
    # any connection. With no signer nothing anchors, so no export can
    # verify: the terminal is `unconfigured`, and a pin named anyway is
    # said aloud rather than silently unused.
    pin_named = os.environ.get("SPINE_TSA_CA")
    if sign is None and pin_named:
        print("worker: terminal unconfigured — SPINE_TSA_CA is set, but "
              "nothing anchors without SPINE_LOCAL_TSA_DIR, and an "
              "unanchored export cannot verify", flush=True)
    elif sign is not None and not pin_named:
        print("worker: SPINE_TSA_CA unset — the pin is the local "
              "authority's own "
              f"{os.path.join(os.environ['SPINE_LOCAL_TSA_DIR'], 'ca.crt')}"
              ", read once at boot", flush=True)
    trusted_ca_pem = sign.pin if sign is not None else None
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
        _close_quietly(conn)
    if window_reason:
        print(f"worker: calendar unconfigured — {window_reason}",
              flush=True)
    # THE WIRES, SAID ALOUD (#502 slice 2). No provider exists for either
    # seam (ruling 71: fakes disclosed as fakes, no real wire without his
    # word; 85: Twilio and the SES domain are his). With no port configured,
    # `run_forever` gets neither and the line is the one it always was; with
    # the loopback fake's port, the SMS seam is the loopback adapter, which
    # every SMS consumer uses (page delivery, the notice drive, the
    # ride-back), and email stays unconfigured.
    print(wires_line, flush=True)
    conn = _connect(dsn, tenant_id)
    try:
        understanding = assemble_understanding(conn, window_at=window_at)
    finally:
        _close_quietly(conn)
    run_forever(dsn, tenant_id=tenant_id, interval=args.interval,
                once=args.once, understanding=understanding,
                window_at=window_at, sign=sign, trusted_ca_pem=trusted_ca_pem,
                adapter=sms)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
