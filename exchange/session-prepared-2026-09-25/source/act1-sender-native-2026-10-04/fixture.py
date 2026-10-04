"""Minimal initial ACT1 sender fixture; source preparation only, native UNRUN.

The future owner supplies actual modules, independently authenticated sessions,
and a fresh base-128 database. Source construction precedes both supplemental
applies. This module never connects, applies SQL, discovers or retries resources.
No activation reader result, sender origin, admission or callback is fabricated.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from types import ModuleType
from uuid import UUID, uuid4

WITNESS = Path('/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/witnesses/act1-sender-first-uuid-2026-10-04/test_notification_activation_sender.py')
WITNESS_SHA = '1cd67c5bf442673137e874c08a3d990400a6be490da0e3086c52a914f3a396ce'
SELECTORS = ['test_positive_fixed_local_full_send', 'test_synthetic_without_grant_is_untouched_unauthorized', 'test_fictional_nonsynthetic_is_untouched_missing_binding', 'test_arbitrary_transport_properties_are_untouched_unbound']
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


def _campus(owner, *, tenant, actor, entity, graph, expiry, people, compose, token, freeze):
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
    # A missing campus is already open. Two genuine fictional acts seat an
    # open row with attributable history; the schema owns episodes and version.
    freeze.set_freeze(owner, tenant_id=str(tenant), actor_ref=FICTIONAL_FREEZE_ACTOR,
        reason=FICTIONAL_FREEZE_THROW, frozen=True)
    freeze.set_freeze(owner, tenant_id=str(tenant), actor_ref=FICTIONAL_FREEZE_ACTOR,
        reason=FICTIONAL_FREEZE_LIFT, frozen=False)
    if _one(owner, "SELECT count(*) FROM spine.channel_suppressions "
            "WHERE tenant_id=%s AND channel='sms' AND endpoint=%s", (tenant, endpoint)) != (0,):
        raise ValueError("fresh fictional endpoint unexpectedly suppressed")
    return CampusSources(tenant_id=tenant, card_id=UUID(str(card)), notice_id=UUID(notice),
        approval_id=UUID(approval), actor_operator_id=UUID(str(actor)), case_token_id=UUID(case),
        snapshot_id=UUID(snapshot), entity=entity, graph=graph, member_ref=member,
        endpoint=endpoint, outbox_id=UUID(str(outbox)))

def prepare_sources(*, owner, creator, expiry, selector, driver, people, compose, token, freeze):
    """Actual one-campus source construction before D1 enforcement, including case 3."""
    for module, name in ((driver, "psycopg"), (people, "packages.spine.criteria.people"),
            (compose, "packages.spine.notify.compose"), (token, "packages.spine.notify.token"),
            (freeze, "packages.spine.notify.freeze")):
        _module(module, name)
    if selector not in SELECTORS:
        raise ValueError("one of exactly four frozen sender selectors required")
    database = _owner(owner, driver, creator)
    if _one(owner, "SHOW TimeZone") != ("UTC",):
        raise ValueError("explicit owner UTC required")
    if (type(expiry) is not datetime or expiry.tzinfo is None
            or expiry.utcoffset() != timezone.utc.utcoffset(expiry)
            or expiry <= _one(owner, "SELECT clock_timestamp()")[0]):
        raise ValueError("explicit future aware UTC expiry required")
    if _one(owner, "SELECT EXISTS(SELECT 1 FROM pg_namespace WHERE nspname='activation')") != (False,):
        raise ValueError("fresh pre-activation source database required")
    synthetic = selector != SELECTORS[2]
    stem = uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))
    graph, tenant = "act1-sender-fixture/" + stem, uuid4()
    _execute(owner, "INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) "
        "VALUES (%s,'graph','fictional fixture author',CURRENT_DATE,'ACT1 fictional owned fixture')", (graph,))
    _context(owner, tenant)
    # Case 3 starts false. It is never repaired through protected source DML.
    _execute(owner, "INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic,timezone) "
        "VALUES (%s,%s,'Example Campus (fictional)',%s,'UTC')",
        (tenant, "act1-sender-" + stem, synthetic))
    actor = _seat(owner, tenant, handle="act1-fixture-operator", name=FICTIONAL_OPERATOR)
    _execute(owner, "INSERT INTO spine.graph_releases"
        "(tenant_id,release_id,ontology_release,compiled_from) "
        "VALUES (%s,%s,'synthetic-campus-ontology/v0',%s::jsonb)",
        (tenant, graph, json.dumps({"fixture": "act1-sender"})))
    entity = "act1-space-" + stem
    _execute(owner, "INSERT INTO spine.graph_nodes "
        "(tenant_id,release_id,ontology_release,node_id,node_type,label,epistemic_class,provenance) "
        "VALUES (%s,%s,'synthetic-campus-ontology/v0',%s,'space','Example Hall (fictional)',"
        "'asserted_fact',%s::jsonb)", (tenant, graph, entity, json.dumps({"fixture": "act1-sender"})))
    primary = _campus(owner, tenant=tenant, actor=actor, entity=entity, graph=graph,
        expiry=expiry, people=people, compose=compose, token=token, freeze=freeze)
    if _one(owner, "SELECT value->'frozen' FROM spine.send_policy "
            "WHERE policy_key='global_send_freeze'") != (False,):
        raise ValueError("existing global freeze must be open")
    cap = _one(owner, "SELECT value->'cap' FROM spine.send_policy WHERE policy_key='blast_radius_cap'")[0]
    if type(cap) is not int or cap < 1:
        raise ValueError("existing one-person cap required")
    # Narrow apparatus precondition and evidence only; the witness oracle stays
    # frozen. Read the two genuine trigger-owned episodes without altering them.
    if _one(owner, "SELECT handle,display_name,active FROM spine.operators "
            "WHERE tenant_id=%s AND operator_id=%s", (tenant, actor)) != (
            FICTIONAL_FREEZE_ACTOR, FICTIONAL_OPERATOR, True):
        raise ValueError("freeze actor must name the actual active fictional operator")
    freeze_row = _one(owner, "SELECT to_jsonb(f) FROM spine.tenant_send_freeze f "
        "WHERE tenant_id=%s", (tenant,))[0]
    with owner.cursor() as cur:
        cur.execute("SELECT to_jsonb(e) FROM spine.send_freeze_episodes e "
            "WHERE tenant_id=%s ORDER BY e.at,e.episode_id", (tenant,))
        episodes = tuple(row[0] for row in cur.fetchall())
    if (len(episodes) != 2 or [(e["scope"], e["tenant_id"], e["action"],
            e["actor_ref"], e["reason"]) for e in episodes] != [
            ("tenant", str(tenant), "frozen", FICTIONAL_FREEZE_ACTOR, FICTIONAL_FREEZE_THROW),
            ("tenant", str(tenant), "unfrozen", FICTIONAL_FREEZE_ACTOR, FICTIONAL_FREEZE_LIFT)]):
        raise ValueError("actual attributable fictional throw/lift episodes required")
    if (freeze_row["frozen"] is not False or freeze_row["thrown_by"] != FICTIONAL_FREEZE_ACTOR
            or freeze_row["reason"] != FICTIONAL_FREEZE_LIFT
            or type(freeze_row["version"]) is not int or freeze_row["version"] < 1):
        raise ValueError("actual open campus freeze with trigger-owned version required")
    return PreparedSources(database=database, creator=creator, expiry=expiry,
        synthetic=synthetic, primary=primary, freeze_row=freeze_row,
        freeze_episodes=episodes)


def provision_control(*, owner, creator, driver, sources):
    """The only owner metadata insertion, after store apply and before sender apply."""
    if type(sources) is not PreparedSources or creator != sources.creator:
        raise ValueError("actual source/creator binding required")
    if _owner(owner, driver, creator) != sources.database:
        raise ValueError("source database changed")
    _context(owner, sources.primary.tenant_id)
    _execute(owner, "INSERT INTO activation.campus_control "
        "(tenant_id,source_epoch,authority_revision,last_act_id,last_act_digest) "
        "VALUES (%s,0,0,NULL,NULL)", (sources.primary.tenant_id,))


def make_fixture(*, sources, selector, owner, data, guard, registrar, observer,
                 driver, authority, send, entry, cascade, compose, token,
                 witness, product_root, module_pins):
    """Exact typed witness resource binding, with actual grants only for cases 1 and 4."""
    if type(sources) is not PreparedSources or selector not in SELECTORS:
        raise ValueError("actual source IDs and exact selector required")
    named = ((driver, "psycopg"), (authority, "packages.spine.activation.authority"),
        (send, "packages.spine.notify.send"), (entry, "packages.spine.notify.entry"),
        (cascade, "packages.spine.notify.cascade"), (compose, "packages.spine.notify.compose"),
        (token, "packages.spine.notify.token"))
    for module, name in named:
        _module(module, name)
    if (not isinstance(witness, ModuleType) or Path(witness.__file__).resolve() != WITNESS
            or sha256(WITNESS.read_bytes()).hexdigest() != WITNESS_SHA):
        raise ValueError("exact independent witness module required")
    if {n for n in witness.NotificationActivationSender.__dict__ if n.startswith("test_")} != set(SELECTORS):
        raise ValueError("exact four-selector witness required")
    if len({id(c) for c in (owner, data, guard, registrar, observer)}) != 5:
        raise ValueError("separate owner and four runtime connections required")
    if _owner(owner, driver, sources.creator) != sources.database:
        raise ValueError("setup owner database changed")
    a = sources.primary
    identities = [_runtime(conn, driver, role, a.tenant_id, sources.database)
        for conn, role in ((data, "spine_app"), (guard, "spine_app"),
            (registrar, "spine_activation_registrar"), (observer, "spine_app"))]
    if len({row[0] for row in identities}) != 4 or len({row[1:] for row in identities}) != 1:
        raise ValueError("four distinct native PIDs in one actual endpoint required")
    if type(module_pins) is not tuple or len(module_pins) != 7:
        raise ValueError("exact seven actual module pins required")
    pins = {p.name:p for p in module_pins}
    if set(pins) != {name for module,name in named}:
        raise ValueError("actual module pin set mismatch")
    root = Path(product_root)
    if not root.is_absolute():
        raise ValueError("absolute product root required")
    for module, name in named:
        p = pins[name]
        b = Path(module.__file__).resolve().read_bytes()
        if (type(p) is not witness.ModulePin or Path(p.path) != Path(module.__file__).resolve()
                or [len(b), sha256(b).hexdigest()] != [p.size, p.digest]):
            raise ValueError("actual module source identity mismatch")
        if name.startswith("packages.") and not Path(p.path).is_relative_to(root):
            raise ValueError("product module outside owned root")
    if selector in (SELECTORS[0], SELECTORS[3]):
        context = authority.CallerContextV1(tenant_id=a.tenant_id, operator_id=a.actor_operator_id)
        bundle = authority.record_fixture_bundle(registrar, context,
            authority.build_bundle_request(context=context, bundle_id=uuid4(),
                notice_id=a.notice_id, approval_id=a.approval_id))
        ratify = authority.apply_fixture_act(registrar, context, authority.ActRequestV1(
            tenant_id=a.tenant_id, request_id=uuid4(), act_id=uuid4(), bundle_id=bundle.bundle_id,
            act_kind="ratify", actor_operator_id=a.actor_operator_id, expected_revision=0))
        authority.apply_fixture_act(registrar, context, authority.ActRequestV1(
            tenant_id=a.tenant_id, request_id=uuid4(), act_id=uuid4(), bundle_id=bundle.bundle_id,
            act_kind="authorize", actor_operator_id=a.actor_operator_id, expected_revision=1,
            prior_act_id=ratify.act_id))
    return witness.NativeSenderFixture(driver=driver, authority=authority, send=send, entry=entry,
        cascade=cascade, compose=compose, token=token, module_pins=module_pins,
        product_root=product_root, data=data, guard=guard, registrar=registrar, observer=observer,
        database=sources.database, tenant_id=a.tenant_id, card_id=a.card_id, notice_id=a.notice_id,
        approval_id=a.approval_id, snapshot_id=a.snapshot_id, case_token_id=a.case_token_id,
        operator_id=a.actor_operator_id, outbox_id=a.outbox_id, member_ref=a.member_ref,
        endpoint=a.endpoint, witnessed_tenant=authority.WitnessedTenantV1(tenant_id=a.tenant_id))
