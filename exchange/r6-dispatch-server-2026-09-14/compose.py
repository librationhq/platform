"""Compose only the dispatch span over the frozen last-inch console candidate."""
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
base = ROOT / 'exchange/r6-last-inch-binding-2026-09-14/files/packages/spine/api/console_api.py'
source = base.read_text()
source = source.replace('from packages.spine.console.dispatch_read import OpenDispatch, open_dispatch',
    'from packages.spine.console.dispatch_read import OpenDispatch, open_dispatch\n'
    'from packages.spine.console.dispatch_review import (\n'
    '    locked_dispatch_review, verify_dispatch_review)')
section = '''class AckReviewIn(BaseModel):
    """Acknowledge review carries no reason and accepts no asserted identity."""
    model_config = ConfigDict(extra="forbid")


class AckIn(AckReviewIn):
    review_commitment: str = Field(pattern=r"^[0-9a-f]{64}$")


class AssignReviewIn(BaseModel):
    """Existing proposal bounds, with exact integer wire values."""
    model_config = ConfigDict(extra="forbid")
    assignee_ref: str = Field(min_length=1, max_length=64)
    ack_minutes: int = Field(strict=True, gt=0, le=525600)

    @field_validator("assignee_ref")
    @classmethod
    def _a_seat_is_a_name(cls, v: str) -> str:
        if not re.fullmatch(r"[!-~]{1,64}", v):
            raise ValueError(
                "an assignee ref is a machine-facing seat name — printable "
                "ASCII, no spaces, at most 64 characters (0049's own CHECK, "
                "refused here first, with words)")
        return v


class AssignIn(AssignReviewIn):
    review_commitment: str = Field(pattern=r"^[0-9a-f]{64}$")


class ReassignReviewIn(AssignReviewIn):
    reason: str = Field(min_length=1, max_length=2000)
    _plain = field_validator("reason")(_a_reason_is_one_plain_line)


class ReassignIn(ReassignReviewIn):
    review_commitment: str = Field(pattern=r"^[0-9a-f]{64}$")


class OnBehalfReviewIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=2000)
    _plain = field_validator("reason")(_a_reason_is_one_plain_line)


class OnBehalfIn(OnBehalfReviewIn):
    review_commitment: str = Field(pattern=r"^[0-9a-f]{64}$")


def _dispatch_review_or_act(target_id, body, operator, session_cookie, act, *, confirm):
    """The reviewed snapshot and existing store share one transaction.

    A final HTTP body always requires a commitment. Internal assignment/page
    callers retain their existing signatures and semantics. Relative minutes
    begin at the actual assignment instant after input-lock waits.
    """
    tenant_id = os.environ["SPINE_TENANT_ID"]
    proposal = body.model_dump(exclude={"review_commitment"})
    if act in ("on_behalf", "reassign") and not has_visible_character(proposal["reason"]):
        detail = (
            "a reassignment carries its typed reason — the old assignee's closure "
            "is part of the record, and a closure nobody can explain is one nobody "
            "can answer for" if act == "reassign" else
            "closing an ack on a colleague's behalf carries its reason — it ends "
            "another person's clock, and the absent assignee deserves a record "
            "of why somebody answered for them")
        raise HTTPException(status_code=422, detail=detail)
    with _conn() as conn:
        try:
            with conn.transaction(), conn.cursor() as cur:
                reviewed = locked_dispatch_review(
                    cur, tenant_id=tenant_id, target_id=str(target_id), act=act,
                    actor=_whoami(operator).model_dump(), proposal=proposal,
                    review_key=_session_secret(),
                    reauthorize=lambda: (
                        _whoami(require_operator(session_cookie)).model_dump(),
                        _session_secret()))
                if not confirm:
                    return reviewed
                verify_dispatch_review(reviewed, body.review_commitment)
                actor = reviewed["actor"]["handle"]
                if act == "page_ack":
                    acknowledge_page(conn, tenant_id=tenant_id,
                                     page_id=str(target_id), actor_ref=actor)
                    return {"page_id": str(target_id), "acknowledged_by": actor}
                card_id = reviewed["target"]["card"]["card_id"]
                now = datetime.now(timezone.utc)
                if act == "assignment_ack":
                    acknowledge_assignment(conn, tenant_id=tenant_id,
                                           card_id=card_id, now=now)
                    return {"assignment_id": str(target_id),
                            "state": "assignee_acknowledged", "acknowledged_by": actor}
                if act == "on_behalf":
                    closed_for = acknowledge_on_behalf(conn, tenant_id=tenant_id,
                        card_id=card_id, by=actor, reason=proposal["reason"], now=now)
                    return {"assignment_id": str(target_id), "state": "assignee_acknowledged",
                            "acknowledged_by": actor, "on_behalf_of": closed_for}
                deadline = now + timedelta(minutes=proposal["ack_minutes"])
                if act == "assign":
                    assignment = assign_card(conn, tenant_id=tenant_id, card_id=card_id,
                        assignee_ref=proposal["assignee_ref"], assigned_by=actor,
                        ack_deadline=deadline, now=now)
                    return {"assignment_id": assignment, "assigned_by": actor}
                assignment = reassign(conn, tenant_id=tenant_id, card_id=card_id,
                    new_assignee_ref=proposal["assignee_ref"], by=actor,
                    reason=proposal["reason"], ack_deadline=deadline, now=now)
                return {"assignment_id": assignment, "reassigned_by": actor}
        except LookupError as e:
            detail = {"page": _FLAT_MISS_PAGE, "assignment": _FLAT_MISS_ASSIGNMENT,
                      "card": _FLAT_MISS}[str(e)]
            raise HTTPException(status_code=404, detail=detail) from None
        except PermissionError as e:
            raise HTTPException(status_code=403, detail=str(e)) from None
        except ValueError as e:
            raise HTTPException(status_code=409, detail=str(e)) from None


'''
for stem, path, idname, act, model in [
    ('acknowledge_page','pages/{page_id}/acknowledge','page_id','page_ack','Ack'),
    ('assign_card','cards/{card_id}/assign','card_id','assign','Assign'),
    ('acknowledge_assignment','assignments/{assignment_id}/acknowledge','assignment_id','assignment_ack','Ack'),
    ('reassign_assignment','assignments/{assignment_id}/reassign','assignment_id','reassign','Reassign'),
    ('acknowledge_on_behalf','assignments/{assignment_id}/acknowledge-on-behalf','assignment_id','on_behalf','OnBehalf'),
]:
    for confirm in (False, True):
        name = 'console_' + ('' if confirm else 'review_') + stem
        route = path + ('' if confirm else '-review')
        section += f'''@router.post("/{route}")
def {name}(
    {idname}: uuid.UUID, body: {model}{'In' if confirm else 'ReviewIn'},
    operator: WitnessedOperator = Depends(require_operator),
    session_cookie: str | None = Cookie(default=None, alias=SESSION_COOKIE),
) -> dict:
    return _dispatch_review_or_act({idname}, body, operator, session_cookie,
                                   "{act}", confirm={confirm})


'''
start = source.index('class AckIn(BaseModel):')
end = source.index('class AttestIn(BaseModel):', start)
source = source[:start] + section + source[end:]
(HERE / 'files/packages/spine/api/console_api.py').write_text(source)
