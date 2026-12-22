"""F5 — THE FOLD REFUSES TO MISATTRIBUTE A HUMAN'S ACT.

**THE DEFECT, DRIVEN BEFORE IT WAS CURED.** `store/fold.py` defaulted a
MISSING `_actor` to `system_job` / `unattributed`. For a machine's own act
that is the honest answer. For a literal that exists to record A NAMED
HUMAN'S act it meant the machine could inherit that act by omission. The
docket at `fold.py:85` said so; this is what running it printed, against the
tree before the cure existed:

    fold_staging returned: {'sealed': 1, 'quarantined': 0}
    SEALED INTO THE CHAIN: [('quarantine.readmitted', 'system_job',
                             'unattributed')]
    QUARANTINED:           []

A `quarantine.readmitted` — 0102's word for a NAMED HUMAN reversing the
machine's destruction of a member's report — sealed into the permanent chain
attributed to a system job, green, with nothing anywhere going red. Only
`test_console_quarantine.py::test_the_REVERSAL_SEALS_…` could catch it, by
asserting `actor_type == 'human'` for that ONE literal; nothing forced the
class.

**WHAT IS HELD HERE.**

  1. THE F5 DRIVE ITSELF, now quarantined — the drive above re-run, asserting
     the outcome inverted: nothing sealed, the row preserved whole, the reason
     naming the defect, the chain not stalled;
  2. THE DEFAULT'S LAWFUL HALF SURVIVES — a MACHINE literal with no `_actor`
     still seals as `system_job` / `unattributed`, because a worker's own act
     honestly is one;
  3. THE SET, PINNED WITH BOTH TEETH — every member refuses without its human
     and seals with one (remove a member → its leg goes RED), and every
     production site that can seal with a human actor is CLASSIFIED (a new
     human-act writer outside the set → RED);
  4. A BLANK REF IS NOT A HUMAN — `actor_ref` is NOT NULL in 0002 and the
     empty string satisfies NOT NULL, so the schema cannot hold this one;
 4b. AND THE LINE THE REFUSAL STOPS AT — a producer that EXPLICITLY declares
     a machine on a human-act literal still folds, faithfully, and is
     answered by the boundary above. That line was drawn by a witness, not
     by taste (see the test);
 4c. THE ONE MEMBER-FACING LITERAL, END TO END — a whitespace `reporter_ref`
     (client-reachable on BOTH intake surfaces) lands as `anonymous` and
     SEALS. Seven of the eight literals had an upstream guard;
     `report.received` did not, and this cure made that gap cost a real
     report until `intake.py` normalised it;
 4d. THE SHAPE THE VERIFIER CAN REPRODUCE — an `_actor` wider than
     {type, ref} is refused for EVERY literal, because `proof/verify.py`
     recomputes from the two columns and one extra key makes the shipped
     verifier call a lawful chain broken;
  5. THE DEAD-LETTER SURFACE SHOWS IT HONESTLY — C4-3's reader carries the
     machine's new sentence VERBATIM and still refuses to offer a re-admit on
     a row that is not a report.

**SABOTAGES DRIVEN, NOT PREDICTED — and the drives CORRECTED me twice, plus
once in production.** Every line below is a mutation applied to the tree and
the RED it actually printed, against the guard as it finally stands:

  * delete the whole `literal in HUMAN_ACT_LITERALS` guard → **12
    failures**: 1, 3's eight no-human legs, 3's second tooth, 4, 5. The
    first line printed is this docstring's own
    `{'sealed': 1, 'quarantined': 0}`;
  * delete the `not declared` clause, keeping the blank-ref half → **10
    failures**: 1, 3's eight no-human legs, 5. 4 stays GREEN — a blank-ref
    human still has a blank ref — and that is why 4 has its own isolating
    mutation rather than sharing this one;
  * delete the blank-ref clause, keeping `not declared` → **2 failures**: 4,
    and 3's second tooth (the deleted clause carries `fold.py`'s only
    `"human"` token, and the count is pinned — incidental, and real);
  * widen the set to a machine literal (`notice.drafted`) → **2**: 2 fails,
    3 errors on the missing fixture;
  * DROP a member (`quarantine.readmitted`) → **2 failures**: 1, and 3's
    SECOND tooth. **PREDICTED as "reddens that member's leg in 3"; it does
    NOT** — tooth one iterates the set, so a dropped member's legs stop
    EXISTING, which is a pin grading itself. What catches it is tooth two:
    `intake/damper.py` still declares the literal and nothing classifies it
    any more. That is the whole reason the second tooth reads the SOURCE
    rather than the set;
  * add a human-actored staging site in production and leave it
    unclassified (`notify/reassess.py`) → **1 failure**: 3's second tooth,
    naming the module;
  * TIGHTEN the guard to refuse a declared machine actor
    (`actor.get("type") != "human"`) → **1 failure here (4b) and 1 in
    `test_confession.py` (leg d)**. This is the correction that landed in
    PRODUCTION: the cure's first version was written that way, its comment
    said the opposite, and the confession sabotage caught the disagreement.
    See 4b;
  * revert `intake.py`'s `reporter_ref` normalisation → **1 failure**: 4c
    alone;
  * delete the `set(actor) != {"type","ref"}` clause → **1 failure**: 4d
    alone.

**AND THE FOUR EVASIONS OF TOOTH TWO, driven after a door proved the first
version of that scan was one token wide** (it counted the text `'"human"'`).
Each is a human actor added to production in a spelling the text count
missed; each now reddens tooth two:

  * **A** `'human'` single-quoted, in `notify/reassess.py` → RED, naming the
    module;
  * **B** `dict(type='human', ref=...)` instead of a dict display → RED;
  * **C** `_KIND = "human"` bound above `{"type": _KIND}` → RED (the
    constant is still in the module's AST);
  * **D** a NEW `_ACTS` entry in `notify/lifecycle.py` sealing
    `notice.corrected` — **no mention of `human` anywhere in the diff**, so
    NO scan of that module can see it. RED anyway, and by the other half of
    the cure: lifecycle's literals are DERIVED from `_ACTS`, so the new one
    arrives unclassified. Verbatim: *"notify/lifecycle.py seals
    'notice.corrected' with a human actor and the literal is in neither set
    — the exact hole the F5 docket named, one literal over"*. Against the
    hand-listed version the door ran D and the whole suite stayed GREEN.

**ISOLATED TENANT** — `fold_staging` folds ALL of a tenant's staged rows, so
this owns its own campus (`test_proof_chain.py`'s own reasoning) and nothing
it folds can disturb another module's chain.
"""
import ast
import json
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console.quarantine_read import (  # noqa: E402
    read_quarantine)
from packages.spine.api.app import ReportIn  # noqa: E402
from packages.spine.api.session import WitnessedOperator  # noqa: E402
from packages.spine.intake.damper import submit_report  # noqa: E402
from packages.spine.intake.tripwire import TRIPWIRE_VERSION  # noqa: E402
from packages.spine.notify.lifecycle import _ACTS  # noqa: E402
from packages.spine.store.fold import (  # noqa: E402
    HUMAN_ACT_LITERALS, fold_staging)
from packages.spine.statespec.model import CLOSED_LITERALS  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.handoff import (  # noqa: E402
    claim_handoff, ratify_artifact, revoke_artifact)

T = "00000000-0000-4000-8000-0000000000f5"

#: **THE HUMAN-ACT LITERALS THAT CARRY NO CARD — 0127's `card_scope` arm,
#: copied, not chosen.** 0127 re-cuts `spine.events.card_scope` with one arm
#: of its own: `card_id IS NULL AND payload ? 'scope' AND literal IN
#: ('emergency_handoff.artifact_ratified','emergency_handoff.artifact_revoked')`
#: — exactly these two — and its `eh_artifact_shape` refuses either one ON a
#: card, at staging and at the seal. They are the tenant's standing authority
#: and its reversal, not an act on any report. The generic `_stage(card, …)`
#: therefore cannot drive them, and tooth one gives them their own arm (see
#: `_card_free_legs`): an ARM that drives them, never an exclusion that skips
#: them.
# ponytail: copied from 0127's SQL, not read from the database; derive it
# from `pg_get_constraintdef` of `card_scope` if a later migration adds a
# third card-free human act.
_CARD_FREE_HUMAN_ACTS = frozenset({
    "emergency_handoff.artifact_ratified",
    "emergency_handoff.artifact_revoked",
    # (2026-11-25, issue #528) a shield seat's answer to a record request,
    # card-less by card_scope's existing arm (0136: `access.door_answered`
    # with a `scope`): a person who asked at `/ask` has no card. Its own
    # branch in `_card_free_legs` drives it through its producer,
    # `record_requests.answer`.
    "access.door_answered",
    # (2026-12-07, Phase 3 [P1] serious-event mode): `degrade.*` is strictly
    # card-less (`card_id IS NULL AND payload ? 'scope'`, 0003/0136 card_scope
    # law). Driven card-free through `serious_event.activate_serious_event_mode`
    # and `serious_event.stand_down_serious_event_mode` in `_card_free_legs`.
    "degrade.entered",
    "degrade.exited"})

