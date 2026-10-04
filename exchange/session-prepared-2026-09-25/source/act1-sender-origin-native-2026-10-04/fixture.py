"""Finite eight-method ACT1 origin fixture; source-only, native UNRUN.
Actual ordinary sources precede both supplements. Only the creator's narrow
campus_control INSERT is between applies. No connection creation, SQL apply,
source repair after enforcement, fabricated decision or hidden test runs here.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from types import ModuleType
from uuid import UUID, uuid4

FIRST_WITNESS = Path('/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/witnesses/act1-sender-first-2026-10-04/test_notification_activation_sender.py')
FIRST_WITNESS_SHA = '95970d8efe6d462f674be120417b0b0191d3b7dc024cbedb37de1e883e619188'
SELECTORS = ['test_direct_claim_derives_origin_and_refuses_existing_wrong_scopes', 'test_bound_outbox_id_and_all_origin_immutable_before_children', 'test_delivery_origin_copy_forgery_and_legacy_authority_refusal', 'test_marker_rejects_caller_values_and_only_real_transition_derives', 'test_initial_bound_sending_and_later_detail_cannot_prepare', 'test_one_preparation_duplicate_and_ordinary_acl_immutability', 'test_outer_rollback_then_real_edge_and_no_later_adoption', 'test_real_savepoint_rollback_release_and_full_top_level_xid8']
FICTIONAL_OPERATOR = "ACT1 Fixture Operator"
FICTIONAL_CREDENTIAL = "act1-store-fictional-nonproduction"
# This whitespace-free reference is the actual fictional operator's stored handle.
FICTIONAL_FREEZE_ACTOR = "act1-fixture-operator"
FICTIONAL_FREEZE_THROW = "Fictional ACT1 sender fixture throw before activation setup."
FICTIONAL_FREEZE_LIFT = "Fictional ACT1 sender fixture lift before activation setup."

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
    graph: str
    member_ref: str
    endpoint: str
    outbox_id: UUID


@dataclass(frozen=True, kw_only=True)
class PreparedSources:
    database: str
    creator: str
    expiry: datetime
    synthetic: bool
    primary: CampusSources
    freeze_row: dict
    freeze_episodes: tuple[dict, ...]
    same_tenant_scope: CampusSources | None
    foreign_scope: CampusSources | None
    freeze_observations: tuple[dict, ...]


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

def _seat(owner, tenant, *, handle, name):
    return _one(owner, "INSERT INTO spine.operators "
        "(tenant_id,handle,display_name,password_hash,active) "
        "VALUES (%s,%s,%s,crypt(%s,gen_salt('bf')),true) RETURNING operator_id",
        (tenant, handle, name, FICTIONAL_CREDENTIAL))[0]

def _runtime(conn, driver, role, tenant, database):
    _idle(conn, driver)
    actual = _one(conn, "SELECT current_database(),current_user,session_user,"
        "spine.current_tenant(),current_setting('TimeZone'),pg_backend_pid(),"
        "inet_server_addr()::text,inet_server_port()")
    if actual[:5] != (database, role, role, tenant, "UTC"):
        raise ValueError("authenticated runtime role, trusted tenant and UTC required")
    flags = _one(conn, "SELECT r.rolsuper,r.rolbypassrls,r.rolcreatedb,r.rolcreaterole,"
        "r.rolreplication,EXISTS(SELECT 1 FROM pg_namespace n WHERE "
        "n.nspname IN ('spine','activation') AND n.nspowner=r.oid),"
        "pg_has_role(session_user,'spine_activation_invalidator','MEMBER'),"
        "EXISTS(SELECT 1 FROM pg_namespace n WHERE n.nspname IN ('spine','activation') "
        "AND pg_has_role(session_user,n.nspowner,'MEMBER')) "
        "FROM pg_roles r WHERE r.rolname=session_user")
    if flags != (False,) * 8:
        raise ValueError("runtime must be nonowner, nonprivileged and not invalidator")
    return actual[5:]


def _campus(owner, *, tenant, actor, entity, graph, expiry, people, compose, token):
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
    endpoint = "555-0101"
    _execute(owner, "INSERT INTO spine.member_contacts "
        "(tenant_id,member_ref,channel,endpoint,opted_out,source,as_of,mirrored_at) "
        "VALUES (%s,%s,'sms',%s,false,'fixture.contacts',"
        "clock_timestamp()-interval '1 minute',clock_timestamp())", (tenant, member, endpoint))
    audience = people.dedupe(people.Audience(
        recipients=(people.Recipient(member_ref=member, entity_ref=entity, entity_path=(),
            relation="residence", source="fixture.membership", as_of=as_of,
            membership_ref=str(membership)),), freshness_threshold_seconds=3600,
        tenant_id=str(tenant), card_id=str(card), release_id=graph,
        ontology_release="synthetic-campus-ontology/v0",
        thresholds={"depth_bound": 0, "doubt_expansion": {"doubt": False}}))
    snapshot = people.seal_assessment(owner, audience=audience,
        criteria_version="fixture/act1-sender", registry_thresholds={
            "doubt_expansion_ceiling": people.NO_DOUBT_EXPANSION_CEILING,
            "magnitude_seeds": people.NO_MAGNITUDE_SEEDS})
    notice = compose.compose_notice(owner, tenant_id=str(tenant), card_id=str(card),
        audience_idx=0, owner_ref=FICTIONAL_OPERATOR, entities=[entity],
        urgency="elevated", safety_adjacent=False, harm_correction=False)
    # Source-owned exact expiry, supplied by the future owner; no default lifetime.
    _execute(owner, "UPDATE spine.notices SET expiry=%s WHERE tenant_id=%s AND notice_id=%s",
             (expiry, tenant, notice))
    approval = compose.record_approval(owner, tenant_id=str(tenant), notice_id=notice,
        approver_ref=FICTIONAL_OPERATOR, reason="Signed fictional ACT1 sender fixture.")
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
    # Exact B2 fictional fixture convention, not a production discriminator.
    outbox = _one(owner, "INSERT INTO spine.outbox(tenant_id,side_effect_type,payload_ref) "
        "VALUES (%s,'notice.dispatch',%s::jsonb) RETURNING outbox_id",
        (tenant, json.dumps({"notice_id": str(notice)})))[0]
    if _one(owner, "SELECT count(*) FROM spine.channel_suppressions "
            "WHERE tenant_id=%s AND channel='sms' AND endpoint=%s", (tenant, endpoint)) != (0,):
        raise ValueError("fresh fictional endpoint unexpectedly suppressed")
    return CampusSources(tenant_id=tenant, card_id=UUID(str(card)), notice_id=UUID(notice),
        approval_id=UUID(approval), actor_operator_id=UUID(str(actor)), case_token_id=UUID(case),
        snapshot_id=UUID(snapshot), entity=entity, graph=graph, member_ref=member,
        endpoint=endpoint, outbox_id=UUID(str(outbox)))


def _seat_campus(owner, *, tenant, stem, graph):
    """One genuine synthetic campus, its actual named operator and graph node."""
    _context(owner, tenant)
    _execute(owner, "INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic,timezone) "
        "VALUES (%s,%s,'Example Campus (fictional)',true,'UTC')",
        (tenant, "act1-sender-origin-" + stem))
    actor = _seat(owner, tenant, handle=FICTIONAL_FREEZE_ACTOR, name=FICTIONAL_OPERATOR)
    _execute(owner, "INSERT INTO spine.graph_releases"
        "(tenant_id,release_id,ontology_release,compiled_from) "
        "VALUES (%s,%s,'synthetic-campus-ontology/v0',%s::jsonb)",
        (tenant, graph, json.dumps({"fixture": "act1-sender-origin"})))
    entity = "act1-origin-space-" + stem
    _execute(owner, "INSERT INTO spine.graph_nodes "
        "(tenant_id,release_id,ontology_release,node_id,node_type,label,epistemic_class,provenance) "
        "VALUES (%s,%s,'synthetic-campus-ontology/v0',%s,'space','Example Hall (fictional)',"
        "'asserted_fact',%s::jsonb)",
        (tenant, graph, entity, json.dumps({"fixture": "act1-sender-origin"})))
    return actor, entity


def _freeze_campus(owner, *, campus, freeze):
    """Exactly one attributed throw/lift pair per actual campus, before apply."""
    tenant = campus.tenant_id
    _context(owner, tenant)
    freeze.set_freeze(owner, tenant_id=str(tenant), actor_ref=FICTIONAL_FREEZE_ACTOR,
        reason=FICTIONAL_FREEZE_THROW, frozen=True)
    freeze.set_freeze(owner, tenant_id=str(tenant), actor_ref=FICTIONAL_FREEZE_ACTOR,
        reason=FICTIONAL_FREEZE_LIFT, frozen=False)
    if _one(owner, "SELECT handle,display_name,active FROM spine.operators "
            "WHERE tenant_id=%s AND operator_id=%s", (tenant, campus.actor_operator_id)) != (
            FICTIONAL_FREEZE_ACTOR, FICTIONAL_OPERATOR, True):
        raise ValueError("freeze actor must name the actual active fictional operator")
    row = _one(owner, "SELECT to_jsonb(f) FROM spine.tenant_send_freeze f "
        "WHERE tenant_id=%s", (tenant,))[0]
    with owner.cursor() as cur:
        cur.execute("SELECT to_jsonb(e) FROM spine.send_freeze_episodes e "
            "WHERE tenant_id=%s ORDER BY e.at,e.episode_id", (tenant,))
        episodes = tuple(r[0] for r in cur.fetchall())
    if (len(episodes) != 2 or [(e["scope"], e["tenant_id"], e["action"],
            e["actor_ref"], e["reason"]) for e in episodes] != [
            ("tenant", str(tenant), "frozen", FICTIONAL_FREEZE_ACTOR, FICTIONAL_FREEZE_THROW),
            ("tenant", str(tenant), "unfrozen", FICTIONAL_FREEZE_ACTOR, FICTIONAL_FREEZE_LIFT)]):
        raise ValueError("actual attributable fictional throw/lift episodes required")
    if (row["frozen"] is not False or row["thrown_by"] != FICTIONAL_FREEZE_ACTOR
            or row["reason"] != FICTIONAL_FREEZE_LIFT
            or type(row["version"]) is not int or row["version"] < 1):
        raise ValueError("actual open campus freeze with trigger-owned version required")
    return {"tenant_id": tenant, "row": row, "episodes": episodes}


def prepare_sources(*, owner, creator, expiry, selector, driver, people, compose, token, freeze):
    """One primary for all eight; genuine own/foreign extras only for method1."""
    for module, name in ((driver, "psycopg"), (people, "packages.spine.criteria.people"),
            (compose, "packages.spine.notify.compose"), (token, "packages.spine.notify.token"),
            (freeze, "packages.spine.notify.freeze")):
        _module(module, name)
    if selector not in SELECTORS:
        raise ValueError("one of exactly eight frozen origin selectors required")
    database = _owner(owner, driver, creator)
    if _one(owner, "SHOW TimeZone") != ("UTC",):
        raise ValueError("explicit owner UTC required")
    if (type(expiry) is not datetime or expiry.tzinfo is None
            or expiry.utcoffset() != timezone.utc.utcoffset(expiry)
            or expiry <= _one(owner, "SELECT clock_timestamp()")[0]):
        raise ValueError("explicit future aware UTC expiry required")
    if _one(owner, "SELECT EXISTS(SELECT 1 FROM pg_namespace WHERE nspname='activation')") != (False,):
        raise ValueError("fresh pre-activation source database required")
    stem = uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))
    graph, tenant = "act1-sender-origin-fixture/" + stem, uuid4()
    # All campuses use this same actual global release. No later graph-source
    # construction changes the primary's already signed release or snapshot.
    _execute(owner, "INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) "
        "VALUES (%s,'graph','fictional fixture author',CURRENT_DATE,'ACT1 fictional owned fixture')", (graph,))
    actor, entity = _seat_campus(owner, tenant=tenant, stem=stem, graph=graph)
    primary = _campus(owner, tenant=tenant, actor=actor, entity=entity, graph=graph,
        expiry=expiry, people=people, compose=compose, token=token)
    same = foreign = None
    if selector == SELECTORS[0]:
        # Different actual card, snapshot, notice, approval and case token. No
        # bundle/act is ever constructed for this second own-campus notice.
        same = _campus(owner, tenant=tenant, actor=actor, entity=entity, graph=graph,
            expiry=expiry, people=people, compose=compose, token=token)
        foreign_stem = uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))
        foreign_tenant = uuid4()
        foreign_actor, foreign_entity = _seat_campus(owner, tenant=foreign_tenant,
            stem=foreign_stem, graph=graph)
        foreign = _campus(owner, tenant=foreign_tenant, actor=foreign_actor,
            entity=foreign_entity, graph=graph, expiry=expiry,
            people=people, compose=compose, token=token)
        if same.notice_id == primary.notice_id or same.approval_id == primary.approval_id:
            raise ValueError("distinct actual own notice and approval required")
        if foreign.tenant_id == primary.tenant_id:
            raise ValueError("distinct genuine foreign tenant required")
    # Finish all source facts before store/sender applies and before any bundle.
    freezes = [_freeze_campus(owner, campus=primary, freeze=freeze)]
    if foreign is not None:
        freezes.append(_freeze_campus(owner, campus=foreign, freeze=freeze))
    _context(owner, primary.tenant_id)
    if _one(owner, "SELECT spine.current_tenant()") != (primary.tenant_id,):
        raise ValueError("creator primary context not restored")
    if _one(owner, "SELECT value->'frozen' FROM spine.send_policy "
            "WHERE policy_key='global_send_freeze'") != (False,):
        raise ValueError("existing global freeze must be open")
    cap = _one(owner, "SELECT value->'cap' FROM spine.send_policy WHERE policy_key='blast_radius_cap'")[0]
    if type(cap) is not int or cap < 1:
        raise ValueError("existing one-person cap required")
    _idle(owner, driver)
    return PreparedSources(database=database, creator=creator, expiry=expiry,
        synthetic=True, primary=primary, freeze_row=freezes[0]["row"],
        freeze_episodes=freezes[0]["episodes"], same_tenant_scope=same,
        foreign_scope=foreign, freeze_observations=tuple(freezes))


def provision_control(*, owner, creator, driver, sources):
    """One narrow creator insertion per actual campus, between exact applies."""
    if type(sources) is not PreparedSources or creator != sources.creator:
        raise ValueError("actual source/creator binding required")
    if _owner(owner, driver, creator) != sources.database:
        raise ValueError("source database changed")
    campuses = (sources.primary,) if sources.foreign_scope is None else (
        sources.primary, sources.foreign_scope)
    try:
        for campus in campuses:
            _context(owner, campus.tenant_id)
            _execute(owner, "INSERT INTO activation.campus_control "
                "(tenant_id,source_epoch,authority_revision,last_act_id,last_act_digest) "
                "VALUES (%s,0,0,NULL,NULL)", (campus.tenant_id,))
    finally:
        _context(owner, sources.primary.tenant_id)
    if _one(owner, "SELECT spine.current_tenant()") != (sources.primary.tenant_id,):
        raise ValueError("creator primary context not restored after control insertion")
    _idle(owner, driver)


def _grant(registrar, *, authority, campus):
    """Actual IDLE registrar APIs own each real grant transaction."""
    context = authority.CallerContextV1(tenant_id=campus.tenant_id,
        operator_id=campus.actor_operator_id)
    bundle = authority.record_fixture_bundle(registrar, context,
        authority.build_bundle_request(context=context, bundle_id=uuid4(),
            notice_id=campus.notice_id, approval_id=campus.approval_id))
    ratify = authority.apply_fixture_act(registrar, context, authority.ActRequestV1(
        tenant_id=campus.tenant_id, request_id=uuid4(), act_id=uuid4(), bundle_id=bundle.bundle_id,
        act_kind="ratify", actor_operator_id=campus.actor_operator_id, expected_revision=0))
    authorized = authority.apply_fixture_act(registrar, context, authority.ActRequestV1(
        tenant_id=campus.tenant_id, request_id=uuid4(), act_id=uuid4(), bundle_id=bundle.bundle_id,
        act_kind="authorize", actor_operator_id=campus.actor_operator_id, expected_revision=1,
        prior_act_id=ratify.act_id))
    if (ratify.revision, authorized.revision) != (1, 2):
        raise ValueError("actual registrar revision1 ratify and revision2 authorize required")
    return bundle, authorized


def _resource_stamps(*, sources, owner, data, guard, registrar, observer, driver):
    """Observed identity and restored primary context on all five native handles."""
    if _owner(owner, driver, sources.creator) != sources.database:
        raise ValueError("setup owner database changed")
    result = []
    for conn, role in ((owner, sources.creator), (data, "spine_app"),
            (guard, "spine_app"), (registrar, "spine_activation_registrar"),
            (observer, "spine_app")):
        _idle(conn, driver)
        if conn is not owner:
            _runtime(conn, driver, role, sources.primary.tenant_id, sources.database)
        row = _one(conn, "SELECT current_database(),current_user,session_user,"
            "spine.current_tenant(),current_setting('app.tenant_id',true),pg_backend_pid(),"
            "inet_server_addr()::text,inet_server_port(),current_setting('TimeZone'),"
            "current_setting('transaction_isolation'),current_setting('application_name')")
        if (row[:4] != (sources.database, role, role, sources.primary.tenant_id)
                or UUID(row[4]) != sources.primary.tenant_id or row[8:10] != ("UTC", "read committed")):
            raise ValueError("actual primary native handle context required")
        result.append(row)
    if len({r[5] for r in result}) != 5 or len({r[6:8] for r in result}) != 1:
        raise ValueError("five distinct native PIDs on one actual endpoint required")
    return tuple(result)


def make_fixture(*, sources, selector, owner, data, guard, registrar, observer,
                 driver, authority, send, entry, cascade, compose, token,
                 witness, first_witness, product_root, module_pins):
    """Exact origin composition; first witness is a named helper source only."""
    if type(sources) is not PreparedSources or selector not in SELECTORS:
        raise ValueError("actual source IDs and exact selector required")
    named = ((driver, "psycopg"), (authority, "packages.spine.activation.authority"),
        (send, "packages.spine.notify.send"), (entry, "packages.spine.notify.entry"),
        (cascade, "packages.spine.notify.cascade"), (compose, "packages.spine.notify.compose"),
        (token, "packages.spine.notify.token"))
    for module, name in named:
        _module(module, name)
    if (type(first_witness) is not ModuleType or first_witness.__name__ != "act1_sender_first_witness"
            or Path(first_witness.__file__).resolve() != FIRST_WITNESS
            or sha256(FIRST_WITNESS.read_bytes()).hexdigest() != FIRST_WITNESS_SHA):
        raise ValueError("exact independently qualified first helper module required")
    origin_path = FIRST_WITNESS.parent.parent / "act1-sender-origin-2026-10-04/test_notification_activation_origin.py"
    if (type(witness) is not ModuleType or witness.__name__ != "act1_sender_origin_witness"
            or Path(witness.__file__).resolve() != origin_path
            or [len(origin_path.read_bytes()), sha256(origin_path.read_bytes()).hexdigest()] != [32620,
                "91042eba8917edc9962b3c4235dada35e6163c12007eee14b16bf8b38e17c8dd"]):
        raise ValueError("exact independent origin witness module required")
    if {n for n in witness.NotificationActivationOrigin.__dict__ if n.startswith("test_")} != set(SELECTORS):
        raise ValueError("exact eight-selector origin witness required")
    if first_witness.NotificationActivationSender.fixtures != {}:
        raise ValueError("first helper must retain its empty class fixture map")
    if len({id(c) for c in (owner, data, guard, registrar, observer)}) != 5:
        raise ValueError("separate owner and four runtime connections required")
    before = _resource_stamps(sources=sources, owner=owner, data=data, guard=guard,
        registrar=registrar, observer=observer, driver=driver)
    if type(module_pins) is not tuple or len(module_pins) != 7:
        raise ValueError("exact seven actual module pins required")
    pins = {p.name:p for p in module_pins}
    if set(pins) != {name for module,name in named}:
        raise ValueError("actual module pin set mismatch")
    root = Path(product_root)
    if not root.is_absolute():
        raise ValueError("absolute product root required")
    for module, name in named:
        pin = pins[name]
        path = Path(module.__file__).resolve(); b = path.read_bytes()
        if (type(pin) is not first_witness.ModulePin or Path(pin.path) != path
                or [len(b), sha256(b).hexdigest()] != [pin.size, pin.digest]):
            raise ValueError("actual module source identity mismatch")
        if name.startswith("packages.") and not path.is_relative_to(root):
            raise ValueError("product module outside owned root")
    a = sources.primary
    _grant(registrar, authority=authority, campus=a)
    same_facts = foreign_facts = None
    if selector == SELECTORS[0]:
        same, foreign = sources.same_tenant_scope, sources.foreign_scope
        if type(same) is not CampusSources or type(foreign) is not CampusSources:
            raise ValueError("genuine extra sources required before enforcement")
        if _one(observer, "SELECT count(*) FROM activation.notice_bundles "
                "WHERE tenant_id=%s AND notice_id=%s", (same.tenant_id, same.notice_id)) != (0,):
            raise ValueError("second own scope must remain genuinely ungranted")
        same_facts = witness.ScopeFacts(tenant_id=same.tenant_id,
            notice_id=same.notice_id, approval_id=same.approval_id)
        # Owned registrar APIs require IDLE at entry, so use its trusted foreign
        # session context for these three transactions, then restore primary.
        # Every other runtime handle stays in primary throughout.
        try:
            _context(registrar, foreign.tenant_id)
            _runtime(registrar, driver, "spine_activation_registrar", foreign.tenant_id, sources.database)
            bundle, authorized = _grant(registrar, authority=authority, campus=foreign)
            foreign_facts = witness.ScopeFacts(tenant_id=foreign.tenant_id,
                notice_id=foreign.notice_id, approval_id=foreign.approval_id,
                bundle_id=bundle.bundle_id, authorize_act_id=authorized.act_id)
        finally:
            _context(registrar, a.tenant_id)
    elif sources.same_tenant_scope is not None or sources.foreign_scope is not None:
        raise ValueError("extra source scopes belong only to method1")
    after = _resource_stamps(sources=sources, owner=owner, data=data, guard=guard,
        registrar=registrar, observer=observer, driver=driver)
    if after != before:
        raise ValueError("native handle identity or primary context changed during grants")
    if _one(observer, "SELECT authority_revision FROM activation.campus_control WHERE tenant_id=%s",
            (a.tenant_id,)) != (2,):
        raise ValueError("primary authority must remain exactly revision2")
    primary = first_witness.NativeSenderFixture(driver=driver, authority=authority, send=send, entry=entry,
        cascade=cascade, compose=compose, token=token, module_pins=module_pins,
        product_root=product_root, data=data, guard=guard, registrar=registrar, observer=observer,
        database=sources.database, tenant_id=a.tenant_id, card_id=a.card_id, notice_id=a.notice_id,
        approval_id=a.approval_id, snapshot_id=a.snapshot_id, case_token_id=a.case_token_id,
        operator_id=a.actor_operator_id, outbox_id=a.outbox_id, member_ref=a.member_ref,
        endpoint=a.endpoint, witnessed_tenant=authority.WitnessedTenantV1(tenant_id=a.tenant_id))
    return witness.NativeOriginFixture(first_module=first_witness, primary=primary,
        same_tenant_scope=same_facts, foreign_scope=foreign_facts)
