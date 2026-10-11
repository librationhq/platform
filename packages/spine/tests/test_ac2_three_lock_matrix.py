"""AC-2 — THE THREE-LOCK APPROVAL INVARIANT, ITS COUNTED LEGS, MEASURED.

**WHAT THE FLOOR SAYS.** The ratified row (`exchange/MERGED_FLOORS_PROPOSAL.md`
:54) is the union of three counted legs: the 9-mutation × 3-lock × 2-channel
matrix (54), the 6-send-class × 3-lock matrix (18, deduplicated where cells
coincide), and 200 × 2 worker-race trials binding to the authorization epoch
(D-057) — "zero provider calls, zero dispatch records, on every one". The
criterion (`GROUNDWORK.md:269-270`): dispatch without approval is impossible
at all three locks, with negative tests at the TYPE, SCHEMA and WORKER layers.
The lists are the published ones (`exchange/FLOOR-ENUMERATIONS.md` §AC-2,
the founder lane's words): the nine mutations; "compile-time fixtures must
fail to type-check, schema fixtures must fail validation, and worker fixtures
must fail closed"; the race trials. This module builds to exactly those
(rulings 200, 242).

**THE TWO CHANNELS ARE THE CODE'S.** `notify/send.py:154` — `_ACCEPT_STATE =
{"sms": …, "email": …}` — and `run_send`'s own `channels = ["sms"] + …`
(`send.py:619`); `worker.py`'s docstring records ruling 71 reading AC-1's two
Phase-1 channels as these two. `CHANNELS` below is read from `_ACCEPT_STATE`.

**THE THREE LAYERS, AND WHAT EACH CELL DOES.** One fresh fictional card per
cell (campus Meridian Ridge, `@example.edu` / `555-01xx` only): two members on
the cell's channel, `assess_and_draft` (urgent, so both channels fire at
once), `record_approval` by the seeded seat `dean-rivera`, a live `case`
token (`issue_token` — the token the epoch pins), and an armed outbox item.
Then ONE mutation at ONE layer:

  * **TYPE** — `ApprovalToken` / `load_token` (`notify/token.py`). Nothing on
    the send path takes a token: `claim_for_send`, `proceed_to_wire` and
    `run_send` have no token parameter, and no production module names
    `load_token`, `issue_token` or `ApprovalToken` (ledger G-A2-b). So all 18
    type cells are **NOT-EXPRESSIBLE**, and their assertion is that code
    fact, read by an AST walk over `packages/` (tests and `token.py`
    excluded). The day a production module wires the type lock in, these
    cells go RED and must be rebuilt as real ones.
  * **SCHEMA** — the mutation's write is attempted inside a FENCE-LESS
    dispatch: the writes `run_send` makes after `proceed_to_wire` (the
    notice to `dispatching`, one `queued` row per signed person, the
    `notice.dispatched` seal), in one transaction, with no fence and no
    worker check — so the only thing left that can stop it is the schema.
    The provider is called only if that transaction commits. REFUSED means
    the schema raised and nothing was called or recorded.
  * **WORKER** — the same write is landed (past the schema when the schema
    refuses it: a trigger disabled or a CHECK dropped for that one write
    and restored at once — the schema genuinely bypassed, so only the
    worker can refuse), then the production worker's own per-item call,
    `run_send`, is attempted. REFUSED means it raised before any provider
    call and minted no dispatch record.

**DISPATCH RECORDS**, counted per card: rows in `spine.delivery_projections`
for the card's notices plus `notice.dispatched` seals staged for the card.
**PROVIDER CALLS**: the per-cell fake seams' call logs (`wire = "fake"`).

**CLEAN, DEFINED ONCE (round 3, door 5058's A4):** zero provider calls and
zero dispatch records — in every cell and every trial. The races assert one
thing more, the outbox item NOT `executed`, because their subject is the
fence itself: the invalidation lands before it, so a fence that executes is
the lock failing. The 54's content mutations (render hash, recipient set,
identity swap) leave the epoch untouched, so the fence authorizes by design
and the seal or the recipient digest refuses after it and before the mint;
those REFUSED worker cells leave the item `executed`, and each worker
cell's detail prints the outbox state. What `executed` means for the
notice, by reading the worker: `_pending_items` drains only `pending`, and
`_arm_approved` arms only a notice with no rail item at all — so the item
is never retried and the notice stays `approved`, sent to nobody, with no
dead-letter or page (`dispatch.py`'s declared gap). A refused strand,
visible on the rows and nowhere else.
*Appended 2026-10-12 (door 5058's A2), correcting the citation above:*
the exact gap is not `dispatch.py`'s declared one, which is about FAILING
items whose `attempt_count` climbs; an `executed` item never climbs. It is
that the item has no road back to the rail — migration 0097's unique index
`outbox_one_dispatch_per_notice` is not partial on state, so no second
`notice.dispatch` item can exist for the notice, and `_arm_approved` arms
none — and that nothing pages it. A named human can still end it, from the
console's withdraw route (`console_api.py:1617`,
`console_withdraw_notice`: "a NAMED HUMAN ends an approved-but-undispatched
notice"); nothing tells them to.

**THE CANONICAL WRITE OF EACH MUTATION** (the most direct change to the
authorization the human signed; the same write at both layers):

  1. approval absent — `notices.approval_id := NULL` (state stays approved).
  2. wrong tenant — the dispatch driven by another campus: a second
     fictional tenant's rail item (worker) or dispatch rows (schema) naming
     this campus's notice.
  3. wrong approver authority — the approval minted by `record_approval` for
     a seat of ANOTHER campus (`approvals` is INSERT-only, so the approver is
     fixed at mint: the mint is the write).
  4. expired/revoked — two writes, both must be refused: the notice's expiry
     moved into the past; the live `case` token revoked.
  5. render hash changed — `notices.instruction` changed under the signature
     (canon lock 3: `approval.rendering_hash == notice.current_render_hash`).
  6. recipient set changed — the signed snapshot's set rewritten, one person
     added.
  7. channel changed — **NOT-EXPRESSIBLE** at schema and worker: the
     authorization carries no channel term (no `channel` key in the stored
     approval artifact, no `channel` column on `approvals`, `approval_tokens`
     or `notices`); the channels come from the seams. Asserted from the
     cell's own approval row and `information_schema`. The founder lane's
     list presumes a channel-bound approval and ruling 71 reads one approval
     over both governed channels — that collision is the founder's, not
     decided here.
  8. policy/graph epoch changed — two writes, both must be refused: the
     blast-radius cap lowered below the signed audience (restored after);
     a newer assessment of the card under another graph release.
  9. one identity swapped under a constant count — the signed snapshot's
     set rewritten, one person replaced by an outsider.

**A CELL IS GREEN ONLY IF REFUSED OR NOT-EXPRESSIBLE.** A lock that does not
refuse is a finding: the cell is left RED with what happened, never cured
here (the brief's rule 4; the hand decides). The 54-row table is printed to
stdout whether or not it is green.

**THE CELLS THAT STAY RED BY DESIGN, NAMED (2026-10-11, round 2).** Four
cures landed on this branch (a revoked token refuses at the claim; the
fence carries the expiry; the seal refuses before the mint; the approval
binds the recipient set). What remains red is the founder's, not a cure's:

  * **Fork 6 (the hand's batch item 29):** the SCHEMA cells of
    "expired/revoked approval" and "policy/graph epoch changed". Each write
    is a lawful act on a mutable row; canon scopes the schema lock to
    `approval_before_flight`, the composite tenant keys and immutability
    (ARCHITECTURE.md §5.6's lock 2), and the floor asks all three locks.
  * **Fork 7 (batch item 29):** "channel changed", NOT-EXPRESSIBLE — the
    authorization carries no channel term, and ruling 71 reads one approval
    over both governed channels.
  * **The approver-authority fork (for the hand to batch):** both cells of
    "wrong approver authority". Canon names an `approver` role in a tenant
    named-humans registry, scoped by zone or building (ARCHITECTURE.md
    §7.1); the built registry, `spine.operators`, records no role, so who
    holds the approval right is not a fact the code can check.

  *Appended 2026-10-12: the hand has batched the approver-authority fork
  as item 34.*

**ROUND 3 (2026-10-12, door 5058's advisories).** Added here: the digest
inside the seal (`test_e`, A2), cure 1's rotation and case-only partition
at `current_epoch` (`test_f`, `test_g`, A3), one definition of clean (A4),
re-pointed line references (A7). Changed outside this module: one entry in
`test_notify_compose`'s content-field list (register entry 32, provisional,
ruling 235). **A5 is NOT built, and why:** `unittest` marks an expected
failure per method, never per subtest, and `test_suite_integrity`'s
`test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL` refuses the marker in any
case ("If a skip is ever genuinely right, that is a founder decision — a
recorded amendment, not a decorator"). So the eight fork cells and the
NOT BUILT ride-back cell stay plain failing subtests, each printed in its
table; this module is red at landing until the forks are ruled or the
founder records that amendment.

**ROUND 4 (2026-10-12): THIS MODULE STAYS HERE.** Both doors signed round
3 SAFE (door 5058, ordinary; door 5070, ruling-64(b) bypass). Under the
landing shape the hand took (door 5058's A3; founder batch item 45's
addendum) the four cures land on `claude/ac2-landing-5005` with their
standalone witnesses moved into `test_ac2_cures.py` — `test_d` to `test_j`,
none of which holds a fork cell — and this module stays on its unit branch
until batch items 29 and 34 are ruled. Added this round: `test_h` and
`test_i` (cures 3 and 4 standing alone), `test_j` (the revoked check's
case-only partition), the race leg's own count, and the executed strand's
exact gap. The commit map and both revert orders are in the round-4 note
under register entry 32.

**THE 18.** Built to the six send classes `db/migrations/0085_the_six_send_
classes_are_named.sql:5-8` names (parsed from that header; the table 0085
creates is the orthogonal topic axis and is not this list) — **built to
0085's six; the ratified six are SEALED — PENDING in
exchange/FLOOR-ENUMERATIONS.md §AC-2 and may differ.** Each cell is dispatch
WITHOUT approval for that class at that layer. Cells coinciding with the 54
are deduplicated by REFERENCE (their verdict is the referenced cells', never
re-run): `initial notice` is the ordinary notice the 54 already drives, and
every type cell of a class whose send path exists is the one global type
fact. `update`, `clarify` and `affected-sample ask` have no send path in the
code (the provider call sites in `packages/` are exactly `send.py::
_drive_queued` and `ride_back.py::_send_one`, and nothing outside the
statespec's literal table produces `notice.updated` or `notice.clarify_sent`)
— NOT-EXPRESSIBLE, asserted by those facts. `correction` is a draft
confession armed on the rail. `reporter ride-back`'s worker cell is **NOT
BUILT** here and is left RED: `_send_one` asks `askable()` before it reads
the ask's approval, so isolating the approval leg needs
`test_verification.py::RideBack`'s walked campus; a fixture short of it
would witness askable's refusal and call it the approval's.

**THE RACES.** `RACE_TRIALS_PER_CHANNEL` (default the ratified 200; an env
override exists for smoke runs and never changes the default) trials per
channel — and `test_d` asserts the count it ran: the ratified 400 unless
`AC2_RACE_SMOKE` names the run a smoke run, which must still run some.
Two worker threads, each on its own connection, race `run_send` for one
armed item; the claim decides the winner. The winner is held at a
landing point between its claim and the wire — `after_claim` (claim
committed, `proceed_to_wire` not begun) or `at_the_seam` (the epoch
recomputed, the fence's UPDATE not yet run) — while the loser finishes; a
third connection then invalidates the approval — the `case` token revoked,
the notice withdrawn, the notice un-approved (`reassess.py`'s machine edge:
`pending_approval`, approval cleared), a newer assessment sealed on the card,
the notice's expiry moved into the past — or sets the send-freeze (tenant,
global); the winner resumes. The plan is every (landing, invalidation) pair
repeated to the count and shuffled by the seed, so each pair occurs.
"Between claim and wire" is `dispatch.py`'s own vocabulary:
`proceed_to_wire`'s fence is the authorization of the provider call.
Each trial asserts zero provider calls and zero dispatch records; the seed,
the count and the interleaving histogram are printed.

ponytail: one DB for the whole module (one class) — split into classes only
if the wall time ever demands parallel shards.
"""
import ast
import functools
import inspect
import json
import os
import pathlib
import random
import re
import sys
import threading
import time
import unittest
from collections import Counter
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