#: THE PRODUCTION ROOT this file sweeps. `parents[1]` is `packages/spine`.
SPINE = pathlib.Path(__file__).resolve().parents[1]

#: **LITERALS THAT MAY LAWFULLY BE EITHER** — an act a human performs and a
#: machine also performs, each ratified. `system_job` is TRUE for these when
#: the machine did it, so they are NOT in the refusing set, and naming them
#: here is what keeps that an argued exclusion rather than an omission.
#:
#: (2026-10-01, EM-1, the founder's ruling 126: `redirect.contact_attempted`
#: is two-handed too — the member surface and the governed worker are
#: machines, a named person logs their own attempt — and it is NOT here.
#: It sits in the refusing set on `fold.py`'s dated ground: every one of its
#: writers DECLARES its actor, so the fold still seals a declared machine
#: faithfully (P-5) and quarantines only an omitted or nameless human.
#: Seated here, an actor-less attempt would fold as the machine's; no writer
#: of that literal omits its actor, so there is no true omission to excuse.)
MIXED_ACTOR_LITERALS = frozenset({
    # Q-35, ruled 2026-08-08: a sweeper may expire a notice on the clock a
    # human already set. `expire_notice` is a human's; `expire_due_notices`
    # passes `actor_type="system_job"`.
    "notice.expired",
    # `manual_route` seals a human's placement; `routing_success` seals the
    # graph's. REFINEMENT maps both to this one literal.
    "route.resolved",
    # a human keys in a `push_failed` order (`manually_entered`); the wire
    # links every other one.
    "workorder.linked",
    # F-008 (A), 2026-09-24: the console close seals the SESSION's human;
    # their close (`record_poll`), an abandoned draft and the store's own
    # machine close (`close_work_order` with no `actor_ref`) are
    # `system_job`, each true. Whether `done` must be a human's word is
    # not in the ruling's text — his, not this set's.
    "workorder.closed",
    # access.py (E10.2, 2026-10-31): a witnessed operator's read seals the
    # seat (`human`); an unwitnessed reader (a receipt link's holder, the
    # open `/queue` and `/evidence` reads) seals `system_job` with the
    # route's scope, because no person is proven there. Each is true; the
    # lead's D7, on MD-4's reasoning for its own seal.
    "access.member_view",
    # it inherits the notice-ending's actor in `lifecycle.py` (human when a
    # person resolved, system_job when the sweeper expired); `send.py`'s own
    # is always the sweep.
    "delivery.endpoint_suppressed",
    # ~~ARC 4a (2026-09-02): `verification.py::attest_verification` seals
    # both with the attesting HUMAN — the first producer either word has
    # ever had. MIXED, not HUMAN, because the founder's ratified map
    # (D-058, 2026-07-28) gives each a MACHINE half the sends (arcs
    # 4b/4c) will perform: a class is SELECTED by the map's per-leaf
    # default and PROMOTED by the engine ("ride-back defaults PROMOTE to
    # affected_sample when the engine finds people beyond the reporter;
    # never auto-demote"), and a sample is CONFIRMED on the completion
    # floor ("success requires the completion floor and zero unresolved
    # negative responses"). Seating them HUMAN would make the fold
    # refuse those ratified machine acts the day they land; 4b/4c may
    # move them, with the fold's own witness, if the founder rules the
    # confirmation a human's alone.~~ — **RE-SEATED HUMAN the same day
    # (the re-door's H2); old words kept because they were half right and
    # the wrong half is the lesson. D-058 DOES give each word a machine
    # half — for arcs 4b/4c, which do not exist. TODAY the only producer
    # is a human, and NOTHING AT RUNTIME READS THIS SET: what binds is
    # `store/fold.py::HUMAN_ACT_LITERALS`, and with both words absent from
    # it the door drove an `_actor`-less staging of either folding as
    # `('…','system_job','unattributed')`, quarantined `[]` — the F5
    # shape, for the act that ends a card's work. The precedent is
    # `claim.ratified`: seated HUMAN until a machine producer exists;
    # 4b/4c re-seat with their producer and evidence. Both words now sit
    # in the refusing set (`fold.py`) and are named below by a witness
    # tooth one cannot grow.**
})

#: **`notify/lifecycle.py`'S LITERALS ARE DERIVED FROM `_ACTS` ITSELF, NEVER
#: HAND-LISTED.** A door drove the reason: a NEW `_ACTS` entry — a new
#: human-act literal, riding `_end_notice`'s `actor_type` default — adds no
#: new `"human"` anywhere, so no scan of this module can see it. Hand-listing
#: made that a green pin over a re-created F5 defect. Derived, the new
#: literal is in this tuple BY CONSTRUCTION and the classification check
#: below is what refuses it. `delivery.endpoint_suppressed` joins it because
#: `_end_notice` seals the held rows with the SAME actor as the ending.
_LIFECYCLE_LITERALS = tuple(sorted(
    {literal for literal, *_rest in _ACTS.values()}
    | {"delivery.endpoint_suppressed"}))

