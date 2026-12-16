"""§5.4's VERIFICATION FLOOR — operator attestation, and the loop's first
true ending: `work_done → verified_resolved` (arc 4a of the back half,
2026-09-02).

**WHAT THIS ENDS, MEASURED BEFORE IT WAS BUILT.** At `65d40a4` no
production code staged any `verification.*` literal and nothing invoked
`resolve_verified` — derived by grep over `packages/` and `web/src`. Arcs
1–3b walked a card's resolve axis as far as `work_done` on the record of
its work (`assign/store.py::acknowledge`, `workorder/store.py::
record_poll`), and there it stood forever: §5.4 says *paperwork alone
never mints `verified_resolved`*, and no act existed that could say
anything else. This is that act, for the ONE class that needs no send.

**THE MAP IS DATA, AND THIS IS ITS FIRST READER.** `db/migrations/
0005_releases.sql` seats the founder's ratified verification map (D-058,
2026-07-28) as rows: `spine.verification_map` — one `default_class` per
leaf, 12 `reporter_ride_back` · 18 `affected_sample` · 6
`operator_attestation`, and NO row for `unknown` — and
`spine.verification_params`, whose six `reason` rows ARE the closed set of
attestation reason codes. Nothing in this module restates either: the
codes are SELECTed, the class is SELECTed, and a release that seats a
different set moves this act with no code change. (The release ids below
are the two 0005 seats: per-leaf rows carry the TAXONOMY release, forced
by the composite FK — 0005's own "release-attribution note" — and the
params hang off the map's own release row. Tenant release pinning does
not exist yet, as `understand/taxonomy.py` says in its own words, so v0
is named here the way that module's callers name it.)

**ATTESTATION IS THE FLOOR, NEVER THE DEFAULT WHERE A PERSON CAN BE
ASKED — AND THE SECOND HALF OF THAT SENTENCE CANNOT BE ENFORCED YET.
Said here, at the site, rather than pretended.** §5.4 makes attestation
*"the floor, never the default where a person can be asked"*, and D-058
adds *never a convenience downgrade* and *a card cannot wait out a
person-facing window and call silence an attestation*. Enforcing "where
a person can be asked" means knowing whether the reporter or a sample
could have been asked — which is the ride-back and sample SENDS (arcs
4b/4c: a governed send class under AC-2 whose words need the founder's
seating act, and whose return path is F-009, open on his desk). Until a
send exists there is no ask to have declined, no window to have waited
out, and no honest reachability fact for this act to read. **This module
does NOT invent one.** What it does hold: the reason code carries the
WHY (the six codes are precisely the ratified reasons a person-class was
unavailable — `no_affected_person_identified`, `affected_people_
unreachable`, …), it is sealed beside the named human who asserted it,
and a leaf the map verifies by a person-facing class takes this act only
as a RECORDED WEAKENING (below). A later arc, with the sends live,
tightens this to the sentence's full strength; the seal this one writes
is the record that arc will read.

**DATED 2026-09-30 — HALF OF THAT LATER ARC HAS LANDED, AND THE
HEADING ABOVE IS NOW TRUE OF ONE CLASS ONLY.** The ride-back ask
(`ride_back.py`; the founder's rulings 134–137) is the ask for
`reporter_ride_back` leaves, and this act now reads it: where the
reporter can still answer or be asked, where the ask's window ran out
unanswered, or where a second No's escalation waits on a named human,
the attestation is REFUSED in `ride_back.attestation_refusal`'s words —
and it falls through to the recorded weakening below only where the
reporter cannot be asked (no text could carry the ask, a STOP, a
provider's refusal, or a card `askable()` refuses). `affected_sample`
(arc 4c) has no send yet, so for that class the paragraph above still
stands as written.

**A WEAKENING IS RECORDED, OR REFUSED.** D-058: *a class override records
old/new/actor/reason/evidence and a WEAKENING takes floor-1 scrutiny*.
The map's classes order themselves — attestation IS the floor — so
attesting a leaf mapped to `reporter_ride_back` or `affected_sample` is a
downgrade by definition, and this act demands the operator's own typed
`override_reason` for it and seals `{old, new, actor, reason, evidence}`
inside `verification.class_selected`. The machinery reused is §5.2's
override (`route/apply.py::override`): a NAMED HUMAN, a typed reason that
must contain a character a person can see, recorded in the seal. **Floor
1 is E5.3 (1), "no silent suffering"** — the same floor ARCHITECTURE §5.5
puts over an audience narrowing (*deciding who is not affected is a
verdict too*), and this repo has NO compiled form of that scrutiny for a
narrowing either (`impact.expanded` has no producer; no narrowing act
exists). So the scrutiny this act applies IS the override machinery's —
name, reason, record — and nothing more is claimed for it. A leaf the map
already attests takes no override, and a reason offered there is refused:
a record of a change that did not happen is a false record.

**TWO EVIDENCE LEGS — DISCLOSED AS UNENFORCED.** D-058 requires, for
*safety-adjacent or contractor-maintained assets*, two evidence legs (the
maintainer's completion record + an institution-side witnessed functional
check). The map marks NEITHER property on any leaf: `verification_map`
carries `(release_id, leaf, default_class)` and nothing else, and the
`floor` params are the SAMPLE completion floors (`n_lte_10`, `stratum_
rule`, …), none naming a leaf or an asset. "Contractor-maintained" is a
fact about an ASSET (the ontology's `maintained_by` edge), not a leaf.
So `evidence` here is ONE typed, visible line, sealed as typed, and the
two-leg rule is a requirement on the operator that this code cannot
check. A later release that seats the mark makes it checkable.

**`unknown` CANNOT INHERIT A CLASS** — the map has no row for it (both
lanes, verbatim-convergent: *a named human selects a supported plan
before verification can begin*), so the lookup refuses. The leaf is read
OFF THE CHAIN, by `worker.py::_ratified_claims`'s rule — the newest
`claim.ratified`/`claim.reratified` wins (ITS NEWEST-WINS HALF ONLY,
J-1.outsider, door 4611 A4: that read also answers nothing once a verdict
error's return is sealed or staged after the newest ratification,
`_LIVE_RATIFICATION`, and this one does not ask, because in this tree a
returned card reaches `('active', 'work_done')` only through a fresh
ratification, which is then the newest, so the two cannot differ here) —
from `event_staging`, arc 3b's
reasoning: the fold marks staged rows `folded` and never removes them,
so staging is the one store the seal is guaranteed to be in NOW, before
or after a fold. ~~**A card with no ratification on its chain is refused
the same way.** That is a real residue, named: the machine-confident path
(`walk.py`) routes with U2's leaf and seals it nowhere on the card's
chain (`understand.pipeline_completed` carries `steps_degraded` and
`cause`, not a leaf), so such a card cannot be attested until a named
human ratifies its leaf — and `ratify` admits only `triage_review` and
`triaged`. Since D-137's two-phase landing very nearly every production
card is operator-ratified, so the residue is narrow; it is the founder's
to widen, not this act's to guess past by reading `ai_runs`.~~
**— RULED 2026-09-02, F-010 (A), and the words above are kept because
they are the reasoning that raised the fork.** The last sentence asked
the founder to widen this, and he did: *"routing seals the leaf."*
`route/apply.py::route_card` now seals the `issue_class` it routed on
into `route.resolved`/`route.exception`, so the leaf is on the card's
chain where a card reader can see it, and the clause *"seals it nowhere
on the card's chain"* is false at this tip. **THE MAKER'S HEDGE ON
REACH IS CARRIED VERBATIM AND IS STILL UNMEASURED** — *"Since D-137's
two-phase landing very nearly every production card is operator-
ratified, so the residue is narrow; it is the founder's to widen, not
this act's to guess past by reading `ai_runs`"* — the #91 records door
of 2026-09-02 could not re-derive *"very nearly every"*: no production
ratio exists in the repo, and none exists at this tip either. The
ruling did not depend on the ratio.

**THE READ ORDER, AND A RATIFICATION ALWAYS WINS.** Newest
`claim.ratified`/`claim.reratified` first; only when the card carries
none does this act fall back to the newest ROUTING seal that carries an
`issue_class`, and `verification.class_selected` records which it was in
`leaf_source` (`"ratified"` | `"machine"`). The order is the whole
ruling: a human's verdict is never overridden by the machine's, whatever
their order in time — a card routed by the machine and ratified
afterwards attests on the ratification, and so does one ratified first
and routed after. The fallback selects on the PRESENCE OF THE KEY, not
on the literal: `manual_route` (§5.2's override) refines to
`route.resolved` too and seals NO leaf, so an excepted-then-overridden
card has a newer leafless `route.resolved` standing in front of the
`route.exception` that holds its leaf. A ratification ROW, not a
ratification LEAF, is what stops the fallback (item 1's door, advisory
A2, 2026-09-24): a newest ratification that names no leaf is REFUSED,
never skipped — skipping it would hand the class to the machine's leaf,
or to an older ratification it superseded. And `"machine"` is READ OFF
THE SEAL (advisory A5): the routing seal that supplied the leaf names
the `ai_runs` row that chose it, and a routed leaf whose seal names no
run is refused, because then nothing on the record says who chose it.

**AND A CARD WITH NEITHER IS STILL REFUSED — his ruling, same day.**
A card routed BEFORE the leaf was sealed carries the leaf only in
`ai_runs`, and this act does not read that table: the founder ruled the
residue the same day he ruled (A) — neither a backfill from `ai_runs`
nor a human door is built now (*"a set the loop cannot count from the
repo"*), the run reference sealed beside the leaf is what makes a
future backfill provable, and if such a card ever appears the backfill
is the cure, as its own doored arc. The refusal below names that gap and
names the remedy as his.

**AN IN-FLIGHT NOTICE DOES NOT BLOCK THIS EDGE.** §5.9's hold — *an
in-flight notice blocks `closed_unverified`* — sits on that terminal and
on the base move `resolve_pending_proof` (`terminals_unblocked`,
`live_notice`), never on the resolve track's own edge: the model's
`resolve_verified` guard reads base and resolve alone. A card still owing
its people a notice's honest end gets its WORK verified here and waits at
the base, which is exactly the both-tracks-terminal law.

**THE CARD LOCK IS TAKEN ONCE, FOR UPDATE, FIRST** (arcs 1–3's law; a
lock upgrade was driven into a real deadlock), and every read below —
the tuple, the codes, the leaf, the map — runs under it, in the one
transaction that stages `verification.class_selected` and then, through
the statespec's own engine (`route/apply.py::commit_action`, savepoint-
nested), moves the tuple and stages `verification.confirmed` from the
model's REFINEMENT. The row moves and both words land, or none of the
three happen.
"""
from __future__ import annotations

