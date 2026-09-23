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

**SOURCE SUCCESSOR, 2026-09-19.** F-010's final 2026-09-02 ruling
already permits the routed machine leaf when no human ratification exists.
The former raw-staging reader and its unmeasured production-frequency claim
are superseded here, not evidence of current behavior. Retained coverage and
exact publication must establish human-source presence or absence first.
Unqualified, unresolved or invalid latest human history refuses; it never
falls through to an older choice or a machine record. A published named-human
ratification always wins. Qualified absence permits only the published
machine route's explicit leaf and actual contemporaneous U2 reference.
Legacy leafless routes remain refused; F-010 reserves any actual backfill for
its own doored cure. `unknown` still has no class in the unchanged map.

**AN IN-FLIGHT NOTICE DOES NOT BLOCK THIS EDGE.** §5.9's hold — *an
in-flight notice blocks `closed_unverified`* — sits on that terminal and
on the base move `resolve_pending_proof` (`terminals_unblocked`,
`live_notice`), never on the resolve track's own edge: the model's
`resolve_verified` guard reads base and resolve alone. A card still owing
its people a notice's honest end gets its WORK verified here and waits at
the base, which is exactly the both-tracks-terminal law.

**SOURCE ADMISSION X PRECEDES THE CARD LOCK**, in the caller's typed
READ COMMITTED tenant owner. The card lock is then taken once, FOR UPDATE;
every read below —
the tuple, the codes, the leaf, the map — runs under it, in the one
transaction that stages `verification.class_selected` and then, through
the statespec's own engine (`route/apply.py::commit_action`, savepoint-
nested), moves the tuple and stages `verification.confirmed` from the
model's REFINEMENT. The row moves and both words land, or none of the
three happen.
"""
from __future__ import annotations

import json
from uuid import UUID

from packages.spine.reasons import has_visible_character
from appeal_security_fence import enter_security_admission
from packages.spine.route.apply import commit_action
from packages.spine.tenancy import assert_tenant_transaction
from packages.spine.triage.ratify import RATIFICATION_LITERALS

#: The floor class, as 0005's CHECK spells it. The only class this act
#: can select — the person-facing two are the sends' (arcs 4b/4c).
FLOOR_CLASS = "operator_attestation"



def _verification_basis(conn, *, tenant_id: str, card_id: str) -> dict:
    """Read a published class basis under source X, without routing eligibility.

    Named-human metadata is a declaration, not authentication/case authority.
    The caller must separately authorize the act in this same owned unit.
    No refused human-source branch fetches protected event payload.
    """
    enter_security_admission(conn, tenant_id=tenant_id)
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT r.covered, r.prior_source, r.unresolved,
                   e.event_id, e.seq, e.literal, e.actor_type, e.actor_ref,
                   EXISTS (SELECT 1 FROM spine.event_staging_outcomes o
                           WHERE o.tenant_id = e.tenant_id
                             AND o.staging_id = e.fold_staging_id
                             AND o.event_id = e.event_id)
            FROM spine.ratification_source_state(%s::uuid, %s::uuid) r
            LEFT JOIN LATERAL (
                SELECT tenant_id, event_id, seq, literal, actor_type, actor_ref, fold_staging_id
                FROM spine.events
                WHERE tenant_id = %s AND card_id = %s AND literal = ANY(%s)
                ORDER BY seq DESC LIMIT 1
            ) e ON true
            """,
            (tenant_id, card_id, tenant_id, card_id, list(RATIFICATION_LITERALS)))
        human = cur.fetchone()
        if human is None or not human[0]:
            raise ValueError("Verification requires qualified ratification-source coverage.")
        if human[2]:
            raise ValueError("Verification waits for unresolved ratification source history.")
        if human[3] is not None:
            if (not human[1] or not human[8] or human[6] != "human"
                    or not isinstance(human[7], str) or not has_visible_character(human[7])):
                raise ValueError("The latest ratification does not establish a published named-human choice.")
            cur.execute(
                "SELECT payload FROM spine.events WHERE tenant_id = %s AND card_id = %s "
                "AND event_id = %s AND seq = %s AND literal = %s",
                (tenant_id, card_id, human[3], human[4], human[5]))
            selected = cur.fetchone()
            if selected is None or not isinstance(selected[0], dict):
                raise ValueError("The exact published ratification is unavailable.")
            leaf = selected[0].get("issue_class")
            if not isinstance(leaf, str) or not has_visible_character(leaf):
                raise ValueError("The latest published human ratification has no issue leaf.")
            return {"leaf": leaf, "leaf_source": "human",
                    "source_event_id": str(human[3]), "source_seq": int(human[4]),
                    "source_literal": human[5]}
        if human[1]:
            raise ValueError("Retained human history has no exact published ratification.")
        # Qualified absence only. Latest route wins; a later manual/legacy route
        # must not expose an older machine basis by filtering before LIMIT.
        cur.execute(
            "SELECT e.event_id, e.seq, e.actor_type, e.actor_ref, "
            "EXISTS (SELECT 1 FROM spine.event_staging_outcomes o "
            "WHERE o.tenant_id=e.tenant_id AND o.staging_id=e.fold_staging_id "
            "AND o.event_id=e.event_id) FROM spine.events e "
            "WHERE e.tenant_id=%s AND e.card_id=%s AND e.literal='route.resolved' "
            "ORDER BY e.seq DESC LIMIT 1", (tenant_id, card_id))
        route = cur.fetchone()
        if (route is None or route[2:4] != ("system_job", "route.resolve") or not route[4]):
            raise ValueError("No published machine routing basis establishes this card's verification class.")
        cur.execute(
            "SELECT payload FROM spine.events WHERE tenant_id=%s AND card_id=%s "
            "AND event_id=%s AND seq=%s AND literal='route.resolved'",
            (tenant_id, card_id, route[0], route[1]))
        selected = cur.fetchone()
        if selected is None or not isinstance(selected[0], dict):
            raise ValueError("The exact published machine route is unavailable.")
        payload = selected[0]
        leaf, run_ref = payload.get("leaf"), payload.get("u2_run_id")
        if (payload.get("leaf_source") != "machine" or not isinstance(leaf, str)
                or not has_visible_character(leaf) or not isinstance(run_ref, str)):
            raise ValueError("This route lacks its sealed leaf and U2 reference; F-010 leaves legacy backfill to a separately doored cure.")
        try:
            run_id = str(UUID(run_ref))
        except (ValueError, TypeError, AttributeError) as exc:
            raise ValueError("The published route has a malformed U2 run reference.") from exc
        # F-010 names this published route as the retained verification basis.
        # Producer-time validation bound the contemporaneous run/card/leaf;
        # do not make attestation depend on source-clocked ai_runs output.
        return {"leaf": leaf, "leaf_source": "machine", "u2_run_id": run_id,
                "source_event_id": str(route[0]), "source_seq": int(route[1]),
                "source_literal": "route.resolved"}