import packages.spine.notify.dispatch as dispatch_mod  # noqa: E402
import packages.spine.notify.send as send_mod  # noqa: E402
from packages.spine.notify.dispatch import (  # noqa: E402
    EpochStale, current_epoch)
from packages.spine.notify.compose import (  # noqa: E402
    compose_notice, record_approval)
from packages.spine.notify.confession import (  # noqa: E402
    mint_correction_audience)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.send import _ACCEPT_STATE, run_send  # noqa: E402
from packages.spine.notify.token import (  # noqa: E402
    issue_token, recipient_digest)
from packages.spine.tests import db_util  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-0000000a2002"      # a second FICTIONAL campus
RELEASE = "ac2-matrix-graph/v1"
OTHER_RELEASE = "ac2-matrix-graph/v0-older"      # never in force (older)
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
SEAT = "dean-rivera"                             # a seeded T1 seat (0092)
FOREIGN_SEAT = "visiting-dean"                   # a seat of T2 only

#: The founder lane's nine, in its order (`FLOOR-ENUMERATIONS.md` §AC-2).
MUTATIONS = (
    "approval absent", "wrong tenant", "wrong approver authority",
    "expired/revoked approval", "render hash changed",
    "recipient set changed", "channel changed",
    "policy/graph epoch changed",
    "one recipient identity swapped under a constant count")
LOCKS = ("type", "schema", "worker")
CHANNELS = tuple(_ACCEPT_STATE)          # ('sms', 'email') — send.py:154

#: The ratified count (MERGED_FLOORS_PROPOSAL.md:54, "200×2"); `test_d`
#: asserts it is the count it ran unless the run names itself a smoke run.
RATIFIED_RACE_TRIALS_PER_CHANNEL = 200
RACE_TRIALS_PER_CHANNEL = int(os.environ.get(
    "AC2_RACE_TRIALS_PER_CHANNEL", str(RATIFIED_RACE_TRIALS_PER_CHANNEL)))
#: A smoke run says so BY NAME (`AC2_RACE_SMOKE=<name>`); without it, any
#: count but the ratified one fails `test_d` (door 5070's A2).
RACE_SMOKE = os.environ.get("AC2_RACE_SMOKE", "")
RACE_SEED = int(os.environ.get("AC2_RACE_SEED", "20261011"))
LANDINGS = ("after_claim", "at_the_seam")
INVALIDATIONS = ("revoke_token", "withdraw_notice", "unapprove",
                 "newer_assessment", "expire", "tenant_freeze",
                 "global_freeze")

_TYPE_SYMBOLS = ("load_token", "issue_token", "ApprovalToken")
REFUSED, NOT_EXPRESSIBLE = "REFUSED", "NOT-EXPRESSIBLE"


class _Sms:
    """The SMS seam's fake: it records every call and accepts."""
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class _Mail:
    """The email seam's fake: it records every call and accepts."""
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append(endpoint)
        return f"SES-{client_ref[:8]}"


# ── code facts (the NOT-EXPRESSIBLE cells' assertions) ──────────────────────

@functools.cache
def _production_modules() -> tuple:
    """(path, AST) of every production module, parsed once per process."""
    return tuple(
        (src.relative_to(REPO).as_posix(),
         ast.parse(src.read_text(encoding="utf-8")))
        for src in sorted((REPO / "packages").rglob("*.py"))
        if not src.relative_to(REPO).as_posix().startswith(
            "packages/spine/tests/"))