import json
import math
import re
import uuid
from typing import Any, NamedTuple

from packages.spine.reasons import (FORBIDDEN_SINGLE_LINE_CHARS_RE,
                                    has_visible_character,
                                    require_canonical_uuid,
                                    require_visible_single_line)
from packages.spine.roles import (is_canonical_operator_handle,
                                  require_active_non_shield_operator)
from packages.spine.route.apply import _literal, commit_action
from packages.spine.tenancy import assert_session_tenant
from packages.spine.triage.ratify import RATIFICATION_LITERALS

#: The floor class, as 0005's CHECK spells it. The only class this act
#: can select — the person-facing two are the sends' (arcs 4b/4c).
FLOOR_CLASS = "operator_attestation"

#: The class whose verification is the reporter's own answer (0005's CHECK
#: spells it); the one class the ride-back gate below reads for.
RIDE_BACK_CLASS = "reporter_ride_back"

#: The literals a ROUTING ACT seals, F-010 (A)'s fallback source — READ
#: FROM THE STATESPEC'S `REFINEMENT`, never retyped here, so a release
#: that renames either word moves this act with no edit (the same
#: discipline the reason codes get from `verification_params`, one layer
#: down: this module restates no vocabulary it can read).
#: `manual_route` refines to `route.resolved` as well and is deliberately
#: NOT a third entry — it would be the same string, and it is the KEY's
#: presence, not the literal, that tells a routed leaf from an override
#: that never named one.
ROUTING_LITERALS: tuple[str, ...] = (
    _literal("routing_success"), _literal("routing_exception"))