#: **EVERY PRODUCTION SITE THAT NAMES THE ACTOR TYPE `human` IN CODE, AND
#: WHAT IT CAN SEAL.** Swept 2026-08-15 over every `.py` under
#: `packages/spine/` outside `tests/`, by AST — see the test. The COUNT is
#: pinned, not just the file: a second human act inside a module already on
#: this list would slip past a file-set check.
#:
#: **THE DISCLOSED CEILING, NAMED RATHER THAN OVERSTATED** (the same
#: discipline `_init_runnables` keeps in `statespec_shards.py`). The scan
#: reads STRING CONSTANTS, so it sees `"human"` and `'human'` and
#: `dict(type='human')` and a `kind = "human"` bound one line up. It CANNOT
#: see a type this module never spells — `"hum" + "an"`, a value imported
#: from elsewhere, a column read at runtime. That hole is not closed here
#: and is not claimed to be. The one PARAMETERISED writer that exists today
#: (`lifecycle.py`) is covered by derivation above, not by the scan.
HUMAN_ACTOR_SITES = {
    # ── the staging writers ──
    "intake/intake.py": (1, ("report.received",)),
    "intake/damper.py": (1, ("quarantine.readmitted",)),
    "notify/compose.py": (1, ("notice.approved",)),
    # ~~"notify/correction.py": (1, ("correction.issued",)),~~ — TWO since
    # U11g (2026-09-24): `reopen_for_correction` seals `card.reopened` in
    # the reopening human's name. The second tooth fired on it, and this is
    # its answer.
    "notify/correction.py": (2, ("correction.issued", "card.reopened")),
    "notify/restore_reach.py": (1, ("restore_reach.resolved",)),
    # ONE mention (`actor_type: str = "human"`), FIVE literals, derived.
    "notify/lifecycle.py": (1, _LIFECYCLE_LITERALS),
    "route/apply.py": (1, ("route.resolved",)),
    # THE PIN'S SECOND TOOTH FIRED, AND THIS IS THE ANSWER IT DEMANDED.
    # `fold.py` held `claim.ratified` out of HUMAN_ACT_LITERALS because no
    # producer existed and its payload shape was unspecified; THE THIRTEENTH
    # COUNCIL specified it (ruling ②) and `triage/ratify.py` is the producer.
    # TWO mentions: `ratify` and `dispose_not_campus` each seal their own
    # named human, and neither may be a system job.
    # THREE literals since 2026-08-29 (his supersession ruling; 0123) and
    # STILL two mentions — deliberately, and it is the reason the COUNT and
    # the LITERALS are pinned separately. `ratify()` seals one of two words
    # from ONE `{"type": "human", …}` dict: `claim.ratified` the first time
    # a card is ratified, `claim.reratified` every time after. A pin that
    # derived literals from the mention count would have missed the second
    # word entirely, which is the F5 shape one literal over.
    "triage/ratify.py": (2, ("claim.ratified", "claim.reratified",
                             "report.dispositioned")),
    # M5a (ruling ④): the operator's acknowledgment that releases §5.8's
    # hold — ONE mention, sealing the releasing human's own name. The
    # first cut staged "operator" (outside 0002's vocabulary) and the row
    # QUARANTINED at the fold; the through-the-fold witness in
    # test_overlay_release holds the whole journey now.
    # ~~"triage/release.py": (1, ("redirect.handoff_confirmed",)),~~ — TWO
    # since EM-1 (2026-10-01, the founder's ruling 126): the second tooth
    # fired on `record_contact_attempt`, which seals
    # `redirect.contact_attempted` in the recording human's own name from
    # its OWN `"human"` (no builder shared with `confirm_handoff`), and
    # this is its answer. Measured by this sweep at EM-1's build: 2.
    "triage/release.py": (2, ("redirect.handoff_confirmed",
                              "redirect.contact_attempted")),
    # R-2 (2026-08-28): §5.4's write path seals — the dispatcher's act
    # and the assignee's own. FIVE mentions since the 4AM council's
    # assign forks (2026-08-29, 0122): assign_card's seal, acknowledge's,
    # reassign's TWO (the old row's closure AND the new row's
    # assign.assigned, both in the redirecting human's name), and
    # acknowledge_on_behalf's (the DISPATCHER's own act — its actor is
    # the closer, never the absent assignee).
    "assign/store.py": (5, ("assign.assigned", "assign.acknowledged",
                            "assign.reassigned",
                            "assign.acknowledged_on_behalf")),
    # THE PAGE LANE (2026-08-28): the on-call's own answer — ONE mention,
    # sealing the acknowledging human's name. The sweep's two literals
    # (page.sent / page.stale_escalated) are system acts, not counted.
    "paging.py": (1, ("page.acknowledged",)),
    "page_delivery.py": (1, ("page.manual_fallback_recorded",)),
    # THE LAST MILE (2026-08-30): the pin's second tooth fired a SECOND
    # time, and this is its answer. `fold.py` held
    # `protect.obligation_discharged` out of HUMAN_ACT_LITERALS because it
    # "has NO PRODUCER anywhere"; `protect.py::discharge_audience` is that
    # producer — the first writer of `spine.audiences.status` ever — and
    # the payload shape it seals is ARCHITECTURE §5.9's own
    # (`{audience_ref, reason, ratified_by}`), not the build's. ONE
    # mention, sealing the discharging human's own name.
    "protect.py": (1, ("protect.obligation_discharged",)),
    # ARC 4a (2026-09-02): §5.4's verification FLOOR — the operator's
    # attestation. ONE mention (one `_actor` dict, reused by both seals;
    # the AST count is the pin), TWO literals: the class selection it
    # stages itself and the confirmation `commit_action` stages from
    # REFINEMENT with the same payload actor. ~~Both argued MIXED above.~~
    # **Both seated HUMAN (the re-door's H2, 2026-09-02; MIXED's struck
    # block says why).**
    "verification.py": (1, ("verification.class_selected",
                            "verification.confirmed")),
    # 2026-09-30 (the ride-back ask, U-RP; maker 4718; rulings 134–137):
    # ONE mention (`_human`, one dict builder reused by all three seals,
    # measured by this sweep), THREE literals — the named operator's
    # approval staged as `class_selected`, and the reporter's Yes and No
    # by the ask's link (`reporter-of:<report_id>`), which `commit_action`
    # stages from REFINEMENT as `confirmed` and `negative`.
    "ride_back.py": (1, ("verification.class_selected",
                         "verification.confirmed",
                         "verification.negative")),
    # TWO since F-008 (A) (2026-09-24): the manual entry's keying human,
    # and `close_work_order`'s `actor_ref` — the console close's human.
    "workorder/store.py": (2, ("workorder.linked", "workorder.closed")),
    # 2026-10-11 (the appeal, ruling 252; maker 4976): TWO mentions — the
    # appellant's own `appeal.opened` (by the identity the report door
    # holds) and the witnessed seat's `appeal.answered`. The route between
    # them, `appeal.routed`, is the machine's and is not counted.
    # ~~"appeal.py": (2, ("appeal.opened", "appeal.answered")),~~ — THREE
    # since AP1 (2026-11-22, issue #481): the second tooth fired on
    # `_recorded_appeal_hit`, and this is its answer. The third mention is
    # NOT a producer: its inner `verdict` compares the actor ALREADY
    # RECORDED on a prior `appeal.opened` (the staged `_actor`, and the
    # sealed row's `actor_type`/`actor_ref`) with `{"type": "human", "ref":
    # "reporter-of:<report_id>"}`, so that a new hit collapses only into an
    # appeal its own receipt's holder opened. It stages nothing and adds no
    # literal — a READ, as `triage/handoff.py`'s two are below — so the
    # literals stay the two producers' and only the count moves (the count
    # and the literals are pinned separately; see `triage/ratify.py`).
    # Measured by this sweep at AP1's build: 3.
    # ~~"appeal.py": (3, ("appeal.opened", "appeal.answered")),~~ — FOUR
    # since issue #651 (2026-11-22; decision #626): the second tooth fired on
    # `take_over_appeal`, and this is its answer. A seat that takes an appeal
    # over seals `appeal.routed{to, from, reason}` in its own name, so ~~"The
    # route between them, `appeal.routed`, is the machine's and is not
    # counted"~~ (above): the word is two-handed now and sits in the fold's
    # refusing set; the machine's own route declares `system_job` and still
    # folds (P-5). The answer's and the opening's mentions are unchanged, and
    # the routing's and the contested reader's SQL spell `'human'` inside
    # longer strings, which this AST count does not see (its ceiling, above).
    # Measured by this sweep at #651's build: 4.
    "appeal.py": (4, ("appeal.opened", "appeal.answered", "appeal.routed")),
    # (2026-11-25, issue #528) ONE mention (`_human`, one dict builder reused
    # by the answer's, the pass's and the bulk answer's seals), ONE literal:
    # a shield seat's `access.door_answered`, card-less. Measured by this
    # sweep at #528's build: 1.
    "record_requests.py": (1, ("access.door_answered",)),
    # (issue #854) ONE mention (`_human_actor`, reused by legal hold and manual
    # pause/resume seals), FOUR literals: `retention.hold_placed`,
    # `retention.hold_lifted`, `retention.clock_paused`, and
    # `retention.clock_resumed`. All four sit in `HUMAN_ACT_LITERALS` so a
    # missing/nameless actor quarantines while explicit `worker.retention`
    # `system_job` pause/resume declarations fold faithfully.
    "retention.py": (1, ("retention.hold_placed", "retention.hold_lifted",
                         "retention.clock_paused", "retention.clock_resumed")),
    # ── NOT staging writers: the ENFORCER and a READ ──
    # (and, since PR-120, a SECOND read — `triage/handoff.py`, last below)
    # `store/fold.py` is the refusal itself — the one site that ASKS the
    # question rather than answering it. The scan found it on its first
    # run, which is the tooth working: the cure's own line had to be
    # classified before the pin would go green.
    "store/fold.py": (1, ()),
    # _verify_leaf_sources reads the sealed actor_type on a machine-derived
    # verification selection. The verification and ride-back writers are
    # classified above. The verifier stages no literal.
    "proof/verify.py": (1, ()),
    # `confession.py:1106` refuses a correction whose SEALED actor_type is
    # not human — the boundary, one layer above this fold.
    # ~~"notify/confession.py": (1, ()),~~ — TWO since U11f (2026-09-24):
    # the confession's own `impact.expanded` seal, in the naming human's
    # name. The second tooth fired on it, and this is its answer.
    # ~~"notify/confession.py": (2, ("impact.expanded",)),~~ — ONE again
    # since U11f-b (2026-09-24): the reopen rides the mint's
    # `impact.assessed` and stages no seal of its own, so the refusal above
    # is the module's only mention. The second tooth fired on the removal
    # (found 1, pinned 2), and this is its answer.
    "notify/confession.py": (1, ()),
    # PR-120 (0127, the governed emergency handoff): THE PIN'S SECOND TOOTH
    # FIRED on `triage/handoff.py`, and this is its answer. TWO mentions and
    # NEITHER is a producer: both sit in `_proof_status`, comparing the
    # artifact's `ratification_proof` `_actor` with `{"type": "human", …}`
    # and the sealed row's actor with `("human", ratified_by)` — a READER of
    # the sealed proof. The PRODUCER is 0127's own SQL: `eh_artifact_record`
    # and `eh_revocation_record` stage both facts card-free, the ratifying
    # human's `_actor` carried in `ratification_proof` and the revoking
    # human's in the revocation's payload — a writer this sweep of `*.py`
    # cannot see (the docstring's class D: a human-act literal no scan of a
    # module can find), so the two literals are listed HERE BY HAND, unlike
    # the reads above that list none: nothing else names them to the
    # classification check. Their human is held at the fold by `fold.py`'s
    # `HUMAN_ACT_LITERALS` (tooth one drives both, card-free), and the
    # ratification's once more by `eh_artifact_proof`, which refuses as
    # authority a proof whose actor is not the ratifying human.
    # ponytail: SQL producers are hand-listed; a later migration staging a
    # human act from SQL is invisible here until a sweep of `db/migrations`
    # for `INSERT INTO spine.event_staging` literals joins this one.
    "triage/handoff.py": (2, ("emergency_handoff.artifact_ratified",
                              "emergency_handoff.artifact_revoked",
                              "redirect.handoff_progress")),
    # E10.2 (2026-10-31): the one writer of access seals. TWO mentions:
    # `seal()` writes the seat's `{"type": "human", …}`, and `stage()`
    # checks `actor.get("type") == "human"` when exempting witnessed numeric
    # seat handles from phone-PII false positives. The export's word is
    # HUMAN (`fold.py`), the member view MIXED (above).
    "access.py": (2, ("access.export_generated", "access.member_view")),
    # Phase 3 [P1] serious-event mode: ONE mention (`_human_actor`, one dict
    # builder reused by activate, renew, and stand-down), TWO literals seated
    # in `fold.py::HUMAN_ACT_LITERALS` (explicit `system_job` on automatic TTL
    # expiry still folds faithfully under P-5; omitted/blank `_actor` quarantines).
    "notify/serious_event.py": (1, ("degrade.entered", "degrade.exited")),
    # Phase 3 [P0] dual_control.py (0157): ONE mention (`_HUMAN_ACTOR_TYPE`),
    # sealing `access.holder_registered` (seated in `fold.py::HUMAN_ACT_LITERALS`
    # on `appeal.routed`/`redirect.contact_attempted`'s ground: every writer
    # declares its actor explicitly, so omitted or blank human `_actor`
    # quarantines while explicit `system_job` worker seals fold per P-5).
    "dual_control.py": (1, ("access.holder_registered",)),
    # `api/console_api.py` is ABSENT on purpose: its only mention is inside
    # a DOCSTRING, and an AST scan reads the docstring as one constant whose
    # value is the whole paragraph. Prose about a seal seals nothing.
}

