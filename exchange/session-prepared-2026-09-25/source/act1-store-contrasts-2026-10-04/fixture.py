"""Finite ACT1 store fixture. Source-only preparation; native operations are UNRUN.

The future owner supplies fresh databases, authenticated connections and actual
modules. Checks here establish compatibility, never ownership or permission.
Prepare incumbent sources BEFORE the separately owned store migration apply;
make_fixture runs AFTER it. No discovery, connect, apply callback or retry.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from types import ModuleType
from uuid import UUID, uuid4

WITNESS = Path("/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/witnesses/act1-store-2026-10-04/test_notification_activation_store.py")
WITNESS_SHA = "4a59a428fc0220a5fa1df3a16a2ef16756bbaaccd0d8b48ce46367ac28a68bba"
FOREIGN_CASES = ("test_cross_tenant_tables_and_function_refuse", "test_stored_foreign_and_self_bundle_predecessors_refuse")
MISSING_CASE = "test_missing_owner_provisioned_control_refuses"
FUNCTION_CASE = "test_helper_acl_closure_and_actual_creator_future_objects"
SEQUENCE_CASE = "test_actual_creator_future_sequence_defaults"
FICTIONAL_OPERATOR = "ACT1 Fixture Operator"
# Public fictional nonproduction fixture credential; never a real login secret.
FICTIONAL_CREDENTIAL = "act1-store-fictional-nonproduction"


@dataclass(frozen=True, kw_only=True)
class CampusSources:
    tenant_id: UUID
    card_id: UUID
    notice_id: UUID
    approval_id: UUID
    actor_operator_id: UUID
    case_token_id: UUID
    snapshot_id: UUID
    entity: str
    annex: str
    graph: str


@dataclass(frozen=True, kw_only=True)
class PreparedSources:
    database: str
    creator: str
    expiry: datetime
    primary: CampusSources
    alternate: CampusSources
    foreign: CampusSources
    other_operator_id: UUID
    addition_token_id: UUID
    template_slots: dict
    global_policy_rows: dict


def _module(module, name):
    if not isinstance(module, ModuleType) or module.__name__ != name:
        raise ValueError("actual module required: " + name)


def _one(conn, sql, params=()):
    with conn.cursor() as cur:
        cur.execute(sql, params)
        rows = cur.fetchall()
    if len(rows) != 1:
        raise ValueError("fixture expected exactly one native row")
    return rows[0]


def _execute(conn, sql, params=()):
    with conn.cursor() as cur:
        cur.execute(sql, params)


def _idle(conn, driver):
    if (not isinstance(conn, driver.Connection) or conn.closed
            or conn.autocommit is not True or conn.info.transaction_status != 0):
        raise ValueError("real open IDLE autocommit connection required")
    if _one(conn, "SHOW transaction_isolation") != ("read committed",):
        raise ValueError("READ COMMITTED required")


def _owner(owner, driver, creator):
    _idle(owner, driver)
    database, effective, authenticated = _one(owner,
        "SELECT current_database(),current_user,session_user")
    if type(creator) is not str or not creator or (effective, authenticated) != (creator, creator):
        raise ValueError("setup owner must authenticate as the exact migration creator")
    return database


def _context(conn, tenant):
    _one(conn, "SELECT set_config('app.tenant_id',%s,false)", (str(tenant),))


def _runtime(conn, driver, role, tenant, database):
    _idle(conn, driver)
    if _one(conn, "SELECT current_database(),current_user,session_user,spine.current_tenant()") != (
            database, role, role, tenant):
        raise ValueError("independent authenticated role/trusted fixture tenant required")
    flags = _one(conn, "SELECT rolsuper,rolbypassrls,rolcreatedb,rolcreaterole,rolreplication "
        "FROM pg_catalog.pg_roles WHERE rolname=session_user")
    if flags != (False,) * 5:
        raise ValueError("runtime custody must be nonprivileged")
    if _one(conn, "SELECT pg_has_role(session_user,'spine_activation_invalidator','MEMBER')") != (False,):
        raise ValueError("runtime must not hold invalidator membership")


def _seat(owner, tenant, *, handle, name):
    return _one(owner, "INSERT INTO spine.operators "
        "(tenant_id,handle,display_name,password_hash,active) "
        "VALUES (%s,%s,%s,crypt(%s,gen_salt('bf')),true) RETURNING operator_id",
        (tenant, handle, name, FICTIONAL_CREDENTIAL))[0]


def _campus(owner, *, tenant, actor, entity, annex, graph, expiry, people, compose, token):
    """Actual production audience/seal/notice/approval/token constructors only."""
    card = _one(owner, "INSERT INTO spine.cards(tenant_id,base) VALUES (%s,'active') "
        "RETURNING card_id", (tenant,))[0]
    _execute(owner, "INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) VALUES (%s,%s,0)",
             (tenant, card))
    member = "fixture-member-" + uuid4().hex + "@example.edu"
    membership, as_of = _one(owner, "INSERT INTO spine.memberships "
        "(tenant_id,member_ref,entity_ref,relation,valid_from,source,as_of) "
        "VALUES (%s,%s,%s,'residence',clock_timestamp()-interval '30 days',"
        "'fixture.membership',clock_timestamp()-interval '1 minute') RETURNING membership_id,as_of",
        (tenant, member, entity))
    audience = people.dedupe(people.Audience(
        recipients=(people.Recipient(member_ref=member, entity_ref=entity, entity_path=(),
            relation="residence", source="fixture.membership", as_of=as_of,
            membership_ref=str(membership)),), freshness_threshold_seconds=3600,
        tenant_id=str(tenant), card_id=str(card), release_id=graph,
        ontology_release="synthetic-campus-ontology/v0",
        thresholds={"depth_bound": 0, "doubt_expansion": {"doubt": False}}))
    snapshot = people.seal_assessment(owner, audience=audience,
        criteria_version="fixture/act1-store", registry_thresholds={
            "doubt_expansion_ceiling": people.NO_DOUBT_EXPANSION_CEILING,
            "magnitude_seeds": people.NO_MAGNITUDE_SEEDS})
    notice = compose.compose_notice(owner, tenant_id=str(tenant), card_id=str(card),
        audience_idx=0, owner_ref=FICTIONAL_OPERATOR, entities=[entity],
        urgency="elevated", safety_adjacent=False, harm_correction=False)
    # Source-owned exact expiry, supplied by the future owner; no default lifetime.
    _execute(owner, "UPDATE spine.notices SET expiry=%s WHERE tenant_id=%s AND notice_id=%s",
             (expiry, tenant, notice))
    approval = compose.record_approval(owner, tenant_id=str(tenant), notice_id=notice,
        approver_ref=FICTIONAL_OPERATOR, reason="Signed fictional ACT1 store fixture.")
    case = token.issue_token(owner, tenant_id=str(tenant), approval_id=approval, kind="case")
    rendering, artifact, digest = _one(owner, "SELECT rendering_hash,artifact,snapshot_digest "
        "FROM spine.approvals WHERE tenant_id=%s AND approval_id=%s", (tenant, approval))
    if bytes(rendering) != compose.artifact_hash(artifact):
        raise ValueError("actual signed artifact mismatch")
    if bytes(digest) != token.snapshot_commitment(owner, tenant_id=str(tenant), snapshot_id=snapshot):
        raise ValueError("actual snapshot commitment mismatch")
    if _one(owner, "SELECT kind,digest,revoked_at FROM spine.approval_tokens "
        "WHERE tenant_id=%s AND token_id=%s", (tenant, case)) != ("case", digest, None):
        raise ValueError("actual case token mismatch")
    return CampusSources(tenant_id=tenant, card_id=UUID(str(card)), notice_id=UUID(notice),
        approval_id=UUID(approval), actor_operator_id=UUID(str(actor)), case_token_id=UUID(case),
        snapshot_id=UUID(snapshot), entity=entity, annex=annex, graph=graph)


def prepare_sources(*, owner, creator, expiry, driver, people, compose, token):
    """On a fresh base-128 database, BEFORE store apply; returns typed actual source IDs."""
    for module, name in ((driver, "psycopg"), (people, "packages.spine.criteria.people"),
                         (compose, "packages.spine.notify.compose"), (token, "packages.spine.notify.token")):
        _module(module, name)
    database = _owner(owner, driver, creator)
    if (type(expiry) is not datetime or expiry.tzinfo is None
            or expiry.utcoffset() != timezone.utc.utcoffset(expiry)):
        raise ValueError("explicit exact UTC fixture expiry required")
    if expiry <= _one(owner, "SELECT clock_timestamp()")[0]:
        raise ValueError("fixture expiry must already be future")
    if _one(owner, "SELECT EXISTS(SELECT 1 FROM pg_catalog.pg_namespace WHERE nspname='activation')") != (False,):
        raise ValueError("prepare sources before activation migration; no existing-store adoption")
    stem = uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))
    graph = "act1-store-fixture/" + stem
    _execute(owner, "INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) "
        "VALUES (%s,'graph','fictional fixture author',CURRENT_DATE,'ACT1 fictional owned fixture')", (graph,))
    campuses = []
    for label in ("a", "b"):
        tenant = uuid4()
        _context(owner, tenant)
        _execute(owner, "INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic,timezone) "
            "VALUES (%s,%s,'Example Campus (fictional)',true,'UTC')", (tenant, "act1-store-"+label+"-"+stem))
        actor = _seat(owner, tenant, handle="act1-fixture-operator", name=FICTIONAL_OPERATOR)
        _execute(owner, "INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) "
            "VALUES (%s,%s,'synthetic-campus-ontology/v0',%s::jsonb)",
            (tenant, graph, json.dumps({"fixture": "act1-store"})))
        entity, annex = "act1-space-"+label+"-"+stem, "act1-annex-"+label+"-"+stem
        for node, name in ((entity, "Example Hall (fictional)"), (annex, "Example Annex (fictional)")):
            _execute(owner, "INSERT INTO spine.graph_nodes "
                "(tenant_id,release_id,ontology_release,node_id,node_type,label,epistemic_class,provenance) "
                "VALUES (%s,%s,'synthetic-campus-ontology/v0',%s,'space',%s,'asserted_fact',%s::jsonb)",
                (tenant, graph, node, name, json.dumps({"fixture": "act1-store"})))
        campuses.append(_campus(owner, tenant=tenant, actor=actor, entity=entity, annex=annex,
            graph=graph, expiry=expiry, people=people, compose=compose, token=token))
    primary, foreign = campuses
    _context(owner, primary.tenant_id)
    alternate = _campus(owner, tenant=primary.tenant_id, actor=primary.actor_operator_id,
        entity=primary.annex, annex=primary.entity, graph=graph, expiry=expiry,
        people=people, compose=compose, token=token)
    other = _seat(owner, primary.tenant_id, handle="act1-other-fixture", name="ACT1 Other Fixture Operator")
    selection = compose.select_and_fill(owner, tenant_id=str(primary.tenant_id),
        entities=[primary.annex], urgency="elevated", harm_correction=False)
    release, template, slots = _one(owner, "SELECT template_release,template_id,template_slots "
        "FROM spine.notices WHERE tenant_id=%s AND notice_id=%s", (primary.tenant_id, primary.notice_id))
    if (release, template) != ("notice-templates/v2", "ordinary.elevated"):
        raise ValueError("fixed legal variant baseline differs")
    if selection.release_id != release or selection.template_id != template or selection.slots == slots:
        raise ValueError("independently resolved alternative slots missing")
    for rel, tid in (("notice-templates/v1", template), (release, "ordinary.routine")):
        if _one(owner, "SELECT authority,harm_correction FROM spine.notice_templates "
            "WHERE release_id=%s AND template_id=%s", (rel, tid)) != ("FOUNDER_RATIFIED", False):
            raise ValueError("legal independently stored template variant missing")
    # These six fictional terms are accepted by the actual token producer. No
    # living-audience consumer, tolerance authority or real human signing is claimed.
    policy = {"criteria_version": "fixture/act1-store", "tolerance_bands": {"fixture_only": True},
        "template": {"release_id": release, "template_id": template}, "expiry": expiry.isoformat(),
        "revocation": "explicit fictional token revocation", "approver_ref": FICTIONAL_OPERATOR}
    addition = token.issue_token(owner, tenant_id=str(primary.tenant_id),
        approval_id=str(primary.approval_id), kind="addition_policy", policy=policy)
    policies = {}
    for key in ("global_send_freeze", "blast_radius_cap"):
        policies[key] = _one(owner, "SELECT to_jsonb(p) FROM spine.send_policy p WHERE policy_key=%s", (key,))[0]
    if (policies["global_send_freeze"]["value"].get("frozen") is not False
            or type(policies["blast_radius_cap"]["value"].get("cap")) is not int):
        raise ValueError("coherent existing global policy required; fixture does not invent it")
    if _one(owner, "SELECT count(*) FROM spine.tenant_send_freeze WHERE tenant_id=%s", (primary.tenant_id,)) != (0,):
        raise ValueError("fresh primary tenant freeze must be absent")
    return PreparedSources(database=database, creator=creator, expiry=expiry, primary=primary,
        alternate=alternate, foreign=foreign, other_operator_id=UUID(str(other)),
        addition_token_id=UUID(addition), template_slots=dict(selection.slots), global_policy_rows=policies)


def make_fixture(*, sources, selector, owner, app, registrar, writer, observer,
                 driver, authority, compose, witness):
    """After owned store apply; provision controls/probes and exact NativeFixture.

    Owner must have externally seated runtime trusted tenant context beforehand.
    Registrar temporarily seats only this prepared B context for the actual foreign
    positive chain, then restores A. No SET ROLE or credential seating occurs here.
    """
    if type(sources) is not PreparedSources:
        raise ValueError("actual prepared source IDs required")
    for module, name in ((driver, "psycopg"), (authority, "packages.spine.activation.authority"),
                         (compose, "packages.spine.notify.compose")):
        _module(module, name)
    if (not isinstance(witness, ModuleType) or Path(witness.__file__).resolve() != WITNESS
            or sha256(WITNESS.read_bytes()).hexdigest() != WITNESS_SHA):
        raise ValueError("exact frozen independent witness module required")
    selectors = {name for name in witness.NotificationActivationStore.__dict__ if name.startswith("test_")}
    if len(selectors) != 56 or selector not in selectors:
        raise ValueError("one of the exact 56 frozen selectors required")
    if len({id(c) for c in (owner, app, registrar, writer, observer)}) != 5:
        raise ValueError("separate setup owner and four independent runtime connections required")
    if _owner(owner, driver, sources.creator) != sources.database:
        raise ValueError("setup owner database changed")
    a, b = sources.primary, sources.foreign
    for conn, role, tenant in ((app,"spine_app",a.tenant_id), (writer,"spine_app",a.tenant_id),
                              (registrar,"spine_activation_registrar",a.tenant_id)):
        _runtime(conn, driver, role, tenant, sources.database)
    if selector in FOREIGN_CASES:
        _runtime(observer, driver, "spine_app", b.tenant_id, sources.database)
    else:
        if _owner(observer, driver, sources.creator) != sources.database:
            raise ValueError("observer must be actual separately authenticated creator")
        if _one(observer, "SELECT spine.current_tenant()") != (a.tenant_id,):
            raise ValueError("observer trusted primary context required")
    for campus in (a, b):
        _context(owner, campus.tenant_id)
        if campus is a and selector == MISSING_CASE:
            continue  # deliberately unprovisioned; no deletion or masked hook failure
        _execute(owner, "INSERT INTO activation.campus_control "
            "(tenant_id,source_epoch,authority_revision,last_act_id,last_act_digest) "
            "VALUES (%s,0,0,NULL,NULL)", (campus.tenant_id,))
    _context(owner, a.tenant_id)
    if selector == FUNCTION_CASE:
        _execute(owner, "CREATE TABLE activation.act1_future_table_probe(n integer)")
        _execute(owner, "CREATE FUNCTION activation.act1_future_function_probe() RETURNS integer "
            "LANGUAGE sql SECURITY INVOKER SET search_path=pg_catalog,pg_temp AS 'SELECT 1'")
        _execute(owner, "CREATE FUNCTION spine.act1_contrast_future_function_probe() RETURNS integer "
            "LANGUAGE sql SECURITY INVOKER SET search_path=pg_catalog,pg_temp AS 'SELECT 1'")
        _execute(owner, "CREATE FUNCTION activation.act1_allowed_reader_probe() RETURNS integer "
            "LANGUAGE sql SECURITY INVOKER SET search_path=pg_catalog,pg_temp AS 'SELECT 1'")
        _execute(owner, "GRANT EXECUTE ON FUNCTION activation.act1_allowed_reader_probe() TO spine_app")
    if selector == SEQUENCE_CASE:
        _execute(owner, "CREATE SEQUENCE activation.act1_future_sequence_probe")
    # No REVOKE/default repair masks the actual creator's migration defaults.
    if selector in FOREIGN_CASES:
        _context(registrar, b.tenant_id)
        try:
            context = authority.CallerContextV1(tenant_id=b.tenant_id, operator_id=b.actor_operator_id)
            request = authority.build_bundle_request(context=context, bundle_id=uuid4(),
                notice_id=b.notice_id, approval_id=b.approval_id)
            bundle = authority.record_fixture_bundle(registrar, context, request)
            ratify = authority.apply_fixture_act(registrar, context, authority.ActRequestV1(
                tenant_id=b.tenant_id, request_id=uuid4(), act_id=uuid4(), bundle_id=bundle.bundle_id,
                act_kind="ratify", actor_operator_id=b.actor_operator_id, expected_revision=0))
            authority.apply_fixture_act(registrar, context, authority.ActRequestV1(
                tenant_id=b.tenant_id, request_id=uuid4(), act_id=uuid4(), bundle_id=bundle.bundle_id,
                act_kind="authorize", actor_operator_id=b.actor_operator_id, expected_revision=1,
                prior_act_id=ratify.act_id))
        finally:
            registrar.rollback()
            _context(registrar, a.tenant_id)
    variants = witness.SourceVariants(card_id=sources.alternate.card_id,
        approval_id=sources.alternate.approval_id, template_release="notice-templates/v1",
        template_id="ordinary.routine", template_slots=dict(sources.template_slots),
        addition_token_id=sources.addition_token_id, other_operator_id=sources.other_operator_id,
        global_policy_rows=sources.global_policy_rows)
    return witness.NativeFixture(app=app, registrar=registrar, writer=writer, observer=observer,
        authority=authority, compose=compose, tenant_id=a.tenant_id, notice_id=a.notice_id,
        approval_id=a.approval_id, actor_operator_id=a.actor_operator_id, card_id=a.card_id,
        case_token_id=a.case_token_id, foreign_tenant_id=b.tenant_id, foreign_notice_id=b.notice_id,
        foreign_approval_id=b.approval_id, foreign_operator_id=b.actor_operator_id,
        creator=sources.creator, source_variants=variants)