class WalkFacts(NamedTuple):
    """The routing walk's three facts, as its seal carries them."""
    reached: Any
    unknown_entities: Any
    graph_release: Any


def walk_facts(cur, tenant_id: str, card_id: str) -> WalkFacts | None:
    """The card's newest WALK seal's three facts, from ONE row, or None.

    A walk seal is a routing seal (`ROUTING_LITERALS`) carrying the key
    `reached`: every branch of `route/apply.py::route_card` seals it, and
    `override` (the human's `manual_route`, the same `route.resolved` word)
    seals none of the walk's facts, so the newest routing seal alone would
    be the override's and name no place (issue 1094). The test is the
    key's PRESENCE: a walk that recognised no place seals `reached: []`,
    and its unknowns and its release still count. Newest by 0096's order.
    Nothing else of the payload is returned: `implicated_scope`, the path
    and the owner stay in the sealed record (apply.py, W6-3). The work
    order's packet (`workorder/store.py::compose_packet`) and the
    reporter's place (`ride_back._place_of`) both read this.

    Selects the newest row carrying key `'reached'` (`payload->'reached' IS
    NOT NULL` is true even for JSON `null`, false only when the key is
    absent) and validates the array/string shapes in SELECT + Python so a
    newer malformed or null walk seal never resurrects a stale older walk
    (#3449)."""
    canonical_tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    canonical_card_id = _canonical_uuid(card_id, field="card_id")
    cur.execute(
        "SELECT CASE WHEN jsonb_typeof(payload->'reached') = 'array' "
        "            THEN payload->'reached' END, "
        "payload->'unknown_entities', "
        "payload->'graph_release' FROM spine.event_staging "
        "WHERE tenant_id = %s AND card_id = %s AND literal = ANY(%s) "
        "AND payload->'reached' IS NOT NULL "
        "ORDER BY created_at DESC, staging_seq DESC LIMIT 1",
        (canonical_tenant_id, canonical_card_id, list(ROUTING_LITERALS)))
    row = cur.fetchone()
    if not row:
        return None
    reached, unknown_entities, graph_release = row
    if type(reached) is not list or not all(type(x) is str for x in reached):
        return None
    if graph_release is not None and type(graph_release) is not str:
        return None
    if type(unknown_entities) is not list or not all(
            type(x) is str for x in unknown_entities):
        unknown_entities = []
    return WalkFacts(list(reached), list(unknown_entities), graph_release)