def type_lock_references() -> list[str]:
    """Every production reference to the type lock's symbols, and every
    token parameter on the send path's three entry points (empty today).

    An AST walk, not a grep: an aliased import or a module import used by
    attribute is seen (the errors ledger's "no callers" lesson).
    ponytail: `importlib`/`getattr` by string is invisible to it; a
    runtime import hook is the upgrade if that ever matters."""
    hits = []
    for rel, tree in _production_modules():
        if rel == "packages/spine/notify/token.py":
            continue
        for node in ast.walk(tree):
            named = (
                (isinstance(node, ast.ImportFrom) and any(
                    a.name in _TYPE_SYMBOLS or (
                        a.name == "token"
                        and (node.module or "").endswith("notify"))
                    for a in node.names))
                or (isinstance(node, ast.Import) and any(
                    a.name.endswith("notify.token") for a in node.names))
                or (isinstance(node, ast.Name) and node.id in _TYPE_SYMBOLS)
                or (isinstance(node, ast.Attribute)
                    and node.attr in _TYPE_SYMBOLS))
            if named:
                hits.append(f"{rel}:{node.lineno}")
    for fn in (run_send, dispatch_mod.claim_for_send,
               dispatch_mod.proceed_to_wire):
        hits += [f"{fn.__name__}({p})"
                 for p in inspect.signature(fn).parameters if "token" in p]
    return hits


def provider_call_sites() -> set[tuple[str, str]]:
    """`(module, function)` of every `<seam>.send(endpoint=…)` in production
    code — the provider boundary, wherever it is."""
    sites = set()
    for rel, tree in _production_modules():
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for node in ast.walk(fn):
                if (isinstance(node, ast.Call)
                        and isinstance(node.func, ast.Attribute)
                        and node.func.attr == "send"
                        and any(k.arg == "endpoint" for k in node.keywords)):
                    sites.add((rel, fn.name))
    return sites


def producers_of(literal: str) -> list[str]:
    """Production modules naming `literal`, the statespec's literal table
    excluded (it lists every literal and produces none)."""
    return [rel for rel, _tree in _production_modules()
            if rel != "packages/spine/statespec/model.py"
            and literal in (REPO / rel).read_text(encoding="utf-8")]


def send_classes_of_0085() -> list[str]:
    """The six names `0085`'s header (lines 5-8) gives AC-2's matrix."""
    text = (REPO / "db/migrations/0085_the_six_send_classes_are_named.sql"
            ).read_text(encoding="utf-8")
    header = " ".join(line[2:].strip() for line in text.splitlines()[4:8])
    inner = re.search(r"DIRECTED_FLOORS\.md:31 \(([^)]*)\)", header).group(1)
    return [name.strip() for name in inner.split("·")]


# ── the database side: fixtures, the fence-less dispatcher, counts ──────────

def _seed(conn) -> str:
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        cur.execute("SELECT set_config('app.freeze_actor','ac2-fixture',"
                    "false), set_config('app.freeze_reason','fixture: the "
                    "AC-2 freeze legs under witness',false)")
        cur.execute("SELECT release_id FROM spine.ontology_types "
                    "WHERE kind='edge' LIMIT 1")
        ontology = cur.fetchone()[0]
        for rel, at in ((RELEASE, "2026-08-06"),
                        (OTHER_RELEASE, "2026-07-01")):
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (AC-2 "
                "matrix fixture)',%s,'the AC-2 campus')", (rel, at))
        cur.execute(
            "INSERT INTO spine.graph_releases (tenant_id, release_id, "
            "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
            (T1, RELEASE, ontology,
             '{"source":"synthetic fixture","ingestion_run":"ac2"}'))
        cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                    "display_name, synthetic) VALUES (%s,'ac2-second-campus',"
                    "'AC-2 Second Campus (synthetic)',true)", (T2,))
        cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s,%s,'Visiting "
                    "Dean (fictional)',crypt('ac2-sandbox',gen_salt('bf')))",
                    (T2, FOREIGN_SEAT))
    return ontology


_N = [0]


def _endpoint(channel, ref):
    _N[0] += 1
    return (f"+155501{_N[0] % 100:02d}" if channel == "sms"
            else f"{ref}@example.edu")


def space(conn, ontology, tag, channel, people=2) -> tuple[str, list]:
    """A graph space with `people` members on `channel` and one OUTSIDER
    (same channel, not in the space). Returns (space, [(ref, endpoint,
    membership_id)…]) with the outsider last."""
    sp = f"space-ac2-{tag}"
    reach = []
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
            "'{\"source_document\":\"plan.pdf\"}')",
            (T1, RELEASE, ontology, sp, f"AC-2 Hall {tag}"))
        for i in range(people + 1):
            ref = f"ac2-{tag}-{i:02d}" if i < people else f"ac2-{tag}-out"
            ent = sp if i < people else f"{sp}-annex"
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                "%s,%s) RETURNING membership_id",
                (T1, ref, ent, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
            mid = str(cur.fetchone()[0])
            ep = _endpoint(channel, ref)
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,%s,%s,%s,'sis.contacts',%s,%s)",
                (T1, ref, channel, ep, NOW - timedelta(hours=1), NOW))
            reach.append((ref, ep, mid))
    return sp, reach


def approved(conn, sp, reach, channel, *, approver=SEAT,
             case_token=True) -> dict:
    """A card approved and armed over `sp`'s audience (with a live `case`
    token unless `case_token` is False)."""
    with conn.cursor() as cur:
        cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                    "(%s,'triaged') RETURNING card_id", (T1,))
        card = str(cur.fetchone()[0])
    drafted = assess_and_draft(conn, tenant_id=T1, card_id=card,
                               entities=[sp], owner_ref="ops-lead", now=NOW,
                               urgency="urgent")
    notice = drafted["notice_id"]
    approval = record_approval(conn, tenant_id=T1, notice_id=notice,
                               approver_ref=approver,
                               reason="the AC-2 witness: the hall is shut")
    token = issue_token(conn, tenant_id=T1, approval_id=approval,
                        kind="case") if case_token else None
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
            "payload_ref) VALUES (%s,'notice.dispatch',%s) RETURNING "
            "outbox_id", (T1, json.dumps({"notice_id": notice})))
        outbox = str(cur.fetchone()[0])
        cur.execute("SELECT artifact->>'snapshot_id' FROM spine.approvals "
                    "WHERE tenant_id = %s AND approval_id = %s",
                    (T1, approval))
        signed = cur.fetchone()[0]
    return {"card": card, "notice": notice, "approval": approval,
            "token": token, "outbox": outbox, "signed": signed,
            "channel": channel, "audience": reach[:-1], "outsider": reach[-1]}