#: One payload per human-act literal, carrying the keys its real producer
#: carries. FIXTURES, not assertions — what is asserted is the fold's answer.
_HUMAN_ACT_PAYLOADS = {
    "report.received": {"channel": "member_web", "tier": "unverified"},
    # issue #528: shaped as `record_requests.answer` seals it (card-less;
    # driven by `_card_free_legs` through that producer, so this row is the
    # shape on record, not the payload the leg stages). Its `request_ref` is
    # a commitment under the request's salt, never the request's id.
    "access.door_answered": {"scope": "record_request",
                             "request_ref": "hmac-sha256-v1:" + "0" * 64,
                             "answer_class": "proofing_needed"},
    "quarantine.readmitted": {"quarantine_id": "q-1",
                              "readmitted_by": "dean-rivera"},
    "notice.approved": {"notice_id": "n-1", "approval_id": "a-1"},
    "notice.rejected": {"notice_id": "n-1", "reason": "not this wing"},
    "notice.withdrawn": {"notice_id": "n-1", "reason": "drafted in error"},
    "notice.resolved": {"notice_id": "n-1", "reason": "the water is back"},
    "correction.issued": {"corrects_event_id": "e-1", "reason": "wrong exit",
                          "harmed_recipients": []},
    "restore_reach.resolved": {"task_id": "t-1",
                               "resolved_by": "dean-rivera"},
    # §5.9's two triage exits (2026-08-27). The ratification's shape is the
    # founder's own (THE THIRTEENTH COUNCIL, ruling ②): the claims a human
    # closed, in the event's payload, with no projection row invented.
    "claim.ratified": {"issue_class": "access.egress_blocked",
                       "entities": ["space-halvorsen-1"],
                       "urgency": "urgent", "safety_adjacent": True,
                       "ratification_reason": "the only step-free route"},
    # the supersession (his ruling 2026-08-29; 0123), shaped as `ratify()`
    # seals it on a card that already carries a ratification: the claims it
    # now carries, its own typed reason, and `supersedes_seq` — the CHAIN
    # POSITION of the ratification it replaces, never an `event_id` (the
    # export format binds `seq` inside the canonical bytes and calls
    # `event_id` a transport identifier the proof does not cover).
    "claim.reratified": {"issue_class": "access.egress_blocked",
                         "entities": ["space-halvorsen-1"],
                         "urgency": "routine", "safety_adjacent": False,
                         "ratification_reason": "the stair reopened at 06:00",
                         "supersedes_seq": 1},
    "report.dispositioned": {"disposition": "not_campus",
                             "disposition_reason": "the city's road, not ours"},
    # THE DISCHARGE LAW's seal (THE LAST MILE, 2026-08-30), shaped as
    # `protect.py::discharge_audience` seals it — which is ARCHITECTURE
    # §5.9's own three fields, not the build's. `audience_ref` carries the
    # SLOT INDEX as a string, because `spine.audiences` holds no other name
    # for an audience; that reading is disclosed in the producer's header
    # and is ⚑ on the ratification sheet.
    "protect.obligation_discharged": {
        "audience_ref": "0",
        "reason": "the wing was empty for the whole window; nobody to tell",
        "ratified_by": "dean-rivera"},
    # R-2: §5.4's two acts.
    "assign.assigned": {
        "assignment_id": "a-1", "assignee": "seat-locksmith-day",
        "by": "dispatch.rivera", "ack_deadline": "2026-08-28T10:00:00+00:00"},
    "assign.acknowledged": {"by": "seat-locksmith-day"},
    # the 4AM council's assign forks (2026-08-29, 0122), shaped as
    # assign/store.py seals them: the old assignment's closure with its
    # typed reason, and the dispatcher's own on-behalf close (`for` is
    # the absent assignee; the ACTOR is the `by` human).
    "assign.reassigned": {
        "from": "seat-locksmith-day", "to": "seat-locksmith-night",
        "by": "dispatch.rivera", "reason": "day seat is out sick"},
    "assign.acknowledged_on_behalf": {
        "for": "seat-locksmith-day", "by": "dispatch.rivera",
        "reason": "assignee radioed from the roof, hands full"},
    # M5a (ruling ④): the operator's acknowledgment that the person
    # reached the emergency channel — the act that releases §5.8's hold.
    "redirect.handoff_confirmed": {
        "by": "op.reyes",
        "reason": "member reached 911 while on the line"},
    # EM-1 (2026-10-01, ruling 126): a named human's own recorded attempt,
    # shaped as `triage/release.py::record_contact_attempt` stages it.
    # Without it tooth one would raise KeyError on the word `fold.py` now
    # refuses.
    "redirect.contact_attempted": {
        "variant": "human_recorded", "by": "dean-rivera",
        "reason": "Fictional call-back to the texter; no answer."},
    # THE PAGE LANE (2026-08-28): the on-call's answer, shaped as
    # paging.acknowledge_page seals it (card-scoped here — the fixture
    # card stands in for an escalation task's card).
    "page.acknowledged": {
        "page_id": "00000000-0000-4000-8000-000000000a9e",
        "subject_kind": "escalation_task",
        "subject_id": "00000000-0000-4000-8000-000000000a5c"},
    "page.manual_fallback_recorded": {
        "page_id": "00000000-0000-4000-8000-000000000a9f",
        "outcome": "attempted"},
    # ARC 4a (2026-09-02): §5.4's verification FLOOR, shaped as
    # `verification.py::attest_verification` seals it — the class chosen
    # (the map's own for this leaf, so no `override` block) and the edge's
    # confirmation `commit_action` stages from REFINEMENT.
    "verification.class_selected": {
        "class": "operator_attestation", "leaf": "utility.fuel_gas",
        "reason_code": "effect_requires_instrumented_or_regulated_test",
        "evidence": "regulated pressure test passed; utility cleared service",
        "actor": "dean-rivera"},
    "verification.confirmed": {
        "class": "operator_attestation", "leaf": "utility.fuel_gas",
        "reason_code": "effect_requires_instrumented_or_regulated_test"},
    # 2026-09-30 (the ride-back ask, U-RP; maker 4718; rulings 134, 135):
    # a reporter's No, shaped as `ride_back.py` seals it through
    # `resolve_reopen` — the class, the leaf, the ask, the answer and the
    # count of Nos. Without it tooth one would raise KeyError on the word
    # `fold.py` now refuses (door 4689's A13).
    "verification.negative": {
        "class": "reporter_ride_back", "leaf": "access.entrance",
        "ask_id": "00000000-0000-4000-8000-0000000000a5",
        "answer": "no", "negatives": 1},
    # ~~U11f: §5.5's `{by, reason}`, shaped as `compose_and_approve_confession`
    # seals it beside the confession slot it seats.
    # "impact.expanded": {"audience_ref": "1", "snapshot_id": "…e11f",
    #     "by": "dean-rivera", "reason": "the notice sent residents toward
    #     the closed stair"},~~ — RETIRED 2026-09-24 (U11f-b): the word left
    # `HUMAN_ACT_LITERALS` with its only producer, so tooth one no longer
    # drives it; its fixture returns with the producer his ruling brings.
    # U11g: §5.9's reopen row, shaped as `reopen_for_correction` seals it —
    # the state it reopened from and the reopening human's reason.
    "card.reopened": {
        "prior_terminal": "resolved",
        "reason": "the notice sent residents toward the closed stair"},
    # 2026-10-11 (ruling 252; maker 4976): the appeal's two human acts,
    # shaped as `appeal.py` seals them — what is contested (never the
    # appellant's words), and the answer's outcome and reason.
    "appeal.opened": {
        "appeal_id": "00000000-0000-4000-8000-0000000000a6",
        "concerns": {"kind": "report",
                     "report_id": "00000000-0000-4000-8000-0000000000a7"},
        # ~~"via": "receipt_token"~~ — 2026-10-12 (the appeals' round 6;
        # doors 5063 A4 and 5064 A8): MB-1's receipt proves the anchor now,
        # and `appeal.py` seals the tripwire's verdict and the server's
        # provenance too, so the fixture carries what its producer carries
        "tier": "unverified", "via": "receipt",
        "tripwire": {"version": TRIPWIRE_VERSION, "hit": False},
        "provenance": {"source": "member_web", "chain": "direct",
                       "time": "2026-10-11T19:00:00+00:00"}},
    "appeal.answered": {
        "appeal_id": "00000000-0000-4000-8000-0000000000a6",
        "outcome": "covered",
        "reason": "The outage notice reached this address."},
    # 2026-11-22 (issue #651): a seat's take-over, shaped as
    # `appeal.py::take_over_appeal` seals it — the seat it is now, the seat
    # that held it before, and the taker's reason.
    "appeal.routed": {
        "appeal_id": "00000000-0000-4000-8000-0000000000a6",
        "to": "r-okafor", "from": "ops-lead",
        "reason": "Fictional: the holder is away this week."},
    # PR-120 (0127): the two card-free artifact facts. **Not staged payloads
    # — REQUEST BODIES**, because nobody can type theirs: 0127 derives it
    # (ids, sha256, clock) from the artifact and revocation rows, and its
    # staging guard refuses any other. These are what the production path
    # takes (`ratify_artifact`'s `artifact_body`, `revoke_artifact`'s
    # `reason_body`); tooth one's card-free arm drives them through it, and
    # the payload each leg stages is the one 0127 staged.
    "emergency_handoff.artifact_ratified": {
        "request_id": "00000000-0000-4000-8000-0000000000e1",
        "replaces_artifact_id": None,
        "reason": "Fictional campus approves its simulated safety ladder.",
        "owner_handle": "dean-rivera",
        "contacts": [{"contact_ref": "fictional-safety-desk",
                      "endpoint": "555-0142"}],
        "template_id": "fictional_referral_v1", "mode": "fake_auto"},
    "emergency_handoff.artifact_revoked": {
        "request_id": "00000000-0000-4000-8000-0000000000e2",
        "reason": "Fictional exercise over; the ladder is withdrawn."},
    "access.export_generated": {
        "scope": "console.card_export",
        "route": "GET /api/console/cards/{card_id}/export",
        "purpose": "export the sealed proof for offline verification",
        "seat": "dean-rivera", "subjects": {}, "count": 0,
        "at": "2026-10-31T00:00:00+00:00", "tenant": "t", "events": 1,
        "as_of": "k-1"},
    # Phase 3 [P1] serious-event mode (`notify/serious_event.py`): shaped as
    # activate/stand-down stage them (`degrade.entered` / `degrade.exited`).
    "degrade.entered": {
        "mode": "serious_event",
        "action": "activated",
        "mode_id": "00000000-0000-4000-8000-000000000167",
        "scope": "campus",
        "scope_zone": None,
        "reason": "Fictional confirmed gas odor in North Quad.",
        "window": {
            "activated_at": "2026-08-07T06:30:00+00:00",
            "expires_at": "2026-08-07T07:30:00+00:00",
            "ttl_minutes": 60,
        },
    },
    "degrade.exited": {
        "mode": "serious_event",
        "action": "stood_down",
        "mode_id": "00000000-0000-4000-8000-000000000167",
        "scope": "campus",
        "scope_zone": None,
        "ended_reason": "stood_down",
        "reason": "Fictional incident resolved; returning to normal posture.",
        "window": {
            "activated_at": "2026-08-07T06:30:00+00:00",
            "expires_at": "2026-08-07T07:30:00+00:00",
            "ended_at": "2026-08-07T06:45:00+00:00",
            "ttl_minutes": 60,
        },
    },
    # issue #854: legal hold and manual pause/resume seals from `retention.py`.
    "retention.hold_placed": {
        "hold_id": "00000000-0000-4000-8000-0000000000b1",
        "scope": {"kind": "card",
                  "card_id": "00000000-0000-4000-8000-0000000000c1"},
        "reason": "Fictional litigation preservation notice.",
        "placed_by": "shield-officer",
        "placed_at": "2026-10-01T12:00:00+00:00"},
    "retention.hold_lifted": {
        "hold_id": "00000000-0000-4000-8000-0000000000b1",
        "scope": {"kind": "card",
                  "card_id": "00000000-0000-4000-8000-0000000000c1"},
        "reason": "Fictional preservation review closed.",
        "lifted_by": "shield-officer",
        "lifted_at": "2026-10-10T12:00:00+00:00"},
    "retention.clock_paused": {
        "clock_id": "00000000-0000-4000-8000-0000000000e1",
        "pause_id": "00000000-0000-4000-8000-0000000000f1",
        "subject_ref": "report:00000000-0000-4000-8000-0000000000a1",
        "policy_ref": "meridian-content-7d",
        "cause": "hold",
        "reason": "Fictional review hold.",
        "paused_at": "2026-10-01T12:00:00+00:00"},
    "retention.clock_resumed": {
        "clock_id": "00000000-0000-4000-8000-0000000000e1",
        "pause_id": "00000000-0000-4000-8000-0000000000f1",
        "subject_ref": "report:00000000-0000-4000-8000-0000000000a1",
        "policy_ref": "meridian-content-7d",
        "cause": "hold",
        "reason": "Fictional review closed.",
        "paused_at": "2026-10-01T12:00:00+00:00",
        "resumed_at": "2026-10-10T12:00:00+00:00",
        "effective_expires_at": "2026-10-17T12:00:00+00:00"},
    # Phase 3 [P0] dual_control.py (0157): two-human dual-control
    # authorization lifecycle record (`access.holder_registered`).
    "access.holder_registered": {
        "scope": "dual_control",
        "phase": "initiated",
        "request_id": "00000000-0000-4000-8000-000000000dc1",
        "power_kind": "structural_graph_edit",
        "target_ref": "campus-graph-v1",
        "action_commitment": "0" * 64,
        "zone": None,
        "first_actor_ref": "dean-rivera",
        "second_actor_ref": None,
        "at": "2026-12-07T00:00:00+00:00"},
}