def leaf_and_class(cur, tenant_id: str, card_id: str
                   ) -> tuple[str, str, str]:
    """Read the leaf, source kind and default class without staging a claim."""
    leaf, source, mapped, _proof = _read_leaf_and_class(cur, tenant_id, card_id)
    return leaf, source, mapped


def leaf_class_and_source(cur, tenant_id: str, card_id: str
                          ) -> tuple[str, str, str, dict]:
    """Select the class and capture its source under the caller's card lock."""
    return _read_leaf_and_class(cur, tenant_id, card_id, record_source=True)


def _read_leaf_and_class(cur, tenant_id: str, card_id: str, *,
                         record_source: bool = False) -> tuple[str, str, str, dict]:
    """Read the leaf and default class with the caller's card lock held.

    Return the leaf, its source kind, the mapped class and, for a machine
    selection that will be recorded, the fields needed to seal its proof.
    Raises `ValueError` for each class or source refusal.

    Extracted 2026-09-30 from `attest_verification` below, verbatim (the
    ride-back ask, U-RP; plan v3 §1.4 term 2; maker 4718), so the ask's
    `askable()` asks the SAME read the attestation does: one leaf, one
    class, never a second reading of which verifies what.
    """
    # THE LEAF, off the chain: newest ratification wins
    # (`worker.py::_ratified_claims`'s newest-wins half, not its
    # live clause: a card a verdict error returned gets here only
    # through a fresh ratification, the newest — door 4611 A4),
    # read from staging (arc 3b's reasoning — the fold never
    # removes a staged row).
    cur.execute(
        "SELECT payload->>'issue_class' FROM spine.event_staging "
        "WHERE tenant_id = %s AND card_id = %s AND literal = ANY(%s) "
        "ORDER BY created_at DESC, staging_seq DESC LIMIT 1",
        (tenant_id, card_id, list(RATIFICATION_LITERALS)))
    found = cur.fetchone()
    # **A RATIFICATION ALWAYS WINS — F-010 (A), and the ORDER OF
    # THESE TWO READS IS THE RULING.** The fallback is reached
    # only when the first read came back empty, so no ordering by
    # time, no `created_at` comparison and no "newest of both"
    # can put a machine's leaf over a human's: the human's read
    # runs first and returns, or it found nothing at all.
    # ~~`found is None or not found[0]`~~ — **"came back empty"
    # means NO ROW** (item 1's door, A2): the old test let a
    # ratification whose leaf is null or empty fall through to the
    # machine's leaf, so "always wins" held only for the rows
    # `ratify` happens to write. A leafless one is refused below.
    leaf_source = "ratified"
    proof = {}
    if found is None:
        # **ON THE KEY, NOT ON THE LITERAL.** `manual_route`
        # (§5.2's override) refines to `route.resolved` — the
        # same word `routing_success` seals — and seals no leaf,
        # because an operator naming an OWNER has not named a
        # CLASS. Selecting the newest row of these two literals
        # would find that leafless payload on every
        # excepted-then-overridden card and refuse a card whose
        # leaf is sealed one row behind it. `->> IS NOT NULL`
        # rather than `payload ? 'issue_class'` on purpose: a key
        # sealed with a JSON null is not a leaf either, and the
        # two spellings disagree on exactly that row.
        cur.execute(
            "SELECT payload->>'issue_class', "
            "payload->>'issue_class_run', staging_id, literal, folded "
            "FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s "
            "AND literal = ANY(%s) "
            "AND payload->>'issue_class' IS NOT NULL "
            "ORDER BY created_at DESC, staging_seq DESC LIMIT 1",
            (tenant_id, card_id, list(ROUTING_LITERALS)))
        found = cur.fetchone()
        # **`"machine"` IS READ OFF THE SEAL, NEVER INFERRED FROM
        # THE MISSING RATIFICATION** (item 1's door, A5). A routed
        # leaf is the machine's only when its seal names the
        # `ai_runs` row that chose it. `route_card` seals a null
        # run for a leaf a named human ratified (`worker.py::
        # _route_ratified`), and that ratification answers the read
        # above — so a null run HERE names nobody, and is refused.
        if found is not None and not found[1]:
            raise ValueError(
                "this card carries no ratification, and its newest "
                f"routing seal names the leaf {found[0]!r} but no "
                "`ai_runs` row that chose it — so nothing on its "
                "record says who chose this class. F-010 (A) lets a "
                "routed leaf stand only as the MACHINE's, recorded "
                "as such, and this act reads that off the seal's "
                "run, never off a missing ratification")
        leaf_source = "machine"
    elif not found[0]:
        raise ValueError(
            "this card's newest ratification names no issue class, "
            "and a ratification always wins (F-010 (A)): a leafless "
            "one is refused, never skipped — skipping it would hand "
            "the class to the machine's routed leaf, or to an older "
            "ratification the newest one superseded. `ratify` "
            "refuses an issue class with no visible character, so "
            "no ratification it seals today looks like this")
    if found is None or not found[0]:
        raise ValueError(
            "this card carries neither a ratified issue class nor a "
            "routed one on its chain, and a verification class is "
            "per issue type (§5.4): it was routed before routing "
            "sealed the leaf it routed on (F-010 (A), 2026-09-02), "
            "so the only record of the class it was routed on is in "
            "`ai_runs` — and this act does not read that table or "
            "guess a leaf. THE REMEDY IS THE FOUNDER'S, and he "
            "ruled it the same day he ruled the seal: neither a "
            "backfill from `ai_runs` nor a human door is built now, "
            "and if such a card appears the backfill is the cure, "
            "as its own doored arc. A named human re-ratifying this "
            "card's leaf is not that cure and `ratify` would refuse "
            "it here anyway — §5.9 admits ratification from "
            "`triage_review` and `triaged`, and this card is "
            "`active`")
    leaf = found[0]
    if record_source and leaf_source == "machine":
        if found[4]:
            seq, leaf, run = _sealed_route_source(cur, tenant_id, card_id, found)
            proof = {"leaf_seq": seq, "issue_class_run": run}
        else:
            proof = {"_leaf_source_staging_id": str(found[2]),
                     "issue_class_run": found[1]}
        proof["leaf_proof_version"] = 1
    cur.execute(
        "SELECT default_class FROM spine.verification_map WHERE "
        "release_id = 'issue-taxonomy/v0' AND leaf = %s", (leaf,))
    mapped = cur.fetchone()
    if mapped is None:
        raise ValueError(
            f"{leaf!r} has no verification class in the ratified map: "
            "`unknown` cannot inherit a generic verification class "
            "(D-058 — a named human selects a supported plan before "
            "verification can begin, which here means re-ratifying "
            "the card's leaf), and a leaf outside issue-taxonomy/v0 "
            "has no row to read")
    mapped = mapped[0]
    return leaf, leaf_source, mapped, proof


