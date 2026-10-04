"""Finite native-failure source constructors and exact resource binding; UNRUN.
No connection creation, supplemental application, discovery or retry is supplied.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from time import monotonic
from types import ModuleType
from uuid import UUID, uuid4

FICTIONAL_OPERATOR = 'ACT1 Fixture Operator'
FICTIONAL_CREDENTIAL = 'act1-store-fictional-nonproduction'
FICTIONAL_FREEZE_ACTOR = 'act1-fixture-operator'
FICTIONAL_FREEZE_THROW = 'Fictional ACT1 sender fixture throw before activation setup.'
FICTIONAL_FREEZE_LIFT = 'Fictional ACT1 sender fixture lift before activation setup.'
SELECTORS = ('test_resume_blocker_control', 'test_cancel_active_delivery_query', 'test_guard_close_after_final_reads', 'test_either_victim_native_deadlock')
SUBCASES = (('control',), ('cancel',), ('guard_loss',), ('deadlock',))
HANDLES = ('mint_data', 'mint_guard', 'data', 'guard', 'recovery_data', 'recovery_guard', 'stop', 'registrar', 'blocker', 'observer')
WITNESS = Path('/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/witnesses/act1-sender-ordering-core-2026-10-04/test_notification_activation_sender_ordering.py')
WITNESS_PIN = [72037, '9ed25bef2564d43f3a3411e00302b6437c79291615457aebc288df27723df6ec']
FIRST_WITNESS = Path('/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/witnesses/act1-sender-first-uuid-2026-10-04/test_notification_activation_sender.py')
FIRST_WITNESS_PIN = [30104, '1cd67c5bf442673137e874c08a3d990400a6be490da0e3086c52a914f3a396ce']

@dataclass(frozen=True, kw_only=True)
class CampusSources:
    label: str
    tenant_id: UUID
    card_id: UUID
    notice_id: UUID
    approval_id: UUID
    actor_operator_id: UUID
    case_token_id: UUID
    snapshot_id: UUID
    entity: str
    graph: str
    member_refs: tuple[str, str]
    membership_ids: tuple[UUID, UUID]
    contact_ids: tuple[UUID, UUID]
    endpoint: str
    outbox_id: UUID

@dataclass(frozen=True, kw_only=True)
class PreparedSources:
    database: str
    creator: str
    expiry: datetime
    campuses: tuple[CampusSources, ...]
    phases: tuple[dict, ...]
    freeze_observations: tuple[dict, ...]
    completed_utc: datetime
    completed_monotonic: float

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

def _campus(owner, *, label, tenant, actor, entity, graph, expiry, people, compose, token):
    """Actual production audience/seal/notice/approval/token constructors only."""
    card = _one(owner, "INSERT INTO spine.cards(tenant_id,base) VALUES (%s,'active') "
        "RETURNING card_id", (tenant,))[0]
    _execute(owner, "INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) VALUES (%s,%s,0)",
             (tenant, card))
    members = tuple(sorted("fixture-member-" + uuid4().hex + "@example.edu" for _ in range(2)))
    if len(set(members)) != 2:
        raise ValueError("distinct fictional members required")
    endpoint = "555-0101"
    recipients, memberships, contacts = [], [], []
    for member in members:
        membership, as_of = _one(owner, "INSERT INTO spine.memberships "
            "(tenant_id,member_ref,entity_ref,relation,valid_from,source,as_of) "
            "VALUES (%s,%s,%s,'residence',clock_timestamp()-interval '30 days',"
            "'fixture.membership',clock_timestamp()-interval '1 minute') RETURNING membership_id,as_of",
            (tenant, member, entity))
        contact = _one(owner, "INSERT INTO spine.member_contacts "
            "(tenant_id,member_ref,channel,endpoint,opted_out,source,as_of,mirrored_at) "
            "VALUES (%s,%s,'sms',%s,false,'fixture.contacts',"
            "clock_timestamp()-interval '1 minute',clock_timestamp()) RETURNING contact_id",
            (tenant, member, endpoint))[0]
        memberships.append(UUID(str(membership))); contacts.append(UUID(str(contact)))
        recipients.append(people.Recipient(member_ref=member, entity_ref=entity, entity_path=(),
            relation="residence", source="fixture.membership", as_of=as_of,
            membership_ref=str(membership)))
    audience = people.dedupe(people.Audience(
        recipients=tuple(recipients), freshness_threshold_seconds=3600,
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
    return CampusSources(label=label, tenant_id=tenant, card_id=UUID(str(card)), notice_id=UUID(notice),
        approval_id=UUID(approval), actor_operator_id=UUID(str(actor)), case_token_id=UUID(case),
        snapshot_id=UUID(snapshot), entity=entity, graph=graph, member_refs=members,
        membership_ids=tuple(memberships), contact_ids=tuple(contacts),
        endpoint=endpoint, outbox_id=UUID(str(outbox)))

def prepare_sources(*, owner, creator, expiry, selector, driver, people, compose, token, freeze):
    for module, name in ((driver, "psycopg"), (people, "packages.spine.criteria.people"),
            (compose, "packages.spine.notify.compose"), (token, "packages.spine.notify.token"),
            (freeze, "packages.spine.notify.freeze")):
        _module(module, name)
    if selector not in SELECTORS:
        raise ValueError("one exact ordering selector required")
    database = _owner(owner, driver, creator)
    if _one(owner, "SHOW TimeZone") != ("UTC",):
        raise ValueError("explicit creator UTC required")
    if (type(expiry) is not datetime or expiry.tzinfo is None
            or expiry.utcoffset() != timezone.utc.utcoffset(expiry)
            or expiry <= _one(owner, "SELECT clock_timestamp()")[0]):
        raise ValueError("explicit future aware UTC expiry required")
    if _one(owner, "SELECT EXISTS(SELECT 1 FROM pg_namespace WHERE nspname='activation')") != (False,):
        raise ValueError("fresh pre-activation source database required")
    stem = uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))
    graph = "act1-ordering-fixture/" + stem
    _execute(owner, "INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) "
        "VALUES (%s,'graph','fictional fixture author',CURRENT_DATE,'ACT1 fictional ordering fixture')", (graph,))
    campuses, phases, freezes = [], [], []
    for label in SUBCASES[SELECTORS.index(selector)]:
        started, started_mono = datetime.now(timezone.utc), monotonic()
        tenant, campus_stem = uuid4(), stem + label
        actor, entity = _seat_campus(owner, tenant=tenant, stem=campus_stem, graph=graph)
        campus = _campus(owner, label=label, tenant=tenant, actor=actor, entity=entity, graph=graph,
            expiry=expiry, people=people, compose=compose, token=token)
        frozen = _freeze_campus(owner, campus=campus, freeze=freeze)
        _idle(owner, driver)
        campuses.append(campus); freezes.append(frozen)
        phases.append({"label":label, "started_utc":started, "started_monotonic":started_mono,
            "completed_utc":datetime.now(timezone.utc), "completed_monotonic":monotonic(),
            "native_completion_clock":_one(owner, "SELECT clock_timestamp()")[0],
            "sequence":["seat_operator_graph", "two_memberships_contacts", "dedupe_seal_assessment",
                "compose_notice", "explicit_expiry", "record_approval", "issue_case_token",
                "pending_outbox", "attributed_freeze_throw_lift"], "source_ids":campus, "freeze":frozen})
    _context(owner, campuses[0].tenant_id)
    if _one(owner, "SELECT value->'frozen' FROM spine.send_policy "
            "WHERE policy_key='global_send_freeze'") != (False,):
        raise ValueError("existing global freeze must be open")
    cap = _one(owner, "SELECT value->'cap' FROM spine.send_policy WHERE policy_key='blast_radius_cap'")[0]
    if type(cap) is not int or cap < 2:
        raise ValueError("existing two-person cap required")
    return PreparedSources(database=database, creator=creator, expiry=expiry,
        campuses=tuple(campuses), phases=tuple(phases), freeze_observations=tuple(freezes),
        completed_utc=datetime.now(timezone.utc), completed_monotonic=monotonic())

def provision_control(*, owner, creator, driver, sources):
    if type(sources) is not PreparedSources or creator != sources.creator:
        raise ValueError("actual source/creator binding required")
    if _owner(owner, driver, creator) != sources.database:
        raise ValueError("source database changed")
    try:
        for campus in sources.campuses:
            _context(owner, campus.tenant_id)
            _execute(owner, "INSERT INTO activation.campus_control "
                "(tenant_id,source_epoch,authority_revision,last_act_id,last_act_digest) "
                "VALUES (%s,0,0,NULL,NULL)", (campus.tenant_id,))
    finally:
        _context(owner, sources.campuses[0].tenant_id)
    if _one(owner, "SELECT spine.current_tenant()") != (sources.campuses[0].tenant_id,):
        raise ValueError("creator context restoration failed")
    _idle(owner, driver)

def resource_stamps(*, owner, sources, resources, driver):
    _owner(owner, driver, sources.creator)
    rows = []
    owner_pid = _one(owner, "SELECT pg_backend_pid()")[0]
    owner_endpoint = _one(owner, "SELECT inet_server_addr()::text,inet_server_port()")
    owner_context = _one(owner, "SELECT spine.current_tenant(),current_setting('app.tenant_id',true),"
        "current_setting('TimeZone'),current_setting('transaction_isolation'),"
        "current_setting('statement_timeout'),current_setting('lock_timeout'),"
        "current_setting('idle_in_transaction_session_timeout')")
    if (owner_context[:4] != (sources.campuses[0].tenant_id,str(sources.campuses[0].tenant_id),"UTC","read committed")
            or owner_context[4:] != ("15s","5s","15s")):
        raise ValueError("exact restored creator context/default timeouts required")
    rows.append({"schedule":None,"handle":"owner","pid":owner_pid,"endpoint":owner_endpoint,
        "role":sources.creator,"context":owner_context,"status":int(owner.info.transaction_status)})
    pids = {owner_pid}
    for campus, connections in zip(sources.campuses, resources, strict=True):
        if set(connections) != set(HANDLES):
            raise ValueError("exact ten named resources required")
        for label in HANDLES:
            conn = connections[label]
            role = "spine_activation_registrar" if label == "registrar" else "spine_app"
            pid, address, port = _runtime(conn, driver, role, campus.tenant_id, sources.database)
            if pid in pids:
                raise ValueError("fresh distinct native PIDs required")
            pids.add(pid)
            if owner_endpoint != (address, port): raise ValueError("one native endpoint required")
            timeout = _one(conn, "SELECT current_setting('statement_timeout'),"
                "current_setting('lock_timeout'),current_setting('idle_in_transaction_session_timeout')")
            if timeout != ("30s", "30s", "1min"):
                raise ValueError("exact finite choreography timeouts required")
            rows.append({"schedule":campus.label, "handle":label, "pid":pid,
                "endpoint":(address,port), "role":role, "tenant":campus.tenant_id,
                "timeouts":timeout, "status":int(conn.info.transaction_status)})
    return tuple(rows)

def make_fixtures(*, sources, selector, owner, resources, driver, authority, send, entry,
                  dispatch, locking, tenancy, cascade, compose, token, witness, first_witness,
                  product_root, module_pins, first_witness_pin, construction_pin):
    if type(sources) is not PreparedSources or selector not in SELECTORS:
        raise ValueError("actual source IDs and exact selector required")
    if tuple(c.label for c in sources.campuses) != SUBCASES[SELECTORS.index(selector)]:
        raise ValueError("exact one native-failure source schedule required")
    if len(resources) != len(sources.campuses):
        raise ValueError("complete fresh resource tuples required")
    for module, path, expected, name in (
            (witness,WITNESS,WITNESS_PIN,"act1_sender_ordering_witness"),
            (first_witness,FIRST_WITNESS,FIRST_WITNESS_PIN,"act1_sender_frozen_witness")):
        _module(module, name)
        if Path(module.__file__).resolve() != path:
            raise ValueError("exact qualified witness path required")
        b = path.read_bytes()
        if [len(b),sha256(b).hexdigest()] != expected:
            raise ValueError("exact qualified witness bytes required")
    if (tuple(witness.SELECTORS) != ('test_no_writer_resume_enters_two', 'test_writer_first_helper_stop', 'test_writer_first_direct_stop', 'test_helper_stop_rollback', 'test_writer_first_registrar_revoke', 'test_entry_first_helper_stop', 'test_entry_first_direct_stop', 'test_entry_first_registrar_revoke', 'test_prepared_data_loss_no_repeat')
            or witness.SUBCASES != (('control',), ('helper',), ('direct',), ('rollback',), ('revoke',), ('early', 'late'), ('early', 'late'), ('revoke',), ('loss',)) or witness.HANDLES != HANDLES):
        raise ValueError("ordering interface inventory changed")
    named = ((driver,"psycopg"),(authority,"packages.spine.activation.authority"),
        (send,"packages.spine.notify.send"),(entry,"packages.spine.notify.entry"),
        (dispatch,"packages.spine.notify.dispatch"),(locking,"packages.spine.notify.locking"),
        (tenancy,"packages.spine.tenancy"),(compose,"packages.spine.notify.compose"),
        (token,"packages.spine.notify.token"),(cascade,"packages.spine.notify.cascade"))
    pins = {x.name:x for x in module_pins}
    if len(module_pins) != 10 or len(pins) != 10 or set(pins) != {n for m,n in named}:
        raise ValueError("exact ten module pins required")
    root = Path(product_root)
    if not root.is_absolute() or root != root.resolve():
        raise ValueError("canonical materialized product root required")
    for module, name in named:
        _module(module, name); q = pins[name]
        b = Path(module.__file__).resolve().read_bytes()
        if (type(q) is not witness.ModulePin or Path(q.path) != Path(module.__file__).resolve()
                or [len(b),sha256(b).hexdigest()] != [q.size,q.digest]):
            raise ValueError("actual module source identity mismatch")
        if name != "psycopg" and (not Path(q.path).is_relative_to(root)
                or (q.size,q.digest) != witness.PINS[name]):
            raise ValueError("product root/exact overlay identity mismatch")
    before = resource_stamps(owner=owner,sources=sources,resources=resources,driver=driver)
    fixtures, grants = [], []
    try:
        for campus, connections in zip(sources.campuses,resources,strict=True):
            bundle, authorized = _grant(connections['registrar'],authority=authority,campus=campus)
            if _one(connections['observer'], "SELECT authority_revision,last_act_id FROM "
                    "activation.campus_control WHERE tenant_id=%s", (campus.tenant_id,)) != (2,authorized.act_id):
                raise ValueError("observed exact authorization revision required")
            grants.append({"schedule":campus.label,"bundle":bundle,"authorized":authorized,
                "native_clock":_one(connections['observer'],"SELECT clock_timestamp()")[0]})
            fixtures.append(witness.OrderingSchedule(label=campus.label,driver=driver,authority=authority,
                send=send,entry=entry,dispatch=dispatch,locking=locking,tenancy=tenancy,
                compose=compose,token=token,cascade=cascade,module_pins=module_pins,
                first_witness=first_witness,first_witness_pin=first_witness_pin,product_root=product_root,
                **connections,database=sources.database,tenant_id=campus.tenant_id,card_id=campus.card_id,
                notice_id=campus.notice_id,approval_id=campus.approval_id,snapshot_id=campus.snapshot_id,
                case_token_id=campus.case_token_id,operator_id=campus.actor_operator_id,
                outbox_id=campus.outbox_id,member_refs=campus.member_refs,membership_ids=campus.membership_ids,
                witnessed_tenant=authority.WitnessedTenantV1(tenant_id=campus.tenant_id),
                construction_custody_path=construction_pin['path'],
                construction_custody_size=construction_pin['bytes'],
                construction_custody_sha256=construction_pin['sha256']))
    finally:
        _context(owner,sources.campuses[0].tenant_id)
    after = resource_stamps(owner=owner,sources=sources,resources=resources,driver=driver)
    if before != after: raise ValueError("native resource context changed during grant construction")
    return tuple(fixtures), tuple(grants)