class HumanActActor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'human-act','Human Act College',true) "
                "ON CONFLICT DO NOTHING", (T,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
            # PR-120: 0127's standing-authority producer reads three things ON
            # THIS campus — `synthetic` (above; `handoff._start` refuses all
            # but the fictional enclosure), an active seat to ratify as, and
            # a graph release to pin. The last two are COPIED from the 0001
            # seed campus, the rows `test_governed_handoff`'s isolated fixture
            # copies, so no seat and no release is invented here.
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) SELECT %s, release_id, "
                "ontology_release, compiled_from FROM spine.graph_releases "
                "WHERE tenant_id = %s", (T, db_util.TENANT))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) SELECT %s, handle, "
                "display_name, password_hash FROM spine.operators WHERE "
                "tenant_id = %s AND handle = 'dean-rivera' RETURNING "
                "operator_id, handle, display_name", (T, db_util.TENANT))
            seat = cur.fetchone()
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                "zone, granted_by) SELECT %s, handle, role, zone, granted_by "
                "FROM spine.operator_roles WHERE tenant_id = %s "
                "AND handle = 'dean-rivera' AND role = 'approver' "
                "ON CONFLICT DO NOTHING", (T, db_util.TENANT))
        # The witnessed seat the console would hand the producer (`_start`
        # and `_request` read its tenant, id and handle).
        cls.operator = WitnessedOperator(
            operator_id=str(seat[0]), handle=seat[1], display_name=seat[2],
            tenant_id=T, campus="human-act")

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
            # PR-120: 0127's staging guard REFUSES deleting its two artifact
            # facts (`eh_proof_immutable` — they are the standing
            # authority's proof). Driven: with the unnarrowed DELETE, every
            # test after tooth one's card-free arm ERRORED here. They are
            # left, FOLDED — and a folded row is inert to every later fold.
            # 2026-10-12 (STAGING-1, maker 5100): and now every staged row
            # is — 0131 keeps them all, the owner's DELETE included. So
            # nothing is deleted: whatever an earlier test left UNFOLDED is
            # FOLDED here, by the fold's own write, which makes it inert to
            # this test's fold in the same way. Each test then starts as it
            # did — nothing pending for this campus — and the quarantine is
            # cleared after, so a row this fold quarantines is gone too.
            fold_staging(self.conn, tenant_id=T)
            cur.execute("DELETE FROM spine.staging_quarantine WHERE "
                        "tenant_id=%s", (T,))

    # ── fixtures ─────────────────────────────────────────────────────────
    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _card(self) -> str:
        return str(self._q("INSERT INTO spine.cards (tenant_id, base) VALUES "
                           "(%s,'triaged') RETURNING card_id", T)[0][0])

    def _stage(self, card, literal, payload):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,%s,%s)",
                (T, card, literal, json.dumps(payload)))

    def _sealed(self, card):
        return self._q("SELECT literal, actor_type, actor_ref FROM "
                       "spine.events WHERE tenant_id=%s AND card_id=%s "
                       "ORDER BY seq", T, card)

    def _card_free_legs(self, literal):
        """**TOOTH ONE'S CARD-FREE ARM** — 0127's two artifact facts, both
        legs, through the production path (`_CARD_FREE_HUMAN_ACTS` says why
        the generic `_stage(card, …)` cannot carry them).

        **THE LEGS RUN IN THE OTHER ORDER HERE, AND THAT IS THE PRODUCER'S.**
        The generic loop stages the no-human leg first; here 0127's own
        trigger stages the fact WITH its human the moment the artifact (or
        its revocation) is written, so the human leg is first and the
        no-human leg strips `_actor` from the very payload 0127 staged —
        which the staging guard admits (its shape check reads the payload
        without `_actor`), leaving the refusal to the fold.

        **THE COUNTS ARE EXACT BY CONSTRUCTION, AND ASSERTED.** `setUp`
        leaves nothing unfolded for T and every leg before this one folds
        what it stages, so the producer's row must be the ONLY row pending;
        that is asserted before the fold, not assumed.

        The revocation needs a ratified artifact: the ratified literal sorts
        first and makes it. If that leg did not run, this one says so."""
        body = _HUMAN_ACT_PAYLOADS[literal]
        if literal == "access.door_answered":
            # issue #528: a question asked at `/ask` and a shield seat's
            # answer, both through the producer (`record_requests`)
            from packages.spine import record_requests
            _token, request_id = record_requests.file_request(
                self.conn, tenant_id=T, words="What do you hold about me?",
                tripwire=False)
            handle = "shield-officer"
            record_requests.answer(
                self.conn, tenant_id=T, request_id=request_id, seat=handle,
                answer_class="proofing_needed")
        elif literal == "degrade.entered":
            from datetime import datetime, timezone
            from packages.spine.notify import serious_event
            handle = self.operator.handle
            serious_event.activate_serious_event_mode(
                self.conn,
                tenant_id=T,
                actor_ref=handle,
                reason="Card-free human-act witness activation",
                now=datetime(2026, 8, 7, 12, 0, tzinfo=timezone.utc),
                ttl_minutes=60,
            )
        elif literal == "degrade.exited":
            from datetime import datetime, timezone
            from packages.spine.notify import serious_event
            live = self._q(
                "SELECT mode_id FROM spine.serious_event_modes "
                "WHERE tenant_id=%s AND ended_at IS NULL "
                "ORDER BY activated_at DESC LIMIT 1", T)
            if not live:
                self.fail(
                    f"{literal}: no live serious-event mode on this campus "
                    "to stand down — the degrade.entered leg makes it, and "
                    "it did not run")
            handle = self.operator.handle
            serious_event.stand_down_serious_event_mode(
                self.conn,
                tenant_id=T,
                mode_id=str(live[0][0]),
                actor_ref=handle,
                reason="Card-free human-act witness stand-down",
                now=datetime(2026, 8, 7, 12, 10, tzinfo=timezone.utc),
            )
        elif literal == "emergency_handoff.artifact_ratified":
            _status, made = ratify_artifact(
                self.conn, tenant_id=T, operator=self.operator, body=body)
            handle = made["ratified_by"]
        else:
            # ponytail: two producers, two branches; a third card-free
            # literal gets its own branch here, not this one.
            head = self._q("SELECT artifact_id FROM "
                           "spine.emergency_handoff_heads WHERE tenant_id=%s",
                           T)
            if not head:
                self.fail(
                    f"{literal}: no ratified artifact on this campus to "
                    "revoke — the artifact_ratified leg makes it, and it "
                    "did not run (is that literal still in "
                    "HUMAN_ACT_LITERALS?)")
            handle = revoke_artifact(
                self.conn, tenant_id=T, operator=self.operator,
                artifact_id=str(head[0][0]), body=body)["revoked_by"]
        pending = self._q("SELECT card_id, literal, payload FROM "
                          "spine.event_staging WHERE tenant_id=%s "
                          "AND folded=false", T)
        self.assertEqual(
            [(c, lit, p.get("_actor")) for c, lit, p in pending],
            [(None, literal, {"type": "human", "ref": handle})],
            f"0127 did not stage {literal} as ONE card-free row carrying "
            f"its human — or something else is pending for this campus, "
            f"and the fold's counts below would not be this fact's alone")
        staged = pending[0][2]

        def card_free_seals():
            return self._q("SELECT literal, actor_type, actor_ref FROM "
                           "spine.events WHERE tenant_id=%s AND card_id "
                           "IS NULL AND literal=%s ORDER BY seq", T, literal)

        with self.subTest(literal=literal, human=True):
            self.assertEqual(
                fold_staging(self.conn, tenant_id=T),
                {"sealed": 1, "quarantined": 0},
                f"{literal} was refused WITH its human — the cure has "
                f"become a wall in front of the act it exists to record")
            self.assertEqual(card_free_seals(), [(literal, "human", handle)])
        with self.subTest(literal=literal, human=False):
            if literal in ("emergency_handoff.artifact_ratified",
                           "emergency_handoff.artifact_revoked"):
                # 0161 (#2177): staging guard refuses _actor-less artifact rows
                # upfront before they can enter event_staging or DoS proof checks.
                with self.assertRaises(psycopg.errors.CheckViolation) as refused:
                    self._stage(None, literal,
                                {k: v for k, v in staged.items() if k != "_actor"})
                self.assertEqual(refused.exception.diag.constraint_name,
                                 "eh_artifact_staging_guard")
                self.assertEqual(
                    fold_staging(self.conn, tenant_id=T),
                    {"sealed": 0, "quarantined": 0},
                    f"{literal} left an unexpected row pending after schema refusal")
                self.assertEqual(
                    card_free_seals(), [(literal, "human", handle)],
                    f"a second {literal} reached the chain beside the human's")
            else:
                self._stage(None, literal,
                            {k: v for k, v in staged.items() if k != "_actor"})
                self.assertEqual(
                    fold_staging(self.conn, tenant_id=T),
                    {"sealed": 0, "quarantined": 1},
                    f"{literal} folded with no human behind it")
                self.assertEqual(
                    self._q("SELECT reason FROM spine.staging_quarantine "
                            "WHERE tenant_id=%s ORDER BY created_at DESC "
                            "LIMIT 1", T)[0][0],
                    f"human-act literal without its human: {literal}")
                self.assertEqual(
                    card_free_seals(), [(literal, "human", handle)],
                    f"a second {literal} reached the chain beside the human's")

    # ── 1 · THE F5 DRIVE, INVERTED ───────────────────────────────────────
    def test_the_F5_DRIVE_QUARANTINES_instead_of_INHERITING_the_HUMANS_ACT(
            self):
        """The docket's own drive, re-run. It sealed green; it must not.

        SABOTAGE (delete the `literal in HUMAN_ACT_LITERALS` guard): every
        leg below goes RED, starting with `{'sealed': 1, 'quarantined': 0}`
        — the exact line the module docstring quotes."""
        card = self._card()
        self._stage(card, "quarantine.readmitted", {
            "quarantine_id": "q-1",
            "reason": "queue row names no usable source_channel",
            "readmitted_by": "dean-rivera",
            "readmitted_reason": "the machine's sentence was false about it"})

        self.assertEqual(
            fold_staging(self.conn, tenant_id=T),
            {"sealed": 0, "quarantined": 1},
            "the fold sealed a named human's act. Whatever it wrote into "
            "the chain, no person authorised it under that name")
        self.assertEqual(
            self._sealed(card), [],
            "a `quarantine.readmitted` reached the permanent chain with no "
            "human behind it — the record now says a machine reversed the "
            "machine's own destruction of a member's report")

        row = self._q("SELECT reason, staging_row FROM "
                      "spine.staging_quarantine WHERE tenant_id=%s", T)[0]
        self.assertEqual(
            row[0], "human-act literal without its human: "
                    "quarantine.readmitted",
            "the dead letter does not NAME the defect. This row is not "
            "malformed, and a reason blaming the payload sends an operator "
            "hunting a bug that is not there")
        self.assertEqual(
            row[1]["payload"]["readmitted_by"], "dean-rivera",
            "the refused row was not PRESERVED whole — it is the one thing "
            "a human has to reconcile from")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.event_staging WHERE "
                    "tenant_id=%s AND folded=false", T)[0][0], 0,
            "the chain stalled behind the refusal — B-19a's whole point is "
            "that one poison row never holds the tenant's namespaces")

    # ── 2 · THE DEFAULT'S LAWFUL HALF ────────────────────────────────────
    def test_a_MACHINE_literal_with_NO_actor_still_SEALS_as_SYSTEM_JOB(self):
        """A worker's own act honestly IS a system job, and the default that
        says so is not the defect — inheriting a HUMAN's act was.

        SABOTAGE (widen the refusal to every literal, or add
        `notice.drafted` to the set): RED here, and it is the leg that
        stops the cure from becoming a fold that refuses everything."""
        card = self._card()
        self._stage(card, "notice.drafted",
                    {"notice_id": "n-1", "audience_idx": 0})
        self.assertEqual(fold_staging(self.conn, tenant_id=T),
                         {"sealed": 1, "quarantined": 0})
        self.assertEqual(
            self._sealed(card),
            [("notice.drafted", "system_job", "unattributed")],
            "the machine's own draft stopped folding, or stopped reading as "
            "the machine's. `assess_and_draft` drafts; a named human enters "
            "at `record_approval` and nowhere earlier")

    # ── 3 · THE SET, PINNED — TOOTH ONE ──────────────────────────────────
    def _handoff_progress_legs(self):
        """Drive 0127's SQL-staged `redirect.handoff_progress` through its
        real producer (`emergency_handoffs` discovery + `claim_handoff`, #3408).
        Because 0127's `ENABLE ALWAYS` `eh_staging_guard` refuses raw uncaptured
        inserts into `spine.event_staging`, the live PG18 leg verifies both the
        explicit machine transition (`discovered`) and the named human claim
        (`owner_claimed`) fold faithfully, while an in-memory fold witness
        proves omitted/blank/ZWSP human actors quarantine cleanly."""
        card = self._card()
        episode_id = str(
            self._q(
                "INSERT INTO spine.emergency_handoffs (tenant_id, card_id) "
                "VALUES (%s, %s) RETURNING episode_id",
                T, card,
            )[0][0]
        )
        with self.subTest(literal="redirect.handoff_progress", actor="machine"):
            self.assertEqual(
                fold_staging(self.conn, tenant_id=T),
                {"sealed": 1, "quarantined": 0},
            )
            self.assertEqual(
                self._sealed(card),
                [("redirect.handoff_progress", "system_job",
                  "emergency_handoff_worker")],
            )
        with self.subTest(literal="redirect.handoff_progress", human=True):
            claim_handoff(
                self.conn,
                tenant_id=T,
                operator=self.operator,
                episode_id=episode_id,
                body={
                    "request_id": str(uuid.uuid4()),
                    "reason": "Fictional human-act witness owner claim.",
                },
            )
            self.assertEqual(
                fold_staging(self.conn, tenant_id=T),
                {"sealed": 1, "quarantined": 0},
            )
            self.assertEqual(
                self._sealed(card)[-1],
                ("redirect.handoff_progress", "human", self.operator.handle),
            )

    def test_EVERY_member_REFUSES_without_its_human_and_SEALS_with_one(self):
        """**TOOTH ONE.** Each member of the set, driven both ways on its
        own card: refused without its human, sealed with one.

        Driven per literal rather than once, because a set-membership
        assertion would pass against a fold that never reads the set.

        **WHAT THIS TOOTH CANNOT DO, MEASURED:** it iterates
        `HUMAN_ACT_LITERALS`, so DROPPING a member does not redden a leg —
        the leg stops existing. Driven: removing `quarantine.readmitted`
        left this test green. A pin that grades itself needs the other
        tooth, and that is what the source sweep below is for.

        **"On its own card" is not true of two members (PR-120).** 0127's
        two artifact facts carry NO card by their own shape, so they take
        `_card_free_legs` — the same two legs, driven card-free through the
        production path, human leg first because the producer stages it.
        Every other member runs the loop below unchanged."""
        for literal in sorted(HUMAN_ACT_LITERALS):
            if literal in _CARD_FREE_HUMAN_ACTS:
                self._card_free_legs(literal)
                continue
            if literal == "redirect.handoff_progress":
                self._handoff_progress_legs()
                continue
            payload = _HUMAN_ACT_PAYLOADS[literal]
            with self.subTest(literal=literal, human=False):
                card = self._card()
                self._stage(card, literal, payload)
                self.assertEqual(
                    fold_staging(self.conn, tenant_id=T),
                    {"sealed": 0, "quarantined": 1},
                    f"{literal} folded with no human behind it")
                self.assertEqual(
                    self._q("SELECT reason FROM spine.staging_quarantine "
                            "WHERE tenant_id=%s ORDER BY created_at DESC "
                            "LIMIT 1", T)[0][0],
                    f"human-act literal without its human: {literal}")
            with self.subTest(literal=literal, human=True):
                card = self._card()
                self._stage(card, literal, {
                    **payload,
                    "_actor": {"type": "human", "ref": "dean-rivera"}})
                self.assertEqual(
                    fold_staging(self.conn, tenant_id=T),
                    {"sealed": 1, "quarantined": 0},
                    f"{literal} was refused WITH its human — the cure has "
                    f"become a wall in front of the act it exists to record")
                self.assertEqual(
                    self._sealed(card),
                    [(literal, "human", "dean-rivera")])

    # ── 3 · THE SET, PINNED — TOOTH TWO ──────────────────────────────────
    def test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED(self):
        """**TOOTH TWO, and the hard one.** Tooth one proves the set behaves;
        only this proves the set is COMPLETE. Every production module that
        can seal with a human actor is swept from source and must be
        classified — its literals either REFUSE without their human or are
        argued MIXED by name.

        **IT READS THE AST, NOT THE TEXT, AND THAT WAS EARNED.** The first
        version counted the literal token `'"human"'`. A door drove four
        evasions of it, and this test now reddens on all four:

          A. `'human'` in single quotes — a text count for one spelling
             misses the other; the AST holds the same `str` constant;
          B. `dict(type='human')` instead of a dict display — same;
          C. `kind = "human"` bound one line above `{"type": kind}` — the
             constant is still IN the module, so the walk sees it;
          D. a NEW `_ACTS` entry in `notify/lifecycle.py` — a new human-act
             literal that adds NO mention of `human` anywhere. **No scan of
             that module can see it**, which is why its literals are DERIVED
             from `_ACTS` (see `_LIFECYCLE_LITERALS`) rather than scanned
             for. The door ran D against the hand-listed version and the
             whole suite stayed GREEN with the F5 defect re-created one
             literal over.

        DRIVEN also: adding a human actor to `notify/reassess.py`'s
        `impact.reassessed` seal and leaving the sets alone → RED, naming
        the module. DRIVEN: dropping `quarantine.readmitted` from
        `HUMAN_ACT_LITERALS` → RED here, because `intake/damper.py` still
        declares it and nothing classifies it. That one is the tooth
        tooth-one cannot grow."""
        found = {}
        for path in sorted(SPINE.rglob("*.py")):
            if "tests" in path.parts:
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"))
            n = sum(1 for node in ast.walk(tree)
                    if isinstance(node, ast.Constant)
                    and node.value == "human")
            if n:
                found[str(path.relative_to(SPINE))] = n

        self.assertEqual(
            sorted(found), sorted(HUMAN_ACTOR_SITES),
            "a production module names the actor type `human` and is not "
            "classified here. Seat its literal in `HUMAN_ACT_LITERALS` (the "
            "fold will then refuse it without its human) or in "
            "`MIXED_ACTOR_LITERALS` with the ruling that makes the machine's "
            "half true — and if it is neither, say which")
        self.assertEqual(
            found, {k: v[0] for k, v in HUMAN_ACTOR_SITES.items()},
            "a classified module gained or lost a human-actor mention. The "
            "count is pinned precisely because a SECOND human act inside a "
            "module already on this list would otherwise be invisible")

        classified = HUMAN_ACT_LITERALS | MIXED_ACTOR_LITERALS
        for module, (_n, literals) in HUMAN_ACTOR_SITES.items():
            for literal in literals:
                self.assertIn(
                    literal, classified,
                    f"{module} seals {literal!r} with a human actor and the "
                    f"literal is in neither set — the exact hole the F5 "
                    f"docket named, one literal over")

        self.assertEqual(
            HUMAN_ACT_LITERALS & MIXED_ACTOR_LITERALS, frozenset(),
            "a literal is both refused and excused")
        self.assertLessEqual(
            classified, CLOSED_LITERALS,
            "a classified literal is not in 0002's closed table — a literal "
            "not in that table does not exist (X-16), so the fold would be "
            "refusing rows over a word nothing can seal")

    # ── 3c · THE TWO WORDS ARC 4a SEATED, NAMED (the re-door's H2) ───────
    def test_the_VERIFICATION_words_are_REFUSED_without_their_human_BY_NAME(
            self):
        """Tooth one iterates the set, so DROPPING a member does not redden
        a leg — its own docstring measured that. This names the two words
        arc 4a seated, so dropping either from `HUMAN_ACT_LITERALS` reddens
        HERE: an `_actor`-less staging of the act that ends a card's work
        is QUARANTINED, never folded as `('…','system_job','unattributed')`
        — the shape the re-door drove against the MIXED seating.

        **A THIRD WORD SINCE 2026-09-30** (the ride-back ask, U-RP; maker
        4718): `verification.negative`, the reporter's No (rulings 134,
        135), named here for the same reason — dropping it from
        `HUMAN_ACT_LITERALS` reddens this leg."""
        for literal in ("verification.class_selected",
                        "verification.confirmed",
                        "verification.negative"):
            with self.subTest(literal=literal):
                card = self._card()
                self._stage(card, literal, _HUMAN_ACT_PAYLOADS[literal])
                self.assertEqual(
                    fold_staging(self.conn, tenant_id=T),
                    {"sealed": 0, "quarantined": 1},
                    f"{literal} folded with no human behind it — finished "
                    "work vouched for by a machine")
                self.assertEqual(self._sealed(card), [])
                self.assertEqual(
                    self._q("SELECT reason FROM spine.staging_quarantine "
                            "WHERE tenant_id=%s ORDER BY created_at DESC "
                            "LIMIT 1", T)[0][0],
                    f"human-act literal without its human: {literal}")

    # ── 4 · A BLANK REF IS NOT A HUMAN ───────────────────────────────────
    def test_a_BLANK_human_ref_is_REFUSED_like_a_MISSING_one(self):
        """`spine.events.actor_ref` is NOT NULL and the empty string
        satisfies NOT NULL, so the schema cannot hold this. It is
        `record_approval`'s own sentence — an act signed by nobody is a
        false record of who was in the loop.

        SABOTAGE (drop the `str(actor.get("ref") or "").strip()` half):
        RED here alone; every other leg stays green, which is why it is its
        own witness."""
        card = self._card()
        self._stage(card, "notice.approved", {
            "notice_id": "n-1",
            "_actor": {"type": "human", "ref": "   "}})
        self.assertEqual(fold_staging(self.conn, tenant_id=T),
                         {"sealed": 0, "quarantined": 1})
        self.assertEqual(
            self._sealed(card), [],
            "a notice.approved sealed with a blank human — the chain now "
            "claims a person authorised a reach and cannot say which")

    # ── 4b · THE LINE THE REFUSAL STOPS AT ───────────────────────────────
    def test_an_EXPLICIT_MACHINE_actor_FOLDS_and_is_LEFT_FOR_THE_BOUNDARY(
            self):
        """**THE OTHER SIDE OF THE LINE, AND IT WAS DRAWN BY A WITNESS.**

        This guard refuses the fold's own INVENTION — an absent actor, or a
        claimed human with nobody in it. It does NOT refuse a producer that
        explicitly declares a machine: that is the producer's own claim, and
        the chain records it FAITHFULLY so the layer above can see it.

        The first version of the cure refused this too, and
        `test_confession.py::test_a_confession_without_a_SEALED_CORRECTION_
        is_REFUSED` went RED — its leg (d) stages exactly this row ("the
        exact row a compromised writer would stage to make the system
        confess to people no human ever named") and DEPENDS on it folding,
        so `authorize_confession_send` refuses a REAL chain event. Refusing
        it here would leave the chain with no trace of the attempt and the
        boundary with nothing to catch.

        **⚑ AND THIS IS A RULING, NOT A DERIVATION.** Whether a human-act
        literal may EVER carry a machine actor is the founder's. This witness
        pins TODAY'S answer so the next builder who reaches for the tighter
        rule meets the confession boundary before production does.

        SABOTAGE (widen the guard to `actor.get("type") != "human"`): RED
        here, and RED on `test_confession.py`'s leg (d) one module over."""
        card = self._card()
        self._stage(card, "correction.issued", {
            "corrects_event_id": "e-1", "reason": "a machine named the harmed",
            "harmed_recipients": ["member-zoe@example.edu"],
            "_actor": {"type": "system_job", "ref": "notify.doctor"}})
        self.assertEqual(fold_staging(self.conn, tenant_id=T),
                         {"sealed": 1, "quarantined": 0})
        self.assertEqual(
            self._sealed(card),
            [("correction.issued", "system_job", "notify.doctor")],
            "a producer's own machine attribution stopped reaching the "
            "chain. The confession boundary refuses this row by READING "
            "its sealed actor_type, and quarantining it here would take "
            "that reading away — the attempt would still be VISIBLE on "
            "C4-3's dead-letter surface (test 5 proves that), but it would "
            "be absent from the CHAIN, which is the record an auditor and "
            "the boundary both work from. Chain-silent, surface-visible is "
            "the trade, and it is not the safer one")

    # ── 4c · THE ONE MEMBER-FACING LITERAL, END TO END ───────────────────
    def test_a_WHITESPACE_reporter_ref_lands_as_ANONYMOUS_and_SEALS(self):
        """**THE ONE LEG OF THIS CURE THAT COULD HAVE COST A REAL REPORT.**

        Seven of the eight human-act literals are guarded upstream by an
        act that refuses a blank actor. `report.received` was not:
        `intake.py`'s `reporter_ref or "anonymous"` defaulted None and ""
        and passed `"   "` through, because whitespace is truthy — and
        `ReportIn` accepts it (no pattern), as does `SmsInboundIn`'s
        `min_length=5` for five spaces. Client-reachable on both surfaces.

        Before the cure that sealed as `('report.received','human','   ')`.
        With the cure and WITHOUT `intake.py`'s normalisation it would not
        seal AT ALL: the report COMMITS to `spine.reports` and its seal
        quarantines forever — and a later `quarantine.readmitted` would
        seal, leaving the chain holding a named human's reversal of a
        report it has no record ever arrived.

        Driven here through the real path — the API's own model, the damped
        door, the fold — because the claim is about what a client can send.
        A whitespace ref is NOBODY, so it lands as `anonymous`: refusing the
        report was never an option (this function's own floor-upward rule).

        SABOTAGE (revert `intake.py` to `reporter_ref or "anonymous"`): RED
        on the seal — `{'sealed': 0, 'quarantined': 1}`."""
        body = ReportIn(reporter_ref="   ",
                        content_text="Smoke in the east stairwell.")
        self.assertEqual(
            body.reporter_ref, "   ",
            "the API model now normalises — if that is deliberate this "
            "witness must drive the model's own output instead of asserting "
            "the boundary below it")
        out = submit_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref=body.reporter_ref, verification_tier="unverified",
            content_text=body.content_text,
            provenance={"source": "member_web", "chain": "direct"})
        self.assertEqual(out["disposition"], "admitted")
        self.assertEqual(fold_staging(self.conn, tenant_id=T),
                         {"sealed": 1, "quarantined": 0},
                         "a real member's report did not reach the chain")
        self.assertEqual(
            self._sealed(out["card_id"]),
            [("report.received", "human", "anonymous")],
            "the seal names a reporter that is not a name")
        self.assertIsNone(
            self._q("SELECT reporter_ref FROM spine.reports WHERE "
                    "report_id = %s", out["report_id"])[0][0],
            "the reports column kept blanks while the chain said "
            "`anonymous` — one record, two answers about the same person")

    # ── 4d · THE SHAPE THE VERIFIER CAN REPRODUCE ────────────────────────
    def test_a_WIDER_actor_is_REFUSED_rather_than_SEALED_UNVERIFIABLE(self):
        """**ONE EXTRA KEY MAKES THE SHIPPED VERIFIER CALL A LAWFUL CHAIN
        BROKEN.** `proof/verify.py:138` recomputes canonical bytes from the
        two actor COLUMNS and says so in its own comment. An `_actor`
        carrying a third key rides into the STORED canonical bytes, the
        columns cannot reproduce them, and `verify_export` fails
        `canonical` on a row nothing was wrong with.

        This guard is the only code that inspects `_actor`'s shape, so it
        carries the check — for EVERY literal, not only the human-act
        eight, because the hazard is the verifier's and does not care which
        word was sealed.

        SABOTAGE (delete the `set(actor) != {"type","ref"}` clause): RED on
        the refusal leg, and the sealed row then fails `verify_export`."""
        card = self._card()
        self._stage(card, "notice.drafted", {
            "notice_id": "n-1",
            "_actor": {"type": "system_job", "ref": "notify.compose",
                       "on_behalf_of": "dean-rivera"}})
        self.assertEqual(fold_staging(self.conn, tenant_id=T),
                         {"sealed": 0, "quarantined": 1})
        self.assertEqual(
            self._sealed(card), [],
            "a wider _actor sealed — the chain now holds a row the shipped "
            "verifier reports as tampered, and nothing did tamper with it")
        self.assertEqual(
            self._q("SELECT reason FROM spine.staging_quarantine WHERE "
                    "tenant_id=%s ORDER BY created_at DESC LIMIT 1",
                    T)[0][0],
            "_actor is not {type, ref}: notice.drafted")
        # AND THE LAWFUL SHAPE STILL SEALS — without this the clause could
        # be `set(actor) != set()` and every leg above would stay green.
        lawful = self._card()
        self._stage(lawful, "notice.drafted", {"notice_id": "n-2"})
        self.assertEqual(fold_staging(self.conn, tenant_id=T),
                         {"sealed": 1, "quarantined": 0})

    # ── 5 · THE DEAD-LETTER SURFACE ──────────────────────────────────────
    def test_the_QUARANTINE_SURFACE_shows_the_REFUSAL_in_the_MACHINES_VOICE(
            self):
        """C4-3's reader, on a row the REAL fold composed — not a hand-typed
        one. The reason crosses verbatim (the surface refuses to re-word it,
        and this is its fourth composition shape), and the row is still
        marked un-readmittable: an unfoldable EVENT is not a report, and
        re-admitting one would fabricate one.

        SABOTAGE (re-word the reason in `_row`, or flip `readmittable`):
        RED on the matching leg."""
        card = self._card()
        self._stage(card, "restore_reach.resolved",
                    {"task_id": "t-1", "member_ref": "member-zoe@example.edu"})
        fold_staging(self.conn, tenant_id=T)

        rows = read_quarantine(self.conn, tenant_id=T).quarantined
        self.assertEqual(len(rows), 1, "the destroyed row is invisible to "
                                       "the one surface built to show it")
        row = rows[0]
        self.assertEqual(
            row.reason,
            "human-act literal without its human: restore_reach.resolved",
            "the surface re-worded the machine's own sentence — the "
            "operator's whole job on this card is judging whether that "
            "sentence is TRUE about the payload it filed")
        self.assertIsNone(row.source,
                          "a fold-shaped row is claiming an intake source")
        self.assertFalse(
            row.readmittable,
            "the surface offered a re-admission that could only fabricate a "
            "report out of a staged event")
        self.assertIsNone(row.claimed_channel,
                          "the surface invented a channel this payload does "
                          "not carry")


if __name__ == "__main__":
    unittest.main()