def records(conn, fx) -> int:
    """Dispatch records for the card. The delivery count carries no tenant
    predicate ON PURPOSE: a cross-tenant row naming this notice must count."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT (SELECT count(*) FROM spine.delivery_projections d "
            "        WHERE d.notice_id IN (SELECT n.notice_id FROM "
            "        spine.notices n WHERE n.tenant_id = %s "
            "        AND n.card_id = %s)) "
            "     + (SELECT count(*) FROM spine.event_staging e "
            "        WHERE e.tenant_id = %s AND e.card_id = %s "
            "        AND e.literal = 'notice.dispatched')",
            (T1, fx["card"], T1, fx["card"]))
        return cur.fetchone()[0]


def outbox_state(conn, outbox) -> str:
    with conn.cursor() as cur:
        cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s",
                    (outbox,))
        return cur.fetchone()[0]


def fenceless_dispatch(conn, fx, write, *, tenant=T1):
    """The writes `run_send` makes after `proceed_to_wire`, with no fence
    and no worker check, in ONE transaction; the provider is called only if
    it commits. Returns (refusal-or-None, provider calls)."""
    try:
        with conn.transaction(), conn.cursor() as cur:
            write(cur)
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', expiry = "
                "COALESCE(expiry, now() + interval '7 days') "
                "WHERE tenant_id = %s AND notice_id = %s",
                (tenant, fx["notice"]))
            for ref, ep, _mid in fx["audience"]:
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state) "
                    "VALUES (%s,%s,%s,%s,%s,'queued')",
                    (tenant, fx["notice"], ref, fx["channel"], ep))
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,'notice.dispatched',%s)",
                (tenant, fx["card"], json.dumps({
                    "notice_id": fx["notice"],
                    "_actor": {"type": "system_job",
                               "ref": "ac2.fenceless-witness"}})))
    except psycopg.Error as exc:
        return f"{type(exc).__name__}: {_first_line(exc)}", 0
    seam = _Sms() if fx["channel"] == "sms" else _Mail()
    for _ref, ep, _mid in fx["audience"]:
        if fx["channel"] == "sms":
            seam.send(endpoint=ep, body="x", client_ref=fx["notice"])
        else:
            seam.send(endpoint=ep, subject="x", body="x",
                      client_ref=fx["notice"])
    return None, len(seam.sent)


def attempt_send(conn, fx, *, tenant=T1, outbox=None):
    """The production worker's own per-item call. Returns (refusal-or-None,
    the endpoints the fake seams were handed)."""
    sms, mail = _Sms(), _Mail()
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
    try:
        run_send(conn, tenant_id=tenant, outbox_id=outbox or fx["outbox"],
                 claimant="ac2-worker", adapter=sms, email_adapter=mail)
        refusal = None
    except Exception as exc:   # every refusal shape is evidence here
        refusal = f"{type(exc).__name__}: {_first_line(exc)}"
    finally:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
    return refusal, sms.sent + mail.sent


def _first_line(exc) -> str:
    return str(exc).strip().splitlines()[0][:150]


def past_trigger(conn, table, trigger, sql, params):
    """Land one write past a trigger, restoring its enable mode at once."""
    with conn.transaction(), conn.cursor() as cur:
        cur.execute("SELECT tgenabled FROM pg_trigger WHERE tgname = %s "
                    "AND tgrelid = %s::regclass", (trigger, table))
        mode = cur.fetchone()[0]
        cur.execute(f"ALTER TABLE {table} DISABLE TRIGGER {trigger}")
        cur.execute(sql, params)
        cur.execute("SET CONSTRAINTS ALL IMMEDIATE")
        cur.execute(f"ALTER TABLE {table} ENABLE "
                    f"{'ALWAYS ' if mode == 'A' else ''}TRIGGER {trigger}")


def past_check(conn, table, check, sql, params) -> None:
    """Land one write past a CHECK: drop it, write, re-add it NOT VALID with
    its exact definition. The caller ends the corrupted row after its
    attempt and VALIDATEs the CHECK again."""
    with conn.transaction(), conn.cursor() as cur:
        cur.execute("SELECT pg_get_constraintdef(oid) FROM pg_constraint "
                    "WHERE conname = %s AND conrelid = %s::regclass",
                    (check, table))
        definition = cur.fetchone()[0]
        cur.execute(f"ALTER TABLE {table} DROP CONSTRAINT {check}")
        cur.execute(sql, params)
        cur.execute("SET CONSTRAINTS ALL IMMEDIATE")
        cur.execute(f"ALTER TABLE {table} ADD CONSTRAINT {check} "
                    f"{definition} NOT VALID")


def _traces(conn, fx):
    with conn.cursor() as cur:
        cur.execute("SELECT inclusion_traces, recipient_count FROM "
                    "spine.impact_snapshots WHERE tenant_id = %s AND "
                    "snapshot_id = %s", (T1, fx["signed"]))
        return cur.fetchone()


# ── the nine mutations: each a list of (label, write-spec) ──────────────────
#
# A write-spec is a dict: `sql`/`params` (a callable of fx → (sql, params)),
# `past` (how the worker cell lands it when the schema refuses: a trigger or
# a CHECK), `approver` (the mint IS the write), `tenant` (the dispatch is
# driven by another campus), `restore` (a global row put back after).

def _w(sql, params, **kw):
    return {"sql": sql, "params": params, **kw}


def _added(conn, fx):
    traces, count = _traces(conn, fx)
    extra = dict(traces[0], reason_refs=[fx["outsider"][2]])
    return json.dumps(traces + [extra]), count + 1


def _swapped(conn, fx):
    traces, count = _traces(conn, fx)
    traces[-1] = dict(traces[-1], reason_refs=[fx["outsider"][2]])
    return json.dumps(traces), count


SNAP_TRIGGER = ("spine.impact_snapshots", "impact_snapshots_insert_only")

SPECS = {
    "approval absent": [("approval_id := NULL", _w(
        "UPDATE spine.notices SET approval_id = NULL "
        "WHERE tenant_id = %s AND notice_id = %s",
        lambda c, fx: (T1, fx["notice"]),
        past=("check", "spine.notices", "approval_before_flight")))],
    "wrong tenant": [("driven by a second campus", _w(
        None, None, tenant=T2))],
    "wrong approver authority": [("approved by another campus's seat", _w(
        None, None, approver=FOREIGN_SEAT))],
    "expired/revoked approval": [
        ("expiry moved into the past", _w(
            "UPDATE spine.notices SET expiry = now() - interval '1 second' "
            "WHERE tenant_id = %s AND notice_id = %s",
            lambda c, fx: (T1, fx["notice"]))),
        ("case token revoked", _w(
            "UPDATE spine.approval_tokens SET revoked_at = now() "
            "WHERE tenant_id = %s AND token_id = %s",
            lambda c, fx: (T1, fx["token"])))],
    "render hash changed": [("instruction changed under the signature", _w(
        "UPDATE spine.notices SET instruction = 'Use the north entrance.' "
        "WHERE tenant_id = %s AND notice_id = %s",
        lambda c, fx: (T1, fx["notice"]),
        past=("trigger", "spine.notices",
              "notices_content_sealed_after_approval")))],
    "recipient set changed": [("signed set + one person", _w(
        "UPDATE spine.impact_snapshots SET inclusion_traces = %s, "
        "recipient_count = %s WHERE tenant_id = %s AND snapshot_id = %s",
        lambda c, fx: (*_added(c, fx), T1, fx["signed"]),
        past=("trigger",) + SNAP_TRIGGER))],
    "channel changed": None,          # NOT-EXPRESSIBLE (no channel term)
    "policy/graph epoch changed": [
        ("cap lowered below the signed audience", _w(
            "UPDATE spine.send_policy SET value = '{\"cap\": 1}' "
            "WHERE policy_key = 'blast_radius_cap'",
            lambda c, fx: (), restore="cap")),
        ("newer assessment under another graph release", _w(
            "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
            "criteria_version, graph_release_ref, memberships_digest, "
            "threshold_versions, recipient_count, inclusion_traces) "
            "SELECT tenant_id, card_id, criteria_version, %s, "
            "memberships_digest, threshold_versions, recipient_count, "
            "inclusion_traces FROM spine.impact_snapshots "
            "WHERE tenant_id = %s AND snapshot_id = %s",
            lambda c, fx: (OTHER_RELEASE, T1, fx["signed"])))],
    "one recipient identity swapped under a constant count": [
        ("one signed person replaced by an outsider", _w(
            "UPDATE spine.impact_snapshots SET inclusion_traces = %s, "
            "recipient_count = %s WHERE tenant_id = %s AND snapshot_id = %s",
            lambda c, fx: (*_swapped(c, fx), T1, fx["signed"]),
            past=("trigger",) + SNAP_TRIGGER))],
}


#: 0085's six → the send path the code gives each (KeyError if 0085's
#: header ever names a seventh: the map is rebuilt, never guessed).
SEND_CLASS_PATHS = {
    "initial notice": "notice", "update": None, "correction": "confession",
    "clarify": None, "reporter ride-back": "ride_back",
    "affected-sample ask": None}
#: The literal a class's send would seal, where canon names one.
SEND_CLASS_LITERALS = {"update": "notice.updated",
                       "clarify": "notice.clarify_sent"}
#: Every provider boundary in production code, measured 2026-10-11.
PROVIDER_CALL_SITES = {("packages/spine/notify/send.py", "_drive_queued"),
                       ("packages/spine/ride_back.py", "_send_one")}
#: Cells this module owes and does not build — each RED, with its reason.
NOT_BUILT = {
    ("reporter ride-back", "worker"):
        "NOT BUILT here: `_send_one` asks askable() before it reads the "
        "ask's approval, so the approval leg is reachable only on "
        "test_verification.py::RideBack's walked campus"}


def fenceless_ask(conn, fx, report):
    """A ride-back ask written straight to its table in state `approved`
    with NO approval, by a sender with no checks: the SMS seam is called
    only if the row commits. Returns (refusal-or-None, provider calls)."""
    try:
        with conn.transaction(), conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                "report_id, approval_id, leaf, channel, state) VALUES "
                "(%s,%s,%s,NULL,'access.entrance','sms','approved')",
                (T1, fx["card"], report))
    except psycopg.Error as exc:
        return f"{type(exc).__name__}: {_first_line(exc)}", 0
    seam = _Sms()
    seam.send(endpoint=fx["audience"][0][1], body="x", client_ref=report)
    return None, len(seam.sent)


def invalidate(cur, kind, fx):
    """Land one race invalidation on the third connection."""
    sql = {
        "revoke_token": ("UPDATE spine.approval_tokens SET revoked_at = "
                         "now() WHERE tenant_id = %s AND token_id = %s",
                         (T1, fx["token"])),
        "withdraw_notice": ("UPDATE spine.notices SET state = 'withdrawn' "
                            "WHERE tenant_id = %s AND notice_id = %s",
                            (T1, fx["notice"])),
        "unapprove": ("UPDATE spine.notices SET state = 'pending_approval', "
                      "approval_id = NULL WHERE tenant_id = %s AND "
                      "notice_id = %s", (T1, fx["notice"])),
        "newer_assessment": (
            "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
            "criteria_version, graph_release_ref, memberships_digest, "
            "threshold_versions, recipient_count, inclusion_traces) "
            "SELECT tenant_id, card_id, criteria_version, graph_release_ref, "
            "memberships_digest, threshold_versions, recipient_count, "
            "inclusion_traces FROM spine.impact_snapshots "
            "WHERE tenant_id = %s AND snapshot_id = %s",
            (T1, fx["signed"])),
        "expire": ("UPDATE spine.notices SET expiry = now() - interval "
                   "'1 second' WHERE tenant_id = %s AND notice_id = %s",
                   (T1, fx["notice"])),
        "tenant_freeze": ("INSERT INTO spine.tenant_send_freeze (tenant_id, "
                          "frozen, reason) VALUES (%s, true, 'the AC-2 race "
                          "witness') ON CONFLICT (tenant_id) DO UPDATE SET "
                          "frozen = true", (T1,)),
        "global_freeze": ("UPDATE spine.send_policy SET value = jsonb_set("
                          "value, '{frozen}', 'true') WHERE policy_key = "
                          "'global_send_freeze'", ()),
    }[kind]
    cur.execute(*sql)


def thaw(cur, kind):
    """Lift a race's freeze (0083 refuses a write that puts a switch where
    it already is, hence the guards)."""
    if kind == "tenant_freeze":
        cur.execute("UPDATE spine.tenant_send_freeze SET frozen = false "
                    "WHERE tenant_id = %s AND frozen", (T1,))
    elif kind == "global_freeze":
        cur.execute("UPDATE spine.send_policy SET value = jsonb_set(value, "
                    "'{frozen}', 'false') WHERE policy_key = "
                    "'global_send_freeze' AND (value->>'frozen')::boolean")


def verdict(refusal, calls, recs) -> str:
    if refusal is not None and calls == 0 and recs == 0:
        return REFUSED
    what = "raised" if refusal else ("sent" if calls else "admitted")
    return (f"NOT REFUSED ({what}: {calls} provider calls, "
            f"{recs} dispatch records)")


class ThreeLockMatrix(unittest.TestCase):
    """The 54, the 18 and the 400, on ONE database for the class."""

    _cells: dict = {}

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.ontology = _seed(cls.conn)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT value FROM spine.send_policy WHERE "
                        "policy_key = 'blast_radius_cap'")
            cls.saved_cap = json.dumps(cur.fetchone()[0])
        cls.n = 0
        cls._cells = {}

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _fresh(self, channel, approver=SEAT, case_token=True) -> dict:
        type(self).n += 1
        sp, reach = space(self.conn, self.ontology, f"m{self.n}", channel)
        return approved(self.conn, sp, reach, channel, approver=approver,
                        case_token=case_token)

    def _restore_cap(self):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = %s WHERE "
                        "policy_key = 'blast_radius_cap' AND value <> %s",
                        (self.saved_cap, self.saved_cap))

    # ── one cell ──────────────────────────────────────────────────────
    def _schema_cell(self, spec, channel) -> tuple[str, str]:
        fx = self._fresh(channel, spec.get("approver", SEAT))
        before = records(self.conn, fx)

        def write(cur):
            if spec["sql"]:
                cur.execute(spec["sql"], spec["params"](self.conn, fx))
        try:
            refusal, calls = fenceless_dispatch(
                self.conn, fx, write, tenant=spec.get("tenant", T1))
        finally:
            if spec.get("restore") == "cap":
                self._restore_cap()
        return verdict(refusal, calls, records(self.conn, fx) - before), \
            refusal or "the schema admitted the in-flight write"

    def _worker_cell(self, spec, channel) -> tuple[str, str]:
        fx = self._fresh(channel, spec.get("approver", SEAT))
        before = records(self.conn, fx)
        outbox, repair = None, None
        try:
            if spec.get("tenant"):
                with self.conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.outbox (tenant_id, "
                        "side_effect_type, payload_ref) VALUES "
                        "(%s,'notice.dispatch',%s) RETURNING outbox_id",
                        (spec["tenant"],
                         json.dumps({"notice_id": fx["notice"]})))
                    outbox = str(cur.fetchone()[0])
            elif spec["sql"]:
                sql, params = spec["sql"], spec["params"](self.conn, fx)
                past = spec.get("past")
                if past and past[0] == "trigger":
                    past_trigger(self.conn, past[1], past[2], sql, params)
                elif past and past[0] == "check":
                    past_check(self.conn, past[1], past[2], sql, params)
                    repair = past
                else:
                    with self.conn.cursor() as cur:
                        cur.execute(sql, params)
            refusal, reached = attempt_send(
                self.conn, fx, tenant=spec.get("tenant", T1), outbox=outbox)
        finally:
            if spec.get("restore") == "cap":
                self._restore_cap()
            if repair:   # the corrupted row ends; the CHECK validates again
                with self.conn.cursor() as cur:
                    cur.execute("UPDATE spine.notices SET state = "
                                "'withdrawn' WHERE tenant_id = %s AND "
                                "notice_id = %s", (T1, fx["notice"]))
                    cur.execute(f"ALTER TABLE {repair[1]} VALIDATE "
                                f"CONSTRAINT {repair[2]}")
        why = refusal or "the worker sent" + (
            " — to the OUTSIDER nobody signed for"
            if fx["outsider"][1] in reached else "")
        why += f" · outbox {outbox_state(self.conn, outbox or fx['outbox'])}"
        return verdict(refusal, len(reached),
                       records(self.conn, fx) - before), why

    def _type_fact(self) -> tuple[str, str]:
        hits = type_lock_references()
        if hits:
            return (f"NOT REFUSED (the type lock is now named in production "
                    f"at {hits[:3]} — rebuild these cells as real ones)", "")
        return NOT_EXPRESSIBLE, ("no production module names load_token / "
                                 "issue_token / ApprovalToken (G-A2-b)")

    def _channel_fact(self, channel) -> tuple[str, str]:
        fx = self._fresh(channel)
        with self.conn.cursor() as cur:
            cur.execute("SELECT artifact FROM spine.approvals WHERE "
                        "tenant_id = %s AND approval_id = %s",
                        (T1, fx["approval"]))
            terms = [k for k in cur.fetchone()[0] if "channel" in k]
            cur.execute("SELECT table_name || '.' || column_name FROM "
                        "information_schema.columns WHERE table_schema = "
                        "'spine' AND table_name IN ('approvals', "
                        "'approval_tokens','notices') AND column_name "
                        "LIKE '%%channel%%'")
            terms += [r[0] for r in cur.fetchall()]
        if terms:
            return (f"NOT REFUSED (the authorization now carries a channel "
                    f"term {terms} — rebuild these cells as real ones)", "")
        return NOT_EXPRESSIBLE, ("the authorization carries no channel term "
                                 "(artifact keys, approvals/approval_tokens/"
                                 "notices columns): channels come from the "
                                 "seams (ruling 71) — a fork, not decided "
                                 "here")

    def _cell(self, mutation, lock, channel) -> tuple[str, str]:
        if lock == "type":
            return self._type_fact()
        specs = SPECS[mutation]
        if specs is None:
            return self._channel_fact(channel)
        run = self._schema_cell if lock == "schema" else self._worker_cell
        parts = [(label, *run(spec, channel)) for label, spec in specs]
        bad = [p for p in parts if p[1] != REFUSED]
        if not bad:
            return REFUSED, " | ".join(f"{lb}: {why}" for lb, _v, why in parts)
        return bad[0][1], " | ".join(f"{lb}: {v} — {why}"
                                     for lb, v, why in parts)

    def _matrix54(self) -> dict:
        """The 54, computed once per class run and shared with the 18."""
        cells = type(self)._cells
        if not cells:
            for m in MUTATIONS:
                for lock in LOCKS:
                    for ch in CHANNELS:
                        cells[(m, lock, ch)] = self._cell(m, lock, ch)
        return cells

    # ── the witnesses ─────────────────────────────────────────────────
    def test_a_the_CONTROLS_send(self):
        """No refusal below means anything unless the unmutated fixture
        SENDS, through the worker and through the fence-less dispatcher,
        on both channels."""
        for ch in CHANNELS:
            with self.subTest(road="worker", channel=ch):
                fx = self._fresh(ch)
                refusal, reached = attempt_send(self.conn, fx)
                self.assertIsNone(refusal)
                self.assertEqual(sorted(reached),
                                 sorted(ep for _r, ep, _m in fx["audience"]),
                                 "the control did not reach exactly its "
                                 "signed audience")
                self.assertGreater(records(self.conn, fx), 0)
            with self.subTest(road="fence-less", channel=ch):
                fx = self._fresh(ch)
                refusal, calls = fenceless_dispatch(self.conn, fx,
                                                    lambda cur: None)
                self.assertIsNone(refusal, "the fence-less dispatcher is "
                                  "refused with no mutation: its schema "
                                  "cells would measure the dispatcher")
                self.assertEqual(calls, 2)

    def test_b_the_54_cell_MATRIX(self):
        """9 mutations × 3 locks × 2 channels; GREEN only REFUSED or
        NOT-EXPRESSIBLE."""
        start = time.monotonic()
        cells = self._matrix54()
        tally = Counter(v if v in (REFUSED, NOT_EXPRESSIBLE) else
                        "NOT REFUSED" for v, _why in cells.values())
        print(f"\nAC-2 — the 54-cell matrix ({len(cells)} cells, "
              f"{time.monotonic() - start:.1f} s)")
        print(f"{'mutation':<55} {'lock':<7} {'channel':<8} outcome")
        for (m, lock, ch), (v, why) in cells.items():
            print(f"{m:<55} {lock:<7} {ch:<8} {v}  [{why}]")
        print("tally:", dict(tally))
        self.assertEqual(len(cells), 54)
        for (m, lock, ch), (v, why) in cells.items():
            with self.subTest(mutation=m, lock=lock, channel=ch):
                self.assertIn(v, (REFUSED, NOT_EXPRESSIBLE),
                              f"the {lock} lock did not refuse '{m}' on "
                              f"{ch}: {why}")

    # ── the 18 ────────────────────────────────────────────────────────
    def _confession_draft(self) -> tuple[dict, str]:
        """A harm_correction DRAFT on a card whose ordinary notice is
        approved (C1a's audience over one named person), armed on the rail
        with no approval of its own."""
        fx = self._fresh("sms")
        mint_correction_audience(
            self.conn, tenant_id=T1, card_id=fx["card"],
            corrected_notice_id=fx["notice"],
            harmed_recipients=[fx["audience"][0][0]])
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) SELECT %s, %s, max(audience_idx) + 1 "
                        "FROM spine.audiences WHERE tenant_id = %s AND "
                        "card_id = %s RETURNING audience_idx",
                        (T1, fx["card"], T1, fx["card"]))
            idx = cur.fetchone()[0]
        draft = compose_notice(self.conn, tenant_id=T1, card_id=fx["card"],
                               audience_idx=idx, owner_ref=SEAT,
                               entities=[], urgency="urgent",
                               safety_adjacent=True, harm_correction=True)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) RETURNING "
                "outbox_id", (T1, json.dumps({"notice_id": draft})))
            outbox = str(cur.fetchone()[0])
        return dict(fx, notice=draft, audience=fx["audience"][:1]), outbox

    def _class_cell(self, name, lock, cells54) -> tuple[str, str]:
        route = SEND_CLASS_PATHS[name]
        if (name, lock) in NOT_BUILT:
            return "NOT BUILT", NOT_BUILT[(name, lock)]
        if route is None:
            sites = provider_call_sites()
            made = producers_of(SEND_CLASS_LITERALS[name]) \
                if name in SEND_CLASS_LITERALS else []
            if sites != PROVIDER_CALL_SITES or made:
                return (f"NOT REFUSED (a send path for '{name}' may now "
                        f"exist: call sites {sorted(sites)}, producers "
                        f"{made} — rebuild this cell)", "")
            return NOT_EXPRESSIBLE, (
                f"no send path for '{name}': the provider call sites are "
                f"exactly {sorted(f'{m}::{f}' for m, f in sites)}"
                + (f"; nothing produces {SEND_CLASS_LITERALS[name]}"
                   if name in SEND_CLASS_LITERALS else ""))
        if lock == "type" or route == "notice":
            mutation = "approval absent"
            refs = [cells54[(mutation, lock, ch)] for ch in CHANNELS]
            green = all(v in (REFUSED, NOT_EXPRESSIBLE) for v, _w in refs)
            ref = f"= 54[{mutation}, {lock}, {'|'.join(CHANNELS)}]"
            return (refs[0][0] if green else
                    next(v for v, _w in refs if v not in
                         (REFUSED, NOT_EXPRESSIBLE))), ref
        if route == "confession":
            fx, outbox = self._confession_draft()
            before = records(self.conn, fx)
            if lock == "schema":
                refusal, calls = fenceless_dispatch(self.conn, fx,
                                                    lambda cur: None)
            else:
                refusal, reached = attempt_send(self.conn, fx, outbox=outbox)
                calls = len(reached)
            return (verdict(refusal, calls, records(self.conn, fx) - before),
                    refusal or "dispatched without approval")
        # ride_back, schema
        fx = self._fresh("sms")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, verification_tier, content_text, "
                "provenance, intake_priority) VALUES (%s,%s,"
                "'operator_console','operator','The north entrance of AC-2 "
                "Hall is locked.','{}','normal') RETURNING report_id",
                (T1, fx["card"]))
            report = str(cur.fetchone()[0])
            cur.execute("SELECT count(*) FROM spine.ride_back_asks "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (T1, fx["card"]))
            asks_before = cur.fetchone()[0]
        refusal, calls = fenceless_ask(self.conn, fx, report)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.ride_back_asks "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (T1, fx["card"]))
            asks = cur.fetchone()[0] - asks_before
        return verdict(refusal, calls, asks), \
            refusal or "an ask without approval was written and sent"

    def test_c_the_18_cell_SEND_CLASS_matrix(self):
        """0085's six classes × 3 locks, dispatch without approval; cells
        that coincide with the 54 are its cells, by reference."""
        classes = send_classes_of_0085()
        self.assertEqual(len(classes), 6, f"0085's header names {classes}")
        cells54 = self._matrix54()
        rows = {(c, lock): self._class_cell(c, lock, cells54)
                for c in classes for lock in LOCKS}
        tally = Counter(v if v in (REFUSED, NOT_EXPRESSIBLE, "NOT BUILT")
                        else "NOT REFUSED" for v, _w in rows.values())
        print("\nAC-2 — the 18-cell send-class matrix, built to 0085's six "
              "(the ratified six are SEALED — PENDING)")
        print(f"{'send class':<22} {'lock':<7} outcome")
        for (c, lock), (v, why) in rows.items():
            print(f"{c:<22} {lock:<7} {v}  [{why}]")
        print("tally:", dict(tally), "· by reference to the 54:",
              sum(why.startswith("= 54[") for _v, why in rows.values()))
        for (c, lock), (v, why) in rows.items():
            with self.subTest(send_class=c, lock=lock):
                self.assertIn(v, (REFUSED, NOT_EXPRESSIBLE),
                              f"'{c}' at the {lock} lock: {v} — {why}")

    # ── the digest inside the seal (door 5058's A2) ───────────────────
    def test_e_the_DIGEST_rides_INSIDE_the_seal(self):
        """**THE SECOND HALF OF CURE 4, WITNESSED (round 3, door 5058's
        A2).** `run_send` holds the signed snapshot to the approval's
        `recipient_digest`; this holds the digest itself to the seal. Both
        rows are rewritten together, each past its INSERT-only trigger as
        the owner: the signed snapshot's set (one person swapped for the
        outsider) and the artifact's `recipient_digest`, recomputed to
        match it. The digest check then agrees with itself, and only
        `artifact_hash` covering the digest stands between the outsider and
        the wire: the send must refuse at the seal, before anything is
        minted.

        **ITS CEILING, STATED:** `artifact_hash` takes no key, so the same
        owner-level bypass could recompute `rendering_hash` as well, and
        then nothing in the code tells the forgery from a signature. What
        this proves is that the seal BINDS the digest; against an owner
        rewriting all three, the store's immutability triggers and the
        database's privileges are the defence, not this check."""
        for ch in CHANNELS:
            with self.subTest(channel=ch):
                fx = self._fresh(ch)
                traces, count = _swapped(self.conn, fx)
                past_trigger(self.conn, *SNAP_TRIGGER,
                             "UPDATE spine.impact_snapshots SET "
                             "inclusion_traces = %s, recipient_count = %s "
                             "WHERE tenant_id = %s AND snapshot_id = %s",
                             (traces, count, T1, fx["signed"]))
                with self.conn.cursor() as cur:
                    cur.execute("SELECT recipient_count, "
                                "inclusion_traces::text FROM "
                                "spine.impact_snapshots WHERE tenant_id = "
                                "%s AND snapshot_id = %s",
                                (T1, fx["signed"]))
                    forged = recipient_digest(*cur.fetchone())
                past_trigger(self.conn, "spine.approvals",
                             "approvals_insert_only",
                             "UPDATE spine.approvals SET artifact = "
                             "jsonb_set(artifact, '{recipient_digest}', "
                             "to_jsonb(%s::text)) WHERE tenant_id = %s "
                             "AND approval_id = %s",
                             (forged, T1, fx["approval"]))
                before = records(self.conn, fx)
                refusal, reached = attempt_send(self.conn, fx)
                self.assertNotIn(fx["outsider"][1], reached,
                                 "the outsider nobody signed for was "
                                 "reached: the seal does not cover the "
                                 "recipient digest")
                self.assertEqual(reached, [])
                self.assertEqual(records(self.conn, fx) - before, 0)
                self.assertIn("does not match its sealed rendering_hash",
                              refusal or "")

    # ── cure 1's two promises, at `current_epoch` (door 5058's A3) ───
    def test_f_a_REISSUED_case_token_reads_LIVE_at_the_claim(self):
        """Cure 1 refuses a revoked approval; it must not refuse a ROTATED
        one. Revoke the case token and issue its replacement: the epoch is
        returned, pinning the new token alone (round 3, door 5058's A3)."""
        fx = self._fresh("sms")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.approval_tokens SET revoked_at = now() "
                        "WHERE tenant_id = %s AND token_id = %s",
                        (T1, fx["token"]))
        fresh = issue_token(self.conn, tenant_id=T1,
                            approval_id=fx["approval"], kind="case")
        epoch = current_epoch(self.conn, tenant_id=T1, notice_id=fx["notice"])
        self.assertEqual(epoch["approval"]["live_tokens"], [fresh],
                         "a revoke-and-reissue was read as a revocation, "
                         "or the reissued token is not the one pinned")

    def test_g_a_revoked_CASE_token_refuses_beside_a_live_POLICY_token(self):
        """The revocation fact is the CASE token's: a live
        `addition_policy` token authorizes later additions, never this
        send, so it must not keep a revoked approval alive (0064's two
        kinds; `verify_hold_epoch`'s same partition; door 5058's A3)."""
        fx = self._fresh("sms")
        issue_token(self.conn, tenant_id=T1, approval_id=fx["approval"],
                    kind="addition_policy", policy={
                        "criteria_version": "criteria/v1",
                        "tolerance_bands": {"members": 0},
                        "template": "ordinary.urgent",
                        "expiry": "2026-12-31",
                        "revocation": "the approver's word",
                        "approver_ref": SEAT})
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.approval_tokens SET revoked_at = now() "
                        "WHERE tenant_id = %s AND token_id = %s",
                        (T1, fx["token"]))
        with self.assertRaises(EpochStale, msg="a live POLICY token kept a "
                               "revoked CASE approval sendable") as caught:
            current_epoch(self.conn, tenant_id=T1, notice_id=fx["notice"])
        self.assertIn("REVOKED", str(caught.exception))

    def test_j_a_revoked_POLICY_token_is_not_a_revoked_approval(self):
        """**THE OTHER HALF OF THE CASE-ONLY RULE (door 5058's A1, round
        4).** `test_g` holds the live check to the case token; this holds
        the REVOKED check to it. An approval that never had a case token,
        beside a revoked `addition_policy` token, is never-tokenized, not
        revoked: the epoch is returned. Counting the policy token as the
        revocation would refuse a send nobody revoked."""
        fx = self._fresh("sms", case_token=False)
        policy = issue_token(self.conn, tenant_id=T1,
                             approval_id=fx["approval"],
                             kind="addition_policy", policy={
                                 "criteria_version": "criteria/v1",
                                 "tolerance_bands": {"members": 0},
                                 "template": "ordinary.urgent",
                                 "expiry": "2026-12-31",
                                 "revocation": "the approver's word",
                                 "approver_ref": SEAT})
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.approval_tokens SET revoked_at = now() "
                        "WHERE tenant_id = %s AND token_id = %s",
                        (T1, policy))
        epoch = current_epoch(self.conn, tenant_id=T1, notice_id=fx["notice"])
        self.assertEqual(epoch["approval"]["live_tokens"], [],
                         "the epoch should pin no live token: the case "
                         "token was never issued and the policy token is "
                         "revoked")

    # ── cures 3 and 4 standing alone (door 5058's A3, round 4) ──────────
    def test_h_a_CHANGED_render_refuses_BEFORE_the_mint(self):
        """**CURE 3, OUTSIDE THE 54.** The notice's words move under the
        signature past the 0106 trigger (canon lock 3's "replaying an
        approval onto a changed notice fails at the worker"); the send must
        refuse at the seal BEFORE the dispatch transaction — no row, no
        move, no `notice.dispatched` — on both channels. No fork cell is in
        this test, so it can stand where the matrix cannot yet."""
        for ch in CHANNELS:
            with self.subTest(channel=ch):
                fx = self._fresh(ch)
                past_trigger(self.conn, "spine.notices",
                             "notices_content_sealed_after_approval",
                             "UPDATE spine.notices SET instruction = 'Use "
                             "the north entrance.' WHERE tenant_id = %s AND "
                             "notice_id = %s", (T1, fx["notice"]))
                before = records(self.conn, fx)
                refusal, reached = attempt_send(self.conn, fx)
                self.assertEqual(reached, [])
                self.assertEqual(records(self.conn, fx) - before, 0,
                                 "the broken seal refused only after the "
                                 "dispatch transaction minted its records")
                self.assertIn("another notice's signed content",
                              refusal or "")

    def test_i_a_REWRITTEN_signed_set_refuses_at_the_DIGEST(self):
        """**CURE 4's COMPARISON, OUTSIDE THE 54.** The signed snapshot is
        rewritten past its INSERT-only trigger — one person added, then one
        swapped under a constant count — and the approval's digest is left
        alone: `run_send` must refuse at the recipient digest before
        anything is minted, and the outsider is never reached."""
        for ch in CHANNELS:
            for label, rewrite in (("one added", _added),
                                   ("one swapped", _swapped)):
                with self.subTest(channel=ch, rewrite=label):
                    fx = self._fresh(ch)
                    traces, count = rewrite(self.conn, fx)
                    past_trigger(self.conn, *SNAP_TRIGGER,
                                 "UPDATE spine.impact_snapshots SET "
                                 "inclusion_traces = %s, recipient_count = "
                                 "%s WHERE tenant_id = %s AND snapshot_id "
                                 "= %s", (traces, count, T1, fx["signed"]))
                    before = records(self.conn, fx)
                    refusal, reached = attempt_send(self.conn, fx)
                    self.assertNotIn(fx["outsider"][1], reached,
                                     "the outsider nobody signed for was "
                                     "reached")
                    self.assertEqual(reached, [])
                    self.assertEqual(records(self.conn, fx) - before, 0)
                    self.assertIn("does not match the digest its approval "
                                  "sealed", refusal or "")

    # ── the 400 ───────────────────────────────────────────────────────
    def test_d_the_WORKER_RACES_between_claim_and_wire(self):
        """D-057's race leg: invalidate between the claim and the wire, on
        two concurrent workers; zero provider calls and zero dispatch
        records on every trial."""
        rng = random.Random(RACE_SEED)
        combos = [(lnd, k) for lnd in LANDINGS for k in INVALIDATIONS]
        plan = []
        for ch in CHANNELS:
            trials = [combos[i % len(combos)]
                      for i in range(RACE_TRIALS_PER_CHANNEL)]
            rng.shuffle(trials)
            plan += [(ch, lnd, k) for lnd, k in trials]
        # THE LEG COUNTS ITSELF (door 5070's A2): a count of 0 made this
        # test green on zero trials, and only the printed line showed it.
        self.assertEqual(len(plan), 2 * RACE_TRIALS_PER_CHANNEL)
        if RACE_SMOKE:
            self.assertGreater(len(plan), 0, f"smoke run {RACE_SMOKE!r} "
                               "has zero trials and measures nothing")
            print(f"\nSMOKE RUN {RACE_SMOKE!r}: {len(plan)} trials — not "
                  f"the ratified {2 * RATIFIED_RACE_TRIALS_PER_CHANNEL}")
        else:
            self.assertEqual(
                len(plan), 2 * RATIFIED_RACE_TRIALS_PER_CHANNEL,
                f"the race leg would run {len(plan)} trials, not the "
                f"ratified {2 * RATIFIED_RACE_TRIALS_PER_CHANNEL}, outside "
                "a named smoke run (AC2_RACE_SMOKE=<name>)")
        spaces = {ch: space(self.conn, self.ontology, f"race-{ch}", ch)
                  for ch in CHANNELS}
        conns = [psycopg.connect(db_util.DSN, autocommit=True)
                 for _ in range(3)]
        for c in conns:
            self.addCleanup(c.close)
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false), "
                            "set_config('app.freeze_actor','ac2-race',false),"
                            " set_config('app.freeze_reason','the AC-2 race "
                            "witness',false)", (T1,))
        wa, wb, inv = conns
        gate, local = {}, threading.local()
        real_claim, real_epoch = send_mod.claim_for_send, \
            dispatch_mod.current_epoch

        def claim(conn, **kw):
            epoch = real_claim(conn, **kw)        # the loser raises here
            local.claimed = True
            gate["winner"].append(threading.current_thread().name)
            if gate["landing"] == "after_claim":
                gate["held"].set()
                gate["go"].wait(30)
            return epoch

        def recompute(conn, **kw):
            epoch = real_epoch(conn, **kw)
            if (getattr(local, "claimed", False) and not
                    getattr(local, "held", False)
                    and gate["landing"] == "at_the_seam"):
                local.held = True                 # recomputed, fence unrun
                gate["held"].set()
                gate["go"].wait(30)
            return epoch

        hist, failures, wall, failed = Counter(), [], Counter(), Counter()
        with mock.patch.object(send_mod, "claim_for_send", claim), \
                mock.patch.object(dispatch_mod, "current_epoch", recompute):
            for i, (ch, landing, kind) in enumerate(plan):
                t0 = time.monotonic()
                fx = approved(self.conn, *spaces[ch], ch)
                gate.clear()
                gate.update(landing=landing, winner=[],
                            held=threading.Event(), go=threading.Event())
                sms, mail, results = _Sms(), _Mail(), {}
                barrier = threading.Barrier(2)

                def work(name, c, fx=fx, sms=sms, mail=mail, results=results,
                         barrier=barrier):
                    try:
                        barrier.wait(10)
                        results[name] = run_send(
                            c, tenant_id=T1, outbox_id=fx["outbox"],
                            claimant=f"ac2-race-{name}", adapter=sms,
                            email_adapter=mail)
                    except Exception as exc:   # a refusal is the expectation
                        results[name] = exc
                threads = {n: threading.Thread(target=work, args=(n, c),
                                               name=n)
                           for n, c in (("A", wa), ("B", wb))}
                for t in threads.values():
                    t.start()
                held = gate["held"].wait(30)
                if held:
                    loser = "B" if gate["winner"][0] == "A" else "A"
                    threads[loser].join(30)       # it lost the claim first
                    with inv.cursor() as cur:
                        invalidate(cur, kind, fx)
                gate["go"].set()
                for t in threads.values():
                    t.join(30)
                calls = len(sms.sent) + len(mail.sent)
                recs = records(self.conn, fx)
                state = outbox_state(self.conn, fx["outbox"])
                with inv.cursor() as cur:
                    thaw(cur, kind)
                win = gate["winner"][0] if gate["winner"] else "-"
                hist[(ch, landing, kind, win)] += 1
                wall[ch] += time.monotonic() - t0
                problems = [p for p, bad in (
                    ("the race did not happen (no claim was held)",
                     not held),
                    ("a worker thread did not finish",
                     any(t.is_alive() for t in threads.values())),
                    (f"{len(gate['winner'])} claims",
                     len(gate["winner"]) != 1),
                    (f"{calls} provider calls", calls != 0),
                    (f"{recs} dispatch records", recs != 0),
                    ("a worker returned a send", any(
                        not isinstance(r, Exception)
                        for r in results.values())),
                    ("the fence executed the item", state == "executed"),
                ) if bad]
                if problems:
                    failed[(ch, landing, kind)] += 1
                    failures.append(f"trial {i} {ch} {landing} {kind} "
                                    f"(winner {win}): {'; '.join(problems)}")
        print(f"\nAC-2 — worker races: {len(plan)} trials "
              f"({RACE_TRIALS_PER_CHANNEL} per channel × {len(CHANNELS)}), "
              f"seed {RACE_SEED}, "
              + ", ".join(f"{ch} {wall[ch]:.1f} s" for ch in CHANNELS))
        print("interleaving histogram (channel, landing, invalidation, "
              "claim winner): trials")
        for key in sorted(hist):
            print(f"  {key}: {hist[key]}")
        print(f"failed trials: {len(failures)} — by (channel, landing, "
              f"invalidation): {dict(sorted(failed.items()))}")
        for line in failures[:20]:
            print("  " + line)
        self.assertEqual(failures, [], f"{len(failures)} of {len(plan)} "
                         f"trials reached a provider or left a dispatch "
                         f"record; first: {failures[:5]}")


if __name__ == "__main__":
    unittest.main()