def _sealed_route_source(cur, tenant_id: str, card_id: str, route) -> tuple:
    leaf, run, staging_id, literal, _folded = route
    # A route sealed by the current fold keeps its staging UUID as event_id.
    # For a legacy route, select a canonical event that supplies the same leaf
    # and run for this attestation. Sequence breaks a tie between legacy
    # records. Do not substitute a different mapped or quarantined route.
    cur.execute(
        "SELECT e.seq, e.payload->>'issue_class', e.payload->>'issue_class_run' "
        "FROM spine.events e "
        "WHERE e.tenant_id = %s AND e.card_id = %s AND e.literal = %s "
        "AND e.actor_type = 'system_job' AND e.payload->>'issue_class' = %s "
        "AND e.payload->>'issue_class_run' = %s "
        "AND (e.event_id = %s OR NOT EXISTS ("
        "  SELECT 1 FROM spine.event_staging s WHERE s.staging_id = e.event_id"
        "  AND s.tenant_id = e.tenant_id)) "
        "AND NOT EXISTS (SELECT 1 FROM spine.staging_quarantine q "
        "  WHERE q.tenant_id = e.tenant_id AND q.staging_row->>'staging_id' = %s) "
        "ORDER BY (e.event_id = %s) DESC, e.seq DESC LIMIT 1",
        (tenant_id, card_id, literal, leaf, run, staging_id, str(staging_id),
         staging_id),
    )
    source = cur.fetchone()
    if source is None:
        raise ValueError("the selected routing leaf has no sealed source event")
    return source