def attest_verification(conn, *, tenant_id: str, card_id: str,
                        actor_ref: str, reason_code: str, evidence: str,
                        override_reason: str | None = None) -> dict:
    """Require an existing typed tenant owner; acquire source X before locks.

    A NAMED OPERATOR attests that the work holds, under a ratified
    reason code, with typed evidence — and the card's resolve axis takes
    its last edge.

    Raises `LookupError` when no such card is readable in this tenant (the
    acting route answers its flat 404), `ValueError` for every refusal
    with its own sentence: a blank name or evidence; a card not at
    `('active', 'work_done')`; a reason code outside the six rows; no
    ratified leaf, or a leaf the map has no row for (`unknown`); a
    weakening with no override reason, or an override reason where the
    map's class is already the floor.
    """
    if not has_visible_character(actor_ref):
        raise ValueError(
            "an attestation is a HUMAN act and carries the human's name — "
            "verified work that nobody vouched for is paperwork, which "
            "§5.4 says never mints verified_resolved")
    if not has_visible_character(evidence):
        raise ValueError(
            "an attestation carries its evidence — what was tested, how, "
            "and what was observed. A blank line is not evidence; it is the "
            "absence of any wearing the shape of a field, and paperwork "
            "alone never mints verified_resolved (§5.4)")
    actor = {"type": "human", "ref": actor_ref}
    enter_security_admission(conn, tenant_id=tenant_id)
    with conn.transaction():
        with conn.cursor() as cur:
            assert_tenant_transaction(cur, tenant_id)
            # Source X is already held; take the card lock once, strongest.
            cur.execute("SELECT base, resolve FROM spine.cards WHERE "
                        "tenant_id = %s AND card_id = %s FOR UPDATE",
                        (tenant_id, card_id))
            row = cur.fetchone()
            if row is None:
                raise LookupError(
                    f"no card {card_id!r} is readable in this campus")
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
            if reason_code not in codes:
                raise ValueError(
                    f"{reason_code!r} is not one of the ratified attestation "
                    f"reason codes ({' · '.join(codes)}; verification-map/v0, "
                    "D-058). Each of those is a reason a person-facing class "
                    "was UNAVAILABLE — an inconvenient ride-back window is "
                    "not among them, and attestation is the floor, never a "
                    "convenience downgrade")
            basis = _verification_basis(conn, tenant_id=tenant_id, card_id=card_id)
            leaf = basis["leaf"]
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
            payload = {
                "class": FLOOR_CLASS,
                **basis,
                "reason_code": reason_code,
                # AS TYPED — `triage/ratify.py`'s law: refuse or accept,
                # never silently mutate a line about to be sealed.
                "evidence": evidence,
                "actor": actor_ref,
                "_actor": actor,
            }
            if mapped != FLOOR_CLASS:
                if override_reason is None or not has_visible_character(
                        override_reason):
                    raise ValueError(
                        f"the map verifies {leaf!r} by {mapped!r}; attesting "
                        "it instead is a WEAKENING to the floor class, and "
                        "D-058 records a class override with its old and new "
                        "class, the actor, a reason and the evidence — no "
                        "override reason was given. Attestation is never a "
                        "convenience downgrade: say, in your own words, why "
                        "the people this class would have asked could not be")
                payload["override"] = {
                    "old": mapped, "new": FLOOR_CLASS, "actor": actor_ref,
                    "reason": override_reason, "evidence": evidence}
            elif override_reason is not None:
                raise ValueError(
                    f"the map already verifies {leaf!r} by {FLOOR_CLASS!r}: "
                    "there is no class to override, and a reason recorded "
                    "against a change that did not happen is a false record")
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES "
                "(%s, %s, 'verification.class_selected', %s)",
                (tenant_id, card_id, json.dumps(payload)))
        # §5.9's last resolve transition, through the statespec's engine:
        # the CAS re-asserts the tuple this transaction read under its
        # lock, and `verification.confirmed` is REFINEMENT's own word.
        commit_action(conn, tenant_id, card_id, "resolve_verified",
                      {"class": FLOOR_CLASS, **basis,
                       "reason_code": reason_code, "_actor": actor},
                      expect_base="active", expect_resolve="work_done")
    return {"card_id": str(card_id), "resolve": "verified_resolved",
            "class": FLOOR_CLASS, "attested_by": actor_ref}