_FORBIDDEN_JSON_STR_RE = re.compile(r"[\x00\ud800-\udfff]")
_MAX_PAYLOAD_DEPTH = 64


def _materialize_json_value(value: object, *, _depth: int, _seen: set[int]):
    if value is None:
        return None
    if type(value) is bool:
        return value
    if type(value) is int:
        return value
    if type(value) is float:
        if not math.isfinite(value):
            raise ValueError(
                "payload floats must be finite (NaN and Infinity are refused)")
        return value
    if type(value) is str:
        if _FORBIDDEN_JSON_STR_RE.search(value) is not None:
            raise ValueError(
                "payload strings must not contain NUL or lone UTF-16 surrogates")
        return value
    if _depth >= _MAX_PAYLOAD_DEPTH:
        raise ValueError("payload nesting exceeds maximum depth")
    if type(value) is list:
        obj_id = id(value)
        if obj_id in _seen:
            raise ValueError("payload must not contain cyclic references")
        _seen.add(obj_id)
        try:
            return [
                _materialize_json_value(item, _depth=_depth + 1, _seen=_seen)
                for item in value
            ]
        finally:
            _seen.remove(obj_id)
    if type(value) is dict:
        obj_id = id(value)
        if obj_id in _seen:
            raise ValueError("payload must not contain cyclic references")
        _seen.add(obj_id)
        try:
            clean: dict[str, Any] = {}
            for k, v in dict.items(value):
                if type(k) is not str:
                    raise ValueError("payload keys must be exact strings")
                if _FORBIDDEN_JSON_STR_RE.search(k) is not None:
                    raise ValueError(
                        "payload keys must not contain NUL or lone UTF-16 surrogates")
                clean[k] = _materialize_json_value(
                    v, _depth=_depth + 1, _seen=_seen)
            return clean
        finally:
            _seen.remove(obj_id)
    raise ValueError("payload must contain only exact JSON builtin types")


def _materialize_json_object(payload: object) -> dict[str, Any]:
    """Validate `payload` is an exact `dict` (immune to metaclass `__eq__`
    spoofs and `dict` subclasses like `EvilPayload`) and recursively copy it
    into fresh exact JSON builtins (#3449)."""
    if type(payload) is not dict:
        raise ValueError("payload must be an exact JSON object (dict)")
    return _materialize_json_value(payload, _depth=0, _seen=set())


def _canonical_uuid(value: object, *, field: str) -> str:
    """Validate an exact ``uuid.UUID`` or PostgreSQL-accepted ``str`` UUID and
    return canonical lowercase hyphenated RFC-4122 text without reflecting raw
    untrusted input."""
    if type(value) is uuid.UUID:
        try:
            raw_int = object.__getattribute__(value, "int")
        except AttributeError:
            raise ValueError(
                f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
            ) from None
        if type(raw_int) is not int or not (0 <= raw_int < (1 << 128)):
            raise ValueError(
                f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
            )
        return str(uuid.UUID(int=raw_int))
    try:
        return require_canonical_uuid(value, field=field)
    except (ValueError, TypeError, OverflowError, AttributeError):
        raise ValueError(
            f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
        ) from None


def stage_class_selection(cur, tenant_id: str, card_id: str, payload: dict):
    """Stage the selection after the card's prior work, even in an older transaction."""
    assert_session_tenant(cur, tenant_id)
    canonical_tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    canonical_card_id = _canonical_uuid(card_id, field="card_id")
    clean_payload = _materialize_json_object(payload)
    has_leaf_proof = "leaf_proof_version" in clean_payload
    serialized = json.dumps(clean_payload, allow_nan=False)
    cur.execute(
        "INSERT INTO spine.event_staging "
        "(tenant_id, card_id, literal, payload, created_at) VALUES "
        "(%s, %s, 'verification.class_selected', %s, "
        " GREATEST(now(), (SELECT max(created_at) FROM spine.event_staging "
        "                 WHERE tenant_id = %s AND card_id = %s AND %s))) "
        "RETURNING staging_id, created_at",
        (canonical_tenant_id, canonical_card_id, serialized,
         canonical_tenant_id, canonical_card_id, has_leaf_proof),
    )
    return cur.fetchone()


def _canonical_card_id(value: object) -> str:
    """Validate an exact ``uuid.UUID`` or ``str`` card identifier and return
    canonical lowercase hyphenated RFC-4122 text without reflecting raw
    untrusted input."""
    return _canonical_uuid(value, field="card_id")


def attest_verification(conn, *, tenant_id: str, card_id: str,
                        actor_ref: str, reason_code: str, evidence: str,
                        override_reason: str | None = None) -> dict:
    """A NAMED OPERATOR attests that the work holds, under a ratified
    reason code, with typed evidence — and the card's resolve axis takes
    its last edge.

    Raises `LookupError` when no such card is readable in this tenant (the
    acting route answers its flat 404), `ValueError` for every refusal
    with its own sentence: a blank name or evidence; a card not at
    `('active', 'work_done')`; a reason code outside the six rows; ~~no
    ratified leaf~~ — AMENDED for F-010 (A) — no leaf AT ALL, neither
    ratified nor routed, a newest ratification that names no leaf, a
    routed leaf whose seal names no run, or a leaf the map has no row for
    (`unknown`); a weakening with no override reason, or an override
    reason where the map's class is already the floor.
    """
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            canonical_tenant_id = _canonical_uuid(
                tenant_id, field="tenant_id")
            if type(actor_ref) is not str or not has_visible_character(actor_ref):
                raise ValueError(
                    "an attestation is a HUMAN act and carries the human's name — "
                    "verified work that nobody vouched for is paperwork, which "
                    "§5.4 says never mints verified_resolved")
            if not is_canonical_operator_handle(actor_ref):
                raise ValueError(
                    "an attestation actor handle must not contain leading, trailing, "
                    "whitespace, invisible, or control characters")
            actor = {"type": "human", "ref": actor_ref}
            require_active_non_shield_operator(cur, canonical_tenant_id, actor_ref)
            # Ruling 140 (#3157, #3224): tenancy, canonical tenant_id, and
            # operator/shield-seat enforcement run before card_id and
            # body-content validation so a shield seat always receives
            # ShieldSeatRefused (and a cross-tenant/unset-tenant session fails
            # tenancy) rather than a card_id or content ValueError.
            canonical_card_id = _canonical_card_id(card_id)
            require_visible_single_line(
                evidence,
                field_name="evidence",
                empty_message=(
                    "an attestation carries its evidence — what was tested, "
                    "how, and what was observed. A blank line is not "
                    "evidence; it is the absence of any wearing the shape of "
                    "a field, and paperwork alone never mints "
                    "verified_resolved (§5.4)"),
            )
            if override_reason is not None:
                if type(override_reason) is not str:
                    require_visible_single_line(
                        override_reason, field_name="override_reason")
                elif has_visible_character(override_reason):
                    require_visible_single_line(
                        override_reason, field_name="override_reason")
                elif FORBIDDEN_SINGLE_LINE_CHARS_RE.search(
                        override_reason) is not None:
                    raise ValueError(
                        "override_reason must be one line of plain text — "
                        "control characters, line/paragraph separators, bidi "
                        "overrides, and lone surrogates are refused "
                        "(0107/0109)")
            # THE LOCK: once, strongest, first.
            cur.execute("SELECT base, resolve FROM spine.cards WHERE "
                        "tenant_id = %s AND card_id = %s FOR UPDATE",
                        (canonical_tenant_id, canonical_card_id))
            row = cur.fetchone()
            if row is None:
                raise LookupError(
                    f"no card {canonical_card_id!r} is readable in this campus")
            if tuple(row) != ("active", "work_done"):
                # commit_action's own CAS would refuse this a beat later
                # with the same shape; refusing here, before anything is
                # read or staged, says so in this act's own words.
                raise ValueError(
                    "an attestation expected the card in ('active', "
                    f"'work_done') and found {tuple(row)!r}: §5.4's "
                    "verification classes gate work_done → verified_resolved "
                    "and no other edge, and attesting work that is not "
                    "recorded done would be the paperwork that never mints "
                    "verified_resolved")
            # THE CLOSED SET, READ — never a Python literal. 0005's six
            # `reason` rows; a release that seats others moves this act.
            cur.execute(
                "SELECT key FROM spine.verification_params WHERE "
                "release_id = 'verification-map/v0' AND kind = 'reason' "
                "ORDER BY key")
            codes = [r[0] for r in cur.fetchall()]
            if type(reason_code) is not str or reason_code not in codes:
                raise ValueError(
                    "that reason code is not one of the ratified attestation "
                    f"reason codes ({' · '.join(codes)}; verification-map/v0, "
                    "D-058). Each of those is a reason a person-facing class "
                    "was UNAVAILABLE — an inconvenient ride-back window is "
                    "not among them, and attestation is the floor, never a "
                    "convenience downgrade")
            leaf, leaf_source, mapped, source_proof = leaf_class_and_source(
                cur, canonical_tenant_id, canonical_card_id,
            )
            # **THE RIDE-BACK GATE (2026-09-30; the founder's rulings
            # 134–137; plan v3 §1.5e).** Where the map verifies this leaf
            # by asking the reporter, the operator's attestation waits
            # while the reporter can still answer or be asked, and while a
            # second No's escalation is unanswered — `ride_back.py` says
            # which, under this act's card lock. Imported here, at call
            # time, because `ride_back` reads `leaf_and_class` above.
            if mapped == RIDE_BACK_CLASS:
                from packages.spine import ride_back
                held = ride_back.attestation_refusal(
                    cur, canonical_tenant_id, canonical_card_id)
                if held is not None:
                    raise ValueError(held)
            payload = {
                "class": FLOOR_CLASS,
                "leaf": leaf,
                # **WHO CHOSE THE CLASS, IN THE RECORD — the second half
                # of F-010 (A), selected by the founder; the reasoning is
                # the recommendation's** (`FORKS.md`, F-010: its
                # Recommendation, then its Ruling): the record honest about
                # who chose, rather than the end of the loop withheld until
                # a second human repeats the machine. `"machine"` here
                # means no ratification is on the card's chain and the
                # routing seal that supplied the leaf names the `ai_runs`
                # row that chose it — read off that seal above, never
                # inferred.
                "leaf_source": leaf_source,
                "reason_code": reason_code,
                # AS TYPED — `triage/ratify.py`'s law: refuse or accept,
                # never silently mutate a line about to be sealed.
                "evidence": evidence,
                "actor": actor_ref,
                "_actor": actor,
                **source_proof,
            }
            if mapped != FLOOR_CLASS:
                require_visible_single_line(
                    override_reason,
                    field_name="override_reason",
                    empty_message=(
                        f"the map verifies {leaf!r} by {mapped!r}; attesting "
                        "it instead is a WEAKENING to the floor class, and "
                        "D-058 records a class override with its old and new "
                        "class, the actor, a reason and the evidence — no "
                        "override reason was given. Attestation is never a "
                        "convenience downgrade: say, in your own words, why "
                        "the people this class would have asked could not be"),
                )
                payload["override"] = {
                    "old": mapped, "new": FLOOR_CLASS, "actor": actor_ref,
                    "reason": override_reason, "evidence": evidence}
            elif override_reason is not None:
                raise ValueError(
                    f"the map already verifies {leaf!r} by {FLOOR_CLASS!r}: "
                    "there is no class to override, and a reason recorded "
                    "against a change that did not happen is a false record")
            selection_id, staged_at = stage_class_selection(
                cur, canonical_tenant_id, canonical_card_id, payload,
            )
        # §5.9's last resolve transition, through the statespec's engine:
        # the CAS re-asserts the tuple this transaction read under its
        # lock, and `verification.confirmed` is REFINEMENT's own word.
        confirmation = {"class": FLOOR_CLASS, "leaf": leaf,
                        "reason_code": reason_code, "_actor": actor}
        if source_proof:
            confirmation["_class_selection_staging_id"] = str(selection_id)
        commit_action(conn, canonical_tenant_id, canonical_card_id,
                      "resolve_verified", confirmation, expect_base="active",
                      expect_resolve="work_done", staged_at=staged_at)
    return {"card_id": canonical_card_id, "resolve": "verified_resolved",
            "class": FLOOR_CLASS, "attested_by": actor_ref}
