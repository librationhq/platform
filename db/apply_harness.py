#!/usr/bin/env python3
"""The LIVE apply harness — migration zero verified on real PostgreSQL (G-5).

The catalog-level check here (pg_class.relrowsecurity/relforcerowsecurity +
pg_policies) is the REAL RLS enforcement proof; the stdlib lint is the floor
(slice-1 door F-2/F-3, banked in fix_plan). Runs the recorded Docker protocol
(Live rule 2026-07-18): a daemon-down machine gets the protocol printed and a
RED exit — an unverified migration set is not green anywhere.

What one run proves, in order:
  1. every migration applies cleanly, in order, ON_ERROR_STOP, to a scratch
     postgres:18-alpine;
  2. file_sha256 reconciled into spine.schema_migrations (0001's in-file
     placeholder law, slice-1 F-5);
  3. CATALOG: every spine.* table outside the GLOBAL allowlist has
     relrowsecurity AND relforcerowsecurity AND ≥1 policy;
  4. BEHAVIOR: tenant context sees its row; no context sees ZERO rows
     (fail-closed); a context-free INSERT is refused;
  5. the sealed store's teeth: UPDATE and DELETE on spine.events raise —
     including under session_replication_role=replica (ENABLE ALWAYS, door
     F-2); an unknown literal WITH a card is refused by the FK alone (door
     F-1: the witness isolates the constraint it names); a card-scoped
     literal without a card is refused by the card_scope CHECK.
Zero dependencies; docker + the container's own psql do the SQL work.

WHAT THESE GUARDS DEFEND AGAINST, AND WHAT THEY DO NOT — read this
before trusting a green run. Five doors on migration 0008 each defeated
the previous one's guard, and the fifth found the reason underneath all
of them:

    **MIGRATIONS RUN AS A SUPERUSER, AND NO GUARD ON THE PRODUCT SCHEMA
    CAN FENCE A HOSTILE SUPERUSER.** A superuser can replace a
    `pg_catalog` builtin in place (same OID, so every pin on the calling
    function stays byte-identical), own a SECURITY DEFINER function that
    is exempt from RLS by construction, `ALTER ROLE`, or set
    `session_replication_role`. Each of those defeats these checks, and
    two of them were demonstrated defeating them while the whole gate
    printed GREEN.

So the honest scope: **these checks catch MISTAKES, and the narrow class
of weakenings that happen to wear a shape they enumerate.** They are
tripwires with real value — they have caught a wide-open policy, a
missing write rule, a re-aimed anchor, and a leaky view. They are NOT a
defence against an adversarial migration author, and a green run must
never be read as one. Guards that look like they fence a hostile
migration, while sitting one schema or one quoted identifier away from
bypass, manufacture false confidence — which is worse than no guard,
because the next reviewer reads the label and stops looking.

Closing that gap is a POSTURE change, not another check: run migrations
as a non-superuser, non-BYPASSRLS role that does not own the tenant
tables, so `FORCE ROW LEVEL SECURITY` binds the migration author too.
Parked for the founder as Q-7 with its evidence; the tripwires below are
worth keeping either way.
"""
from __future__ import annotations

import ast
import hashlib
import pathlib
import re
import runpy
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from db import bootstrap  # one captured closed boundary, also used by release/fixtures
from road.suite import image as test_database_image
from road.tier import APPLY_PROBE_NAME
MIGRATIONS = sorted((ROOT / "migrations").glob("*.sql"))
#: schema-qualified (slice-4 door O-4): a same-named table in another schema
#: can never ride the exemption.
GLOBALS = {
    "spine.emergency_handoff_settings",  # PR83: fixed GLOBAL provisional version data only

           # send_classes (0085, Q-20 seeded): the six-class reference —
           # platform rows, no tenant rows, no person data, ever.
           "spine.send_classes",
           "spine.schema_migrations", "spine.event_literals", "spine.releases",
           "spine.taxonomy_leaves", "spine.taxonomy_vocab",
           "spine.ontology_types", "spine.verification_map",
           "spine.verification_params",
           # provider_health (0066, founder ruling Q-14): the model-provider
           # breaker is an upstream-dependency fact shared across every
           # tenant, carries no person-data, and has no tenant_id — RLS would
           # hide a global outage from the surface that must elevate the 911
           # line. Reviewed, not convenient.
           "spine.provider_health",
           # send_policy (0067, Q-22): platform policy rows (ratified cap,
           # global freeze) — no tenant rows, no person data; the tenant
           # kill switch is the RLS'd spine.tenant_send_freeze.
           "spine.send_policy",
           # notice_templates (0103, founder ruling D-086 2026-08-17): the
           # member-facing SENTENCES as a ratified release — the founder's
           # words, platform vocabulary exactly as 0005's six release
           # tables are. No tenant rows and no person data: the store holds
           # template text and slot NAMES only, never a slot VALUE. The one
           # per-campus word in every body is the `{campus}` slot, resolved
           # from spine.tenants.display_name at draft and written to the
           # tenant-scoped spine.notices.template_slots.
           "spine.notice_templates",
           # ai_model_routing + ai_model_prices (0105, founder ruling D-094
           # 2026-08-20): per-step model choice and per-(provider, model)
           # prices as FOUNDER-RATIFIED ROWS — platform configuration, the
           # same class as send_policy and provider_health. No tenant rows,
           # no person data, ever: a provider name, a vendor model id, a
           # version label, a price and a cite.
           "spine.ai_model_routing", "spine.ai_model_prices"}
#: `spine.send_freeze_episodes` (0083) is NOT here, and the Q-25 door is why:
#: the table carries a tenant_id, so exempting it from RLS to make the
#: GLOBAL half readable would have unpoliced every campus's half too. It is
#: RLS'd like any tenant table and carries ONE named second policy for the
#: global rows — the reviewed law change step 3b admits below.
CONTAINER = "spine-scratch-pg"
#: the ONE tenant predicate every non-global policy must carry, asserted
#: as an expression rather than counted (step 3b). Changing this string is
#: a law change: reviewed, never convenient.
TENANT_QUAL = "(tenant_id = spine.current_tenant())"
#: THE ONE REVIEWED SECOND POLICY IN THE SYSTEM (Q-25's door, 2026-08-08) —
#: a law change, not an exemption, and written as a single (table, policy)
#: pair so it can never widen to a second table or a second name. 0083's
#: episode log is tenant-scoped like any table carrying a tenant_id, and its
#: GLOBAL episodes carry no tenant at all: a platform-wide freeze stops every
#: campus, so the record of it belongs to every campus. The alternative was
#: exempting the whole table from RLS, which would have unpoliced the
#: TENANT halves to publish the global ones. The predicate is pinned here
#: exactly as the tenant one is, on BOTH read and write, so this admits one
#: named policy — never a `USING (true)` wearing its name.
#: DISCLOSED, because a `WITH CHECK` is a WRITE grant and not only a read
#: one: this policy lets ANY campus's session INSERT a tenant-NULL episode —
#: a platform-freeze record naming whoever it likes — which is narrower than
#: the alternative it replaced (no RLS on the table at all, which unpoliced
#: every campus's half too) and is the known ceiling of publishing the
#: global half this way. AND THE FIRST POLICY'S `WITH CHECK` IS THE SAME
#: CLASS ONE ROW OVER: `tenant_isolation` lets a campus's own session
#: INSERT an episode for ITSELF, so this log is sealed against other
#: campuses and against erasure — never against a campus writing its own
#: history. Said here as well as in 0083 because half a disclosed ceiling
#: is the thing this file exists to prevent.
#: AND THE OTHER HALF OF THAT CEILING, disclosed beside it rather than left
#: for a reader to derive: `tenant_id IS NULL` is not a comparison to the
#: anchor, so it stays TRUE when there is no tenant context at all. Step 4's
#: fail-closed law — "no context sees NOTHING", which this harness asserts on
#: spine.reports — therefore has exactly ONE exception in the system: a
#: connection that has set no tenant can read the GLOBAL episodes, and write
#: them. Same publication as above, not a second one; named here because a
#: law with an unwritten exception is the thing this file exists to prevent.
GLOBAL_EPISODE_POLICY = ("spine.send_freeze_episodes",
                         "global_episodes_visible")
GLOBAL_EPISODE_QUAL = "(tenant_id IS NULL)"
#: and the ONE function all of those resolve through (0001, hardened by
#: 0009). Pinned because a redefinition leaves every policy's text
#: intact and changes what all of them mean — and pinned across THREE
#: columns, because the fourth door hijacked the anchor while leaving
#: `prosrc` byte-identical, by re-aiming its search_path (`proconfig`).
#: `prosecdef` joins them so the anchor can never quietly become
#: SECURITY DEFINER.
ANCHOR_BODY = ("SELECT nullif(pg_catalog.current_setting('app.tenant_id', "
               "true), '')::pg_catalog.uuid")
ANCHOR_CONFIG = "{search_path=pg_catalog}"
TENANT = "00000000-0000-4000-8000-000000000001"
#: the anti-witness's marker, planted in the SECOND tenant's data and
#: hunted for everywhere. Distinctive on purpose: it must not collide
#: with anything a migration seeds.
CANARY = "CAMPUS-TWO-CANARY-b7f31c94"
#: Use the same immutable pgvector image the suite pulls before its tests.
IMAGE = test_database_image(ROOT.parent)


def run(*args: str, stdin: bytes | None = None, check: bool = True,
        timeout: int = 60) -> subprocess.CompletedProcess:
    # EVERY step is time-bounded (the first live run hung >25 min on a docker
    # CLI call against a starting daemon — the Live rule's half-dead class;
    # a hung step must become a NAMED red, never silence).
    try:
        return subprocess.run(list(args), input=stdin, capture_output=True,
                              check=check, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise SystemExit(f"✗ step timed out after {timeout}s: {' '.join(args[:4])}…")


def psql(sql: str | bytes, *, expect_fail: bool = False, tenant: str | None = None,
         user: str = "postgres", named: str | None = None,
         bridge: bootstrap.Bridge | None = None) -> str:
    """Run SQL in the scratch container. `named` (door N-2): on an expected
    refusal, the refusing constraint/mechanism's NAME must appear in stderr —
    a probe that is refused for a different reason than it claims is an empty
    witness (the F-1 lesson, made structural)."""
    if isinstance(sql, str):
        sql = sql.encode('UTF8')
    if tenant:
        sql = f"SET app.tenant_id = '{tenant}';\n".encode() + sql
    p = run("docker", "exec", "-i", CONTAINER, "psql", "-U", user,
            "-d", "spine", "-v", "ON_ERROR_STOP=1", "-qtA", "-f", "-",
            stdin=sql, check=False)
    ok = p.returncode == 0
    err = p.stderr.decode()
    if expect_fail and ok:
        raise SystemExit(f"✗ expected refusal but succeeded (as {user}):\n{sql[:200]}")
    if not expect_fail and not ok:
        raise SystemExit(f"✗ psql failed (as {user}):\n{sql[:200]}\n{err[:500]}")
    if expect_fail and named and named not in err:
        raise SystemExit(
            f"✗ EMPTY WITNESS: refusal came from something other than "
            f"'{named}' (as {user}):\n{err[:300]}")
    if bridge is not None and ok:
        print(bridge.checked_notice(err))
    return p.stdout.decode().strip()




def probe_0127_governed_handoff():
    """PR83 paired predicate probes; no canonical/export claim for dummy bytes.

    SOURCE INTERFACE: adopted typed INSERTs must derive complete records/proofs.
    Run only in the root-owned unchanged fixed harness, never a child worker.
    """
    import json
    from uuid import uuid4
    def quoted(value):
        return "'" + str(value).replace("'", "''") + "'"
    def js(value):
        return quoted(json.dumps(value,sort_keys=True,separators=(',',':')))+'::jsonb'
    actor=json.loads(psql("SELECT json_build_object('id',operator_id,'handle',handle) FROM spine.operators "
                         "WHERE tenant_id='"+TENANT+"' AND handle='dean-rivera' AND active;",tenant=TENANT))
    graph=psql("SELECT g.release_id FROM spine.graph_releases g JOIN spine.releases r USING(release_id) "
               "WHERE g.tenant_id='"+TENANT+"' AND r.kind='graph' ORDER BY r.ratified_at DESC,r.release_id DESC LIMIT 1;",tenant=TENANT)
    assert graph and actor['id'], '0127 producer prerequisites must actually exist'
    prior=psql("SELECT artifact_id FROM spine.emergency_handoff_heads WHERE tenant_id='"+TENANT+"';",tenant=TENANT)
    body={'request_id':str(uuid4()),'replaces_artifact_id':prior or None,'reason':'Fictional harness authority.',
          'owner_handle':actor['handle'],'contacts':[{'contact_ref':'fictional-harness-desk','endpoint':'555-0142'}],
          'template_id':'fictional_referral_v1','mode':'fake_auto'}
    request={'action':'ratify','tenant_id':TENANT,'actor_id':actor['id'],'body':body,'graph_release_ref':graph}
    declaration="SELECT set_config('app.handoff_actor_id',"+quoted(actor['id'])+",false);"
    # set_config SELECT would add a result line; SET preserves one JSON result.
    declaration='SET app.handoff_actor_id='+quoted(actor['id'])+';'
    made=json.loads(psql('SET ROLE spine_app; '+declaration+
        'INSERT INTO spine.emergency_handoff_artifacts(tenant_id,request_id,request_snapshot) VALUES('
        +quoted(TENANT)+','+quoted(body['request_id'])+','+js(request)+') '
        "RETURNING json_build_object('artifact_id',artifact_id,'proof',ratification_proof);",tenant=TENANT))
    ratified={k:v for k,v in made['proof'].items() if k!='_actor'}
    revoke={'request_id':str(uuid4()),'reason':'End fictional harness authority.','artifact_id':made['artifact_id']}
    request={'action':'revoke','tenant_id':TENANT,'actor_id':actor['id'],'body':revoke}
    revoked=json.loads(psql('SET ROLE spine_app; '+declaration+
        'INSERT INTO spine.emergency_handoff_revocations(tenant_id,artifact_id,request_id,request_snapshot) VALUES('
        +quoted(TENANT)+','+quoted(made['artifact_id'])+','+quoted(revoke['request_id'])+','+js(request)+'); '
        "SELECT payload FROM spine.event_staging WHERE tenant_id="+quoted(TENANT)+
        " AND literal='emergency_handoff.artifact_revoked' AND payload->>'request_id'="+quoted(revoke['request_id'])+';',tenant=TENANT))
    revoked={k:v for k,v in revoked.items() if k!='_actor'}
    card=psql('INSERT INTO spine.cards(tenant_id,overlay) VALUES('+quoted(TENANT)+",'engaged') RETURNING card_id;",tenant=TENANT)
    for offset,(literal,payload) in enumerate([('emergency_handoff.artifact_ratified',ratified),
                                              ('emergency_handoff.artifact_revoked',revoked)]):
        def event(cid,content):
            return ('INSERT INTO spine.events(tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,row_hash) VALUES('
                +quoted(TENANT)+','+str(127000+offset)+','+('NULL' if cid is None else quoted(cid))+','+quoted(literal)
                +",'human',"+quoted(actor['handle'])+','+js(content)+",decode('00','hex'),decode('00','hex')); ")
        got=psql('BEGIN; SET LOCAL ROLE spine_app; '+event(None,payload)+
            'SET CONSTRAINTS ALL IMMEDIATE; SELECT count(*) FROM spine.events WHERE tenant_id='+quoted(TENANT)+
            ' AND seq='+str(127000+offset)+'; ROLLBACK;',tenant=TENANT)
        assert got=='1', '0127 positive artifact predicate inserted no real row'
        psql('SET ROLE spine_app; '+event(None,{k:v for k,v in payload.items() if k!='scope'}),
             tenant=TENANT,expect_fail=True,named='card_scope')
        psql('SET ROLE spine_app; '+event(None,{**payload,'scope':'system'}),
             tenant=TENANT,expect_fail=True,named='eh_artifact_event_shape')
        psql('SET ROLE spine_app; '+event(card,payload),
             tenant=TENANT,expect_fail=True,named='eh_artifact_event_shape')
    # A legitimate store-discovered manual episode, not fabricated send authority.
    episode=psql('SET ROLE spine_app; INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES('
                 +quoted(TENANT)+','+quoted(card)+') RETURNING episode_id;',tenant=TENANT)
    assert episode, '0127 page needs a real episode'
    psql('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES('+quoted(TENANT)+
         ",'fictional-harness-oncall') ON CONFLICT DO NOTHING;",tenant=TENANT)
    contact=psql('SELECT contact_ref FROM spine.oncall_contacts WHERE tenant_id='+quoted(TENANT)+';',tenant=TENANT)
    minutes=psql("SELECT value->>'minutes' FROM spine.send_policy WHERE policy_key='oncall_page_ack' ORDER BY version DESC LIMIT 1;")
    assert minutes.isdecimal() and contact
    # Match incumbent _page's source writes exactly, then force deferred checks.
    page_sql=("WITH made AS (INSERT INTO spine.pages(tenant_id,subject_kind,subject_id,card_id,contact_ref,channel,ack_deadline) VALUES("
        +quoted(TENANT)+",'emergency_handoff',"+quoted(episode)+','+quoted(card)+','+quoted(contact)
        +",'seam',now()+make_interval(mins=>"+minutes+")) RETURNING *) INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) "
        "SELECT tenant_id,card_id,'page.sent',jsonb_build_object('page_id',page_id::text,'subject_kind',subject_kind,"
        "'subject_id',subject_id::text,'contact',contact_ref,'channel',channel,'ack_deadline',ack_deadline::text,"
        "'_actor',jsonb_build_object('type','system_job','ref','paging.sweep')) FROM made; ")
    got=psql('BEGIN; SET LOCAL ROLE spine_app; '+page_sql+'SET CONSTRAINTS ALL IMMEDIATE; SELECT count(*) FROM spine.pages WHERE tenant_id='
             +quoted(TENANT)+" AND subject_kind='emergency_handoff' AND subject_id="+quoted(episode)+'; ROLLBACK;',tenant=TENANT)
    assert got=='1', '0127 new page predicate positive did not exist'
    for kind in ('escalation_task','fold_quarantine','restore_reach_high_need'):
        got=psql('BEGIN; SET LOCAL ROLE spine_app; INSERT INTO spine.pages(tenant_id,subject_kind,subject_id,card_id,contact_ref,channel,ack_deadline) VALUES('
            +quoted(TENANT)+','+quoted(kind)+',gen_random_uuid(),'+quoted(card)+','+quoted(contact)
            +",'seam',now()+interval '30 minutes') RETURNING subject_kind; SET CONSTRAINTS ALL IMMEDIATE; ROLLBACK;",tenant=TENANT)
        assert got==kind, '0127 changed an incumbent page subject'
    psql('SET ROLE spine_app; INSERT INTO spine.pages(tenant_id,subject_kind,subject_id,card_id,contact_ref,channel,ack_deadline) VALUES('
         +quoted(TENANT)+",'bogus_kind',gen_random_uuid(),"+quoted(card)+','+quoted(contact)+",'seam',now()+interval '30 minutes');",
         tenant=TENANT,expect_fail=True,named='pages_subject_kind_check')
    settings=json.loads(psql('SET ROLE spine_app; SELECT settings FROM spine.emergency_handoff_settings WHERE version=1 AND provisional;'))
    assert type(settings) is dict and all(type(v) is int and v>0 for v in settings.values())
    assert 'tenant_id' not in settings and 'contact_ref' not in settings
    psql('SET ROLE spine_app; UPDATE spine.emergency_handoff_settings SET provisional=false WHERE version=1;',
         expect_fail=True,named='eh_immutable')
    for bad in ({**settings,'extra':1},{**settings,'max_starts':True}):
        psql('SET ROLE spine_app; INSERT INTO spine.emergency_handoff_settings(version,provisional,settings) VALUES(1,true,'+js(bad)+');',
             expect_fail=True,named='eh_settings_shape')
    print('• 0127: real complete artifact proofs satisfy the card-free predicates; missing/wrong scope and card attachment refuse by their named guards. Four page subjects admit real rows and bogus_kind refuses. Global settings remain typed and immutable. Predicate evidence only, no canonical/export or delivery claim.')


def probe_0131_staged_event_is_kept():
    """0131's re-witness (STAGING-1): every staged event is kept, for the
    app role and the owner alike. Each probe is one psql session that
    stages its own ordinary row and ends rolled back, so nothing it writes
    survives it.

    Called BEFORE `probe_0127_governed_handoff`, deliberately: once 0127's
    probe stages its artifact facts, 0127's `eh_staging_no_truncate` fires
    first on a TRUNCATE (triggers fire in name order) and refuses under its
    own name, which would make the TRUNCATE probe below an empty witness.

    The fold itself is Python (`store/fold.py`), so it runs in the suite —
    `test_staging_kept`'s fold leg, the journeys and the living loop; here
    its one statement, `SET folded = true WHERE tenant_id … AND staging_id
    …`, is driven byte for byte.
    """
    mine = (f"tenant_id = '{TENANT}' AND staging_id = (SELECT staging_id "
            "FROM spine.event_staging WHERE payload->>'notice_id' = "
            "'n-harness-0131')")
    stage = ("BEGIN; INSERT INTO spine.event_staging (tenant_id, card_id, "
             f"literal, payload) VALUES ('{TENANT}', gen_random_uuid(), "
             "'notice.drafted', '{\"notice_id\": \"n-harness-0131\", "
             "\"_actor\": {\"type\": \"system_job\", \"ref\": \"harness\"}}'); ")
    flip = f"UPDATE spine.event_staging SET folded = true WHERE {mine}; "
    for who in ("spine_app", "postgres"):
        for clause in ("literal = 'notice.approved'",
                       "payload = jsonb_set(payload, '{notice_id}', "
                       "'\"n-forged\"')",
                       "payload = jsonb_set(payload, '{_actor,ref}', "
                       "'\"someone-else\"')",
                       "card_id = gen_random_uuid()",
                       "created_at = created_at - interval '1 day'",
                       "staging_seq = staging_seq + 1",
                       "staging_id = gen_random_uuid()"):
            psql(stage + f"UPDATE spine.event_staging SET {clause} "
                 f"WHERE {mine}; ROLLBACK;", tenant=TENANT, user=who,
                 expect_fail=True, named="staging_rows_are_kept")
        # a FOLDED row is the read model, kept the same way; and the
        # un-flip that would seal one fact twice
        psql(stage + flip + "UPDATE spine.event_staging SET payload = "
             f"jsonb_set(payload, '{{notice_id}}', '\"n-forged\"') WHERE "
             f"{mine}; ROLLBACK;", tenant=TENANT, user=who,
             expect_fail=True, named="staging_rows_are_kept")
        psql(stage + flip + "UPDATE spine.event_staging SET folded = false "
             f"WHERE {mine}; ROLLBACK;", tenant=TENANT, user=who,
             expect_fail=True, named="staging_rows_are_kept")
        # the flip CARRYING a rewrite (round 3; door 5102's B1): beside the
        # flip only the whole-row comparison can refuse it, so a comparison
        # that dropped a column would admit `notice.drafted` becoming
        # `notice.approved` as it is flipped
        psql(stage + "UPDATE spine.event_staging SET folded = true, "
             f"literal = 'notice.approved' WHERE {mine}; ROLLBACK;",
             tenant=TENANT, user=who, expect_fail=True,
             named="staging_rows_are_kept")
        flipped = psql(stage + flip.replace("; ", " RETURNING folded; ")
                       + "ROLLBACK;", tenant=TENANT, user=who)
        assert flipped == "t", \
            f"0131: the fold's own flip returned {flipped!r} as {who}"
    psql(stage + f"DELETE FROM spine.event_staging WHERE {mine}; ROLLBACK;",
         tenant=TENANT, expect_fail=True, named="staging_rows_are_kept")
    psql(stage + "TRUNCATE spine.event_staging; ROLLBACK;", tenant=TENANT,
         expect_fail=True, named="staging_never_truncated")
    print("• 0131: a staged event is kept — every rewrite of every column "
          "but `folded` refused BY NAME for spine_app and the owner, a "
          "folded row's rewrite, the un-flip and the flip carrying a "
          "rewritten literal likewise, the owner's "
          "DELETE and TRUNCATE refused BY NAME, and the fold's own flip "
          "admitted for both")


def probe_0133_native_refusal_reaches_triage():
    """0133's re-witness (K1): `card_triage_signals.refused` reads a trusted
    step-level native refusal, and nothing else about the view moved.

    Each case is its own card. The positive is a staged
    `understand.abstained` whose cause is `refusal`, whose `_actor` is the
    ai_run it names and whose step is one of u1-u8; each negative breaks
    exactly one of those conditions and must read `false`. A card without a
    report stays absent (0022's law). The column list and the grant set are
    asserted equal to main's as measured on main's schema through 0132; the
    grant literal below is that measurement.
    """
    import json
    # Measured on main's schema (7d9185ace, migrations through 0132).
    main_grants = (
        "spine_app:INSERT,spine_app:SELECT,spine_app:UPDATE,"
        "spine_console_owner:DELETE,spine_console_owner:INSERT,"
        "spine_console_owner:MAINTAIN,spine_console_owner:REFERENCES,"
        "spine_console_owner:SELECT,spine_console_owner:TRIGGER,"
        "spine_console_owner:TRUNCATE,spine_console_owner:UPDATE")
    run_x = "00000000-0000-4000-8000-0000000013a1"
    run_y = "00000000-0000-4000-8000-0000000013a2"

    def payload(**over):
        p = {"step": "u2", "ai_run_id": run_x, "cause": "refusal",
             "_actor": {"type": "ai_run", "ref": run_x}}
        p.update(over)
        return json.dumps({k: v for k, v in p.items() if v is not None})

    cases = [
        ("00000000-0000-4000-8000-000000001331", payload(), "true"),
        ("00000000-0000-4000-8000-000000001332",
         payload(_actor={"type": "system_job", "ref": run_x}), "false"),
        ("00000000-0000-4000-8000-000000001333",
         payload(_actor={"type": "ai_run", "ref": run_y}), "false"),
        ("00000000-0000-4000-8000-000000001334",
         payload(ai_run_id=None), "false"),
        ("00000000-0000-4000-8000-000000001335",
         payload(step="u9"), "false"),
        ("00000000-0000-4000-8000-000000001336",
         payload(cause="transport_error"), "false"),
    ]
    for card, body, want in cases:
        psql(f"INSERT INTO spine.cards (tenant_id, card_id) VALUES "
             f"('{TENANT}', '{card}');", tenant=TENANT)
        psql("INSERT INTO spine.reports (tenant_id, card_id, "
             "source_channel, verification_tier, shield_level, "
             "content_text, provenance, intake_priority) VALUES "
             f"('{TENANT}', '{card}', 'member_web', 'unverified', "
             "'elevated', 'refusal probe', '{}', 'normal');", tenant=TENANT)
        psql("INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
             f"payload) VALUES ('{TENANT}', '{card}', 'understand.abstained', "
             f"'{body}');", tenant=TENANT)
        got = psql("SELECT refused::text FROM spine.card_triage_signals "
                   f"WHERE tenant_id = '{TENANT}' AND card_id = '{card}';",
                   tenant=TENANT)
        assert got == want, (
            f"0133's refusal arm reads {got!r} for {body}, expected {want!r}")
    bare = "00000000-0000-4000-8000-000000001337"
    psql(f"INSERT INTO spine.cards (tenant_id, card_id) VALUES "
         f"('{TENANT}', '{bare}');", tenant=TENANT)
    psql("INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
         f"payload) VALUES ('{TENANT}', '{bare}', 'understand.abstained', "
         f"'{payload()}');", tenant=TENANT)
    assert psql("SELECT count(*) FROM spine.card_triage_signals "
                f"WHERE tenant_id = '{TENANT}' AND card_id = '{bare}';",
                tenant=TENANT) == "0", \
        "0133 dropped 0022's law: a card with no report reached the view"
    cols = psql("SELECT string_agg(attname, ',' ORDER BY attnum) "
                "FROM pg_attribute WHERE attrelid = "
                "'spine.card_triage_signals'::regclass AND attnum > 0 "
                "AND NOT attisdropped;")
    assert cols == ("tenant_id,card_id,base,created_at,tier_rank,degraded,"
                    "refused"), f"0133 moved the view's columns: {cols}"
    grants = psql("SELECT coalesce(string_agg(DISTINCT CASE WHEN a.grantee "
                  "= 0 THEN 'PUBLIC' ELSE a.grantee::regrole::text END "
                  "|| ':' || a.privilege_type, ','), '') FROM pg_class k, "
                  "aclexplode(k.relacl) a WHERE k.oid = "
                  "'spine.card_triage_signals'::regclass;")
    assert grants == main_grants, \
        f"0133 changed the view's grants: {grants}"
    psql("SET ROLE spine_console_reader; "
         "SELECT count(*) FROM spine.card_triage_signals;",
         tenant=TENANT, expect_fail=True, named="permission denied")
    print("• 0133: a trusted native refusal reads refused (true), five "
          "untrusted shapes read false, a reportless card stays absent, "
          "columns and grants are main's")


def probe_page_delivery_word():
    """PG-1's re-witness of card_scope after its widening: the enumerated
    card-free list gained exactly one word, `page.delivery_attempted`, and
    every other arm is byte-identical to its newest statement (0127).

    (i) a card-free delivery seal WITHOUT its scope key refuses at
    card_scope; (ii) a card-free literal outside the enumerated list still
    refuses even WITH a scope key; (iii) a card-free delivery seal WITH its
    scope key is admitted, as the app role, in a transaction rolled back.
    The positive here binds the seal's shape only: its ids name no rows.
    The complete-row positive (a real fold-quarantine page, delivered over
    a fake wire, its seal folded into spine.events with card_id NULL and
    scope system) is `test_page_delivery.Delivery.
    test_w12_a_CARD_FREE_seal_folds_with_scope`, run in the suite.
    """
    def seal(seq, literal, payload):
        return ("INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
                "actor_type, actor_ref, payload, canonical_bytes, row_hash) "
                f"VALUES ('{TENANT}', {seq}, NULL, '{literal}', 'system_job', "
                f"'page_delivery.beat', '{payload}', '\\x00'::bytea, "
                "'\\x00'::bytea);")
    shape = ('{"page_id": "00000000-0000-4000-8000-00000000a001", '
             '"attempt_id": "00000000-0000-4000-8000-00000000a002", '
             '"slot": "primary", "seat_ref": "fictional-harness-seat", '
             '"wire": "fake", "outcome": "accepted", "try_no": 1')
    psql(seal(999911, "page.delivery_attempted", shape + "}"),
         expect_fail=True, named="card_scope", user="postgres")
    psql(seal(999912, "notice.approved", '{"scope": "system"}'),
         expect_fail=True, named="card_scope", user="postgres")
    got = psql("BEGIN; SET LOCAL ROLE spine_app; "
               + seal(999913, "page.delivery_attempted",
                      shape + ', "scope": "system"}')
               + " SET CONSTRAINTS ALL IMMEDIATE; SELECT count(*) FROM "
               f"spine.events WHERE tenant_id = '{TENANT}' AND seq = 999913;"
               " ROLLBACK;", tenant=TENANT)
    assert got == "1", (
        "page.delivery_attempted: a card-free seal WITH scope was not "
        f"admitted ({got!r})")
    print("• PG-1: card_scope admits page.delivery_attempted card-free only "
          "with its scope key, and still refuses a card-free literal outside "
          "the enumerated list; the complete-row positive is W12 "
          "(test_page_delivery).")


def probe_page_escalation_word():
    """PG-2's re-witness of its two restatements: card_scope's enumerated
    card-free list gained exactly `page.manual_fallback_recorded`, and
    send_policy_value_is_typed gained exactly the `oncall_backup_ack` arm.

    (i) a card-free manual-path record WITHOUT its scope key refuses at
    card_scope; (ii) a card-free literal outside the enumerated list still
    refuses even WITH a scope key; (iii) a card-free record WITH its scope
    key is admitted, as the app role, in a transaction rolled back (its ids
    name no rows; the complete-row positive, a real fold-quarantine page
    recorded through the route and folded with card_id NULL and scope
    system, is `test_page_delivery.Escalation.test_w23_...`); (iv) an
    `oncall_backup_ack` value that is untyped, or whose minutes are not
    positive, refuses at send_policy_value_is_typed.
    """
    def seal(seq, literal, payload):
        return ("INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
                "actor_type, actor_ref, payload, canonical_bytes, row_hash) "
                f"VALUES ('{TENANT}', {seq}, NULL, '{literal}', 'human', "
                f"'fictional-harness-seat', '{payload}', '\\x00'::bytea, "
                "'\\x00'::bytea);")
    shape = ('{"page_id": "00000000-0000-4000-8000-00000000a011", '
             '"outcome": "attempted"')
    psql(seal(999921, "page.manual_fallback_recorded", shape + "}"),
         expect_fail=True, named="card_scope", user="postgres")
    psql(seal(999922, "notice.approved", '{"scope": "system"}'),
         expect_fail=True, named="card_scope", user="postgres")
    got = psql("BEGIN; SET LOCAL ROLE spine_app; "
               + seal(999923, "page.manual_fallback_recorded",
                      shape + ', "scope": "system"}')
               + " SET CONSTRAINTS ALL IMMEDIATE; SELECT count(*) FROM "
               f"spine.events WHERE tenant_id = '{TENANT}' AND seq = 999923;"
               " ROLLBACK;", tenant=TENANT)
    assert got == "1", (
        "page.manual_fallback_recorded: a card-free record WITH scope was "
        f"not admitted ({got!r})")
    for value in ('{"minutes": "30"}', '{"minutes": 0}', '{"mins": 30}'):
        psql("INSERT INTO spine.send_policy (policy_key, value, version, "
             f"ratified_by, ratified_at) VALUES ('oncall_backup_ack', "
             f"'{value}', 9, 'harness', '2026-11-11');",
             expect_fail=True, named="send_policy_value_is_typed",
             user="postgres")
    print("• PG-2: card_scope admits page.manual_fallback_recorded card-free "
          "only with its scope key, and still refuses a card-free literal "
          "outside the enumerated list; send_policy_value_is_typed refuses an "
          "untyped or non-positive oncall_backup_ack; the complete-row "
          "positive is W23 (test_page_delivery).")


def probe_0135_ri_rechecks():
    """Actual new FK hardening and named replica refusal in both schemas."""
    for schema in ('spine', 'intake_meta'):
        setup = f"""BEGIN;
CREATE TABLE {schema}.bootstrap_ri_probe (
 tenant_id uuid NOT NULL, card_id uuid NOT NULL,
 CONSTRAINT bootstrap_ri_probe_binding FOREIGN KEY(tenant_id,card_id)
 REFERENCES spine.cards(tenant_id,card_id));
INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic)
 VALUES('00000000-0000-4000-8000-00000000f701','bootstrap-ri-probe','Fictional RI Probe',true);
INSERT INTO spine.cards(tenant_id,card_id) VALUES
 ('{TENANT}','00000000-0000-4000-8000-00000000f702'),
 ('00000000-0000-4000-8000-00000000f701','00000000-0000-4000-8000-00000000f703');
SET LOCAL session_replication_role=replica;
INSERT INTO {schema}.bootstrap_ri_probe VALUES('{TENANT}','00000000-0000-4000-8000-00000000f702');
"""
        states = psql(setup + f"SELECT count(*)=2 AND bool_and(tgenabled='A') FROM pg_catalog.pg_trigger WHERE tgrelid='{schema}.bootstrap_ri_probe'::regclass AND tgisinternal; ROLLBACK;")
        assert states == 't', f'0135: {schema} new FK not actually ALWAYS'
        psql(setup + f"INSERT INTO {schema}.bootstrap_ri_probe VALUES('{TENANT}','00000000-0000-4000-8000-00000000f703'); ROLLBACK;",
             expect_fail=True, named='bootstrap_ri_probe_binding')
    print('•0135: both tenant schemas admit lawful rows and refuse cross-tenant FK writes under replica.')


def probe_0137_operator_roles():
    """0137's laws, live (REG-1; rulings 259 class 5 and 140): the role CHECK
    refuses a fifth role by its name; row security binds the table for
    spine_app (its own campus reads every seeded grant, another campus and
    no context read none, a write naming another campus is refused); the
    enclosure refuses a shield seat on a campus that is not fictional, and
    admits an approver there, so the refusal is the enclosure's."""
    other = "00000000-0000-4000-8000-000000000129"
    real = "00000000-0000-4000-8000-00000000129c"
    seeded = psql(f"SELECT count(*) FROM spine.operator_roles"
                  f" WHERE tenant_id = '{TENANT}';")
    assert int(seeded) > 0, "0137 seeded no grant, so every zero below is empty"
    assert psql("SELECT count(*) FROM spine.operator_roles;", tenant=TENANT,
                user="spine_app") == seeded, \
        "0137: spine_app cannot read its own campus's grants"
    psql(f"INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic)"
         f" VALUES ('{other}', 'reg1-other', 'Reg1 Other (synthetic)', true),"
         f" ('{real}', 'reg1-not-fiction', 'Reg1 Not Fiction', false);")
    for ctx in (other, None):
        assert psql("SELECT count(*) FROM spine.operator_roles;", tenant=ctx,
                    user="spine_app") == "0", \
            f"0137: grants of another campus are readable ({ctx or 'no context'})"
    grant = ("INSERT INTO spine.operator_roles (tenant_id, handle, role, zone,"
             " granted_by) VALUES ('{t}', '{h}', '{r}', {z}, 'harness');")
    psql(grant.format(t=TENANT, h="dean-rivera", r="approver", z="'probe'"),
         tenant=other, user="spine_app", expect_fail=True,
         named="row-level security policy")
    psql(grant.format(t=TENANT, h="ops-lead", r="janitor", z="NULL"),
         tenant=TENANT, user="spine_app", expect_fail=True,
         named="operator_roles_role_is_known")
    psql(f"INSERT INTO spine.operators (tenant_id, handle, display_name,"
         f" password_hash) VALUES ('{real}', 'reg1-seat', 'Reg1 Seat',"
         f" crypt('x', gen_salt('bf')));", tenant=real)
    for role in ("shield_officer", "shield_backup"):
        psql(grant.format(t=real, h="reg1-seat", r=role, z="NULL"),
             tenant=real, expect_fail=True, named="fictional enclosure")
    psql(grant.format(t=real, h="reg1-seat", r="approver", z="'zone-north'"),
         tenant=real)
    print(f"• 0137: the campus registry's {seeded} grants are read by their own "
          "campus as spine_app and by no other campus or empty context; a "
          "cross-campus write is refused by row security; a fifth role by "
          "operator_roles_role_is_known; a shield seat on a non-fictional "
          "campus by the enclosure (ruling 140), which admits an approver there.")


def probe_stopped_beat_pages():
    """0163's re-witness (widened by 0172): `pages_subject_kind_check`,
    admits the eleven governed subjects (`stopped_beat`, `observer_silent`,
    `harm_risk_model`, `harm_risk_notify` beside the seven incumbents from
    0147) and still refuses a kind outside the list; and the observer's mark
    columns exist on spine.tenants, NULL until an observer looks. Positives
    run as the app role in a transaction rolled back. An `emergency_handoff`
    row is not one of them: its trigger refuses a row with no episode before
    this CHECK is reached, so the constraint's own definition is read for
    the whole list and `probe_0127_governed_handoff` drives that kind's real
    row. The complete-row positives (a real observer writing and delivering
    the page; a worker beat paging a silent observer) are
    `test_stopped_beat_alarm`, run in the suite.
    """
    def page(kind, subject):
        return ("INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, "
                "card_id, contact_ref, channel, ack_deadline) VALUES "
                f"('{TENANT}', '{kind}', '{subject}', NULL, "
                "'fictional-harness-oncall', 'seam', now());")
    psql(page("stopped_beats", "00000000-0000-4000-8000-00000000b135"),
         expect_fail=True, named="pages_subject_kind_check", user="postgres")
    for kind in ("stopped_beat", "observer_silent", "escalation_task",
                 "fold_quarantine", "restore_reach_high_need",
                 "appeal_unanswered", "record_request_unanswered",
                 "record_request_flood", "harm_risk_model", "harm_risk_notify"):
        got = psql("BEGIN; SET LOCAL ROLE spine_app; "
                   + page(kind, "00000000-0000-4000-8000-00000000b136")
                   + " SELECT count(*) FROM spine.pages WHERE tenant_id = "
                   f"'{TENANT}' AND subject_kind = '{kind}' AND subject_id = "
                   "'00000000-0000-4000-8000-00000000b136'; ROLLBACK;",
                   tenant=TENANT)
        assert got == "1", f"0163/0172: subject kind {kind!r} not admitted ({got!r})"
    check = psql("SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE "
                 "conrelid = 'spine.pages'::regclass AND conname = 'pages_subject_kind_check';")
    kinds = ("appeal_unanswered", "emergency_handoff", "escalation_task", "fold_quarantine",
             "harm_risk_model", "harm_risk_notify",
             "observer_silent", "record_request_flood", "record_request_unanswered",
             "restore_reach_high_need", "stopped_beat")
    assert (check.count("::text") == len(kinds) and
            all(f"'{k}'::text" in check for k in kinds)), f"0163/0172: the list moved ({check!r})"
    cols = psql("SELECT string_agg(column_name || ':' || data_type, ',' "
                "ORDER BY column_name) FROM information_schema.columns "
                "WHERE table_schema = 'spine' AND table_name = 'tenants' "
                "AND column_name LIKE 'observer%';")
    assert cols == ("observer_look_again_by:timestamp with time zone,"
                    "observer_looked_at:timestamp with time zone,"
                    "observer_run_id:uuid"), f"0163: mark columns {cols!r}"
    print("• 0163/0172: pages_subject_kind_check admits stopped_beat, "
          "observer_silent, harm_risk_model, and harm_risk_notify beside the "
          "seven incumbents (11 total) and refuses a kind outside the list; "
          "the observer's mark columns exist on spine.tenants; the "
          "complete-row positives are test_stopped_beat_alarm.")


def probe_0138_role_zone_name():
    """Forward zone correction: actual INSERTs, not a private regex oracle.

    Every attempt creates a valid, otherwise ungranted fictional operator in
    its own rolled-back transaction, so neither FK nor uniqueness can stand
    in for the named zone CHECK. The app role still takes the real write path.
    The unchanged complete workorder catalog sweep checks SQL/Python parity
    on the admitted PostgreSQL environment; bracket ranges depend on collation.
    """
    handle = "zone-law-harness"
    assert psql("SELECT count(*) FROM spine.operators WHERE tenant_id = "
                f"'{TENANT}' AND handle = '{handle}';") == "0", \
        "0138: the dedicated fictional probe operator already exists"
    setup = (
        "BEGIN; INSERT INTO spine.operators "
        "(tenant_id, handle, display_name, password_hash) VALUES "
        f"('{TENANT}', '{handle}', 'Zone Law Harness (fictional)', "
        "crypt('x', gen_salt('bf'))); SET LOCAL ROLE spine_app; ")

    def grant(zone):
        return ("INSERT INTO spine.operator_roles "
                "(tenant_id, handle, role, zone, granted_by) VALUES "
                f"('{TENANT}', '{handle}', 'approver', {zone}, 'harness'); ")

    positives = ("NULL", "'!'", "'~'", "'a!~b'", "repeat('A',64)",
                 "'!' || repeat('A',62) || '~'")
    for zone in positives:
        stored = psql(setup + grant(zone)
                      + f"SELECT zone IS NOT DISTINCT FROM ({zone}) "
                      "FROM spine.operator_roles "
                      f"WHERE tenant_id = '{TENANT}' AND handle = '{handle}'; "
                      "ROLLBACK;", tenant=TENANT)
        assert stored == "t", f"0138: lawful zone did not survive INSERT: {zone}"
    negatives = ("''", "repeat('A',65)", "'a' || chr(127) || 'b'",
                 "'a' || chr(1) || 'b'", "'a' || chr(28) || 'b'",
                 "' '", "'a b'", "'a' || chr(9) || 'b'",
                 "'a' || chr(10) || 'b'", "'a' || chr(13) || 'b'",
                 "'a' || chr(133) || 'b'", "'a' || chr(160) || 'b'",
                 "'a' || chr(233) || 'b'", "'a' || chr(23383) || 'b'",
                 "'a' || chr(8203) || 'b'")
    for zone in negatives:
        psql(setup + grant(zone) + "ROLLBACK;", tenant=TENANT,
             expect_fail=True, named="operator_roles_zone_is_a_name")
    assert psql("SELECT count(*) FROM spine.operators WHERE tenant_id = "
                f"'{TENANT}' AND handle = '{handle}';") == "0", \
        "0138: the rolled-back zone probe left an operator behind"
    print("• 0138: actual app-role zone INSERTs admit NULL, printable ASCII "
          "boundaries and length64; empty/65/DEL/control/whitespace/Unicode "
          "refuse by operator_roles_zone_is_a_name; fixture writes roll back.")


def probe_0158_app_assumes_console_reader():
    """0158's live re-witness (#464): spine_app can assume spine_console_reader
    with strict least privilege (ADMIN FALSE, INHERIT FALSE, SET TRUE).

    Positive:
      - pg_auth_members records exact flags (admin_option=false,
        inherit_option=false, set_option=true) on (spine_console_reader ->
        spine_app), zero members on spine_console_owner, and no reverse
        membership (spine_app -> spine_console_reader);
      - as user="spine_app" (the real non-superuser login), SET LOCAL ROLE
        spine_console_reader changes current_user to spine_console_reader and
        reads its own tenant's console.queue row, then restores spine_app on
        transaction end.
    Negative:
      - spine_app is refused SET LOCAL ROLE spine_console_owner;
      - spine_app is refused GRANT spine_console_reader TO spine_console_owner
        (ADMIN FALSE);
      - while SET LOCAL ROLE spine_console_reader, direct SELECT on
        spine.reports, spine.cards, spine.events and spine.event_staging is
        refused;
      - while SET LOCAL ROLE spine_console_reader, foreign-campus rows in
        console.queue and no-context reads both return 0 (RLS still binds).
    """
    flags = psql(
        "SELECT m.admin_option::text || ',' || m.inherit_option::text || ',' "
        "|| m.set_option::text "
        "FROM pg_auth_members m "
        "JOIN pg_roles r ON r.oid = m.roleid "
        "JOIN pg_roles mem ON mem.oid = m.member "
        "WHERE r.rolname = 'spine_console_reader' "
        "  AND mem.rolname = 'spine_app';"
    )
    assert flags == "false,false,true", (
        f"0158: pg_auth_members flags for (spine_console_reader -> spine_app) "
        f"are {flags!r}, expected 'false,false,true' (ADMIN FALSE, INHERIT "
        "FALSE, SET TRUE)"
    )
    owner_members = psql(
        "SELECT count(*) FROM pg_auth_members m "
        "JOIN pg_roles r ON r.oid = m.roleid "
        "WHERE r.rolname = 'spine_console_owner';"
    )
    assert owner_members == "0", (
        f"0158: spine_console_owner has {owner_members} member(s), expected 0"
    )
    reverse_members = psql(
        "SELECT count(*) FROM pg_auth_members m "
        "JOIN pg_roles r ON r.oid = m.roleid "
        "JOIN pg_roles mem ON mem.oid = m.member "
        "WHERE r.rolname = 'spine_app' "
        "  AND mem.rolname = 'spine_console_reader';"
    )
    assert reverse_members == "0", (
        f"0158: spine_console_reader is a member of spine_app ({reverse_members})"
    )

    other = "00000000-0000-4000-8000-000000000158"
    own_card = "00000000-0000-4000-8000-000000001581"
    foreign_card = "00000000-0000-4000-8000-000000001582"
    psql(
        f"INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
        f"VALUES ('{other}', 'other-campus-0158', 'Other Campus 0158', true) "
        "ON CONFLICT (tenant_id) DO NOTHING;"
    )
    for tid, cid, body in (
        (TENANT, own_card, "0158 own campus probe"),
        (other, foreign_card, "0158 foreign campus probe"),
    ):
        psql(
            f"INSERT INTO spine.cards (tenant_id, card_id) VALUES "
            f"('{tid}', '{cid}');",
            tenant=tid,
        )
        psql(
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
            "verification_tier, shield_level, reporter_ref, content_text, "
            "provenance, intake_priority) VALUES "
            f"('{tid}', '{cid}', 'member_web', 'unverified', 'default', "
            f"'probe-0158@example.edu', '{body}', '{{}}', 'normal');",
            tenant=tid,
        )

    # Positive: spine_app assumes spine_console_reader and reads own queue row.
    got = psql(
        "BEGIN; SET LOCAL ROLE spine_console_reader; "
        f"SELECT current_user || '|' || count(*)::text FROM console.queue "
        f"WHERE card_id = '{own_card}'; COMMIT; SELECT current_user;",
        tenant=TENANT,
        user="spine_app",
    )
    assert got == "spine_console_reader|1\nspine_app", (
        f"0158: spine_app SET LOCAL ROLE spine_console_reader returned {got!r}"
    )

    # Negative 1: spine_app STILL CANNOT assume spine_console_owner.
    psql(
        "BEGIN; SET LOCAL ROLE spine_console_owner; ROLLBACK;",
        tenant=TENANT,
        user="spine_app",
        expect_fail=True,
        named="permission denied",
    )

    # Negative 2: while SET LOCAL ROLE spine_console_reader, base tables refuse.
    for reach in (
        "SELECT count(*) FROM spine.reports",
        "SELECT count(*) FROM spine.cards",
        "SELECT count(*) FROM spine.events",
        "SELECT count(*) FROM spine.event_staging",
    ):
        psql(
            f"BEGIN; SET LOCAL ROLE spine_console_reader; {reach}; ROLLBACK;",
            tenant=TENANT,
            user="spine_app",
            expect_fail=True,
            named="permission denied",
        )

    # Negative 3: while SET LOCAL ROLE spine_console_reader, foreign-campus
    # rows and no-context reads both return 0 (RLS still binds).
    assert psql(
        "BEGIN; SET LOCAL ROLE spine_console_reader; "
        f"SELECT count(*) FROM console.queue WHERE card_id = '{foreign_card}'; "
        "ROLLBACK;",
        tenant=TENANT,
        user="spine_app",
    ) == "0", "0158: spine_app as spine_console_reader saw a foreign campus card"
    assert psql(
        "BEGIN; SET LOCAL ROLE spine_console_reader; "
        f"SELECT count(*) FROM console.queue WHERE card_id = '{own_card}'; "
        "ROLLBACK;",
        tenant=other,
        user="spine_app",
    ) == "0", "0158: foreign tenant context saw own campus card as reader"
    assert psql(
        "BEGIN; SET LOCAL ROLE spine_console_reader; "
        "SELECT count(*) FROM console.queue; ROLLBACK;",
        user="spine_app",
    ) == "0", "0158: no-context console.queue read as spine_app was not fail-closed"

    # Negative 4: ADMIN FALSE refuses GRANT spine_console_reader by spine_app.
    psql(
        "GRANT spine_console_reader TO spine_console_owner;",
        tenant=TENANT,
        user="spine_app",
        expect_fail=True,
        named="permission denied",
    )

    for tid, cid in ((TENANT, own_card), (other, foreign_card)):
        psql(f"DELETE FROM spine.reports WHERE card_id = '{cid}';", tenant=tid)
        psql(f"DELETE FROM spine.cards WHERE card_id = '{cid}';", tenant=tid)
    print(
        "• 0158: pg_auth_members flags exact (admin=f, inherit=f, set=t) · "
        "spine_app assumes spine_console_reader and reads own queue only · "
        "spine_console_owner, base tables, foreign campus, no-context and "
        "ADMIN re-grant all strictly refused"
    )


def _migration_probe_files(folder):
    for path in sorted(pathlib.Path(folder).glob("apply_probe_*.py")):
        if not APPLY_PROBE_NAME.fullmatch(path.name) or path.is_symlink() or not path.is_file():
            raise ValueError(f"invalid migration probe file {path.name}")
        yield path


def _declared_tables(path):
    """Read an optional literal INSERT_ONLY_TABLES assignment from the source."""
    tree = ast.parse(path.read_bytes(), filename=str(path))
    declarations = []
    for statement in tree.body:
        if isinstance(statement, ast.AnnAssign):
            targets = [statement.target]
        elif isinstance(statement, ast.Assign):
            targets = statement.targets
        else:
            continue
        if statement.value is not None and any(
            isinstance(target, ast.Name) and target.id == "INSERT_ONLY_TABLES" for target in targets
        ):
            declarations.append(statement.value)
    if not declarations:
        return ()
    if len(declarations) != 1:
        raise ValueError(f"{path.name} needs a single INSERT_ONLY_TABLES assignment")
    tables = ast.literal_eval(declarations[0])
    if not isinstance(tables, tuple) or any(
        not isinstance(table, str) or not re.fullmatch(r"spine\.[a-z_][a-z0-9_]*", table)
        for table in tables
    ):
        raise ValueError(f"{path.name} needs a tuple of schema-qualified INSERT_ONLY_TABLES")
    return tables


def run_migration_probes(query, folder=ROOT):
    """Run standalone probe(psql) callbacks against the harness's scratch database."""
    for path in _migration_probe_files(folder):
        tables = _declared_tables(path)
        module = runpy.run_path(str(path), run_name=f"db.{path.stem}")
        probe = module.get("probe")
        if module.get("INSERT_ONLY_TABLES", ()) != tables:
            raise ValueError(f"{path.name} needs a literal INSERT_ONLY_TABLES assignment")
        if (probe is None and not tables) or (probe is not None and not callable(probe)):
            raise ValueError(f"{path.name} needs a callable probe or an insert-only table declaration")
        if probe is not None:
            probe(query)


def declared_insert_only_tables(folder=ROOT):
    return {table for path in _migration_probe_files(folder) for table in _declared_tables(path)}


def wait_for_spine(runner=run, pause=time.sleep) -> bool:
    """Wait until the scratch `spine` database answers on the server that
    stays; True when it does, else print the failure line and False."""
    # **`pg_isready` IS A PROXY, AND IT ANSWERED YES TOO EARLY.**
    # The gate failed with `database "spine" does not exist` on a
    # loaded machine: the official entrypoint runs a TEMPORARY
    # postmaster while it bootstraps, `pg_isready` says "accepting
    # connections" against that one, and `POSTGRES_DB=spine` has not
    # been created yet. Nothing was wrong with the migrations — the
    # harness asked the wrong question and believed the answer.
    #
    # `db_util.start_db()` papers over the same race with a
    # `sleep(2)`, which is a bet on timing rather than a proof. So
    # this waits for two answers in the same attempt: the `spine`
    # database answers a query over the container's socket, and
    # answers it over TCP on 127.0.0.1. The entrypoint starts its
    # temporary postmaster with `listen_addresses=''` and stops it
    # once `spine` exists, so only the server started after that
    # answers over TCP. A readiness check that can be true while the
    # thing you need is absent is a readiness check for something else.
    for _ in range(90):
        if (runner("docker", "exec", CONTAINER, "psql", "-U", "postgres",
                   "-d", "spine", "-qtAc", "SELECT 1",
                   check=False, timeout=30).returncode == 0
                and runner("docker", "exec", "-e", "PGPASSWORD=scratch",
                           CONTAINER, "psql", "-h", "127.0.0.1", "-U",
                           "postgres", "-d", "spine", "-qtAc", "SELECT 1",
                           check=False, timeout=30).returncode == 0):
            return True
        pause(1)
    print("db-apply: ✗ the scratch `spine` database never answered")
    return False


def main() -> int:
    captured = bootstrap.capture(MIGRATIONS, ledger_mode='reconciled')
    # ── the Docker protocol (Live rule 2026-07-18), every step bounded ──────
    if run("docker", "info", check=False, timeout=30).returncode != 0:
        print("db-apply: ✗ docker daemon unavailable — the LIVE apply did not run.")
        print("  Protocol: pgrep -x 'Docker Desktop' (must be empty) → open -a 'Docker Desktop'")
        print("  → re-run this harness once the daemon answers `docker info`.")
        return 1
    # egress probe only when the image isn't already local (the stack-true
    # spike image usually is; a needless pull is the slow path we just lived).
    have = run("docker", "image", "inspect", IMAGE, check=False, timeout=30)
    if have.returncode != 0:
        if run("docker", "pull", "alpine", check=False, timeout=120).returncode != 0:
            print("db-apply: ✗ egress probe failed (daemon up, pulls dead — the half-dead state the Live rule names)")
            return 1
        if run("docker", "pull", IMAGE, check=False, timeout=600).returncode != 0:
            print(f"db-apply: ✗ could not pull {IMAGE}")
            return 1

    run("docker", "rm", "-f", "-v", CONTAINER, check=False, timeout=30)
    run("docker", "run", "-d", "--rm", "--name", CONTAINER,
        "-e", "POSTGRES_PASSWORD=scratch", "-e", "POSTGRES_DB=spine",
        IMAGE, timeout=60)
    try:
        if not wait_for_spine():
            return 1

        # 1 · apply in order + 2 · reconcile shas
        prior45 = None
        for m in captured.migrations:
            if m.version == '0046' and captured.bridge is not None:
                bridge = captured.bridge
                print(f'• bootstrap captured {bridge.identity} sql_sha={bridge.sha}')
                output = psql(bridge.source, bridge=bridge)
                receipt = bridge.committed_receipt(output)
                prior45 = receipt['prior45_sha']
                print(output)
            if m.version == '0047':
                psql(bootstrap.PRE47)
            psql(m.source)
            sha = m.sha
            version = m.version
            if version == '0046' and prior45 is not None:
                psql(bootstrap.ledger_guard(prior45))
            psql("SET app.tenant_id = '';"  # globals need no tenant; explicit
                 f"UPDATE spine.schema_migrations SET file_sha256='{sha}' "
                 f"WHERE version='{version}';")
            print(f"• applied {m.name} · sha reconciled {sha[:12]}…")

        # 3 · catalog-level RLS law
        rows = psql(
            "SELECT n.nspname || '.' || c.relname, c.relrowsecurity,"
            " c.relforcerowsecurity,"
            " (SELECT count(*) FROM pg_policies p"
            "   WHERE p.schemaname=n.nspname AND p.tablename=c.relname)"
            " FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace"
            " WHERE n.nspname NOT LIKE 'pg\\_%'"
            "   AND n.nspname <> 'information_schema'"
            "   AND c.relkind IN ('r','p');")
        # ── matviews: refused, not audited ──────────────────────────
        matviews = psql(
            "SELECT n.nspname || '.' || c.relname FROM pg_class c "
            "JOIN pg_namespace n ON n.oid = c.relnamespace "
            "WHERE c.relkind = 'm' AND n.nspname NOT LIKE 'pg\\_%' "
            "AND n.nspname <> 'information_schema';")
        if matviews.strip():
            print("db-apply: ✗ MATERIALIZED VIEW(S) present, and RLS "
                  "cannot apply to a snapshot: "
                  f"{matviews.split()}. A rider read every tenant's "
                  "reports through one while this harness printed GREEN. "
                  "If a matview is genuinely needed, that is a decision "
                  "with a recorded reason, not a migration.")
            return 1

        bad = []
        for line in rows.splitlines():
            name, rls, force, npol = line.split("|")
            if name in GLOBALS:
                continue
            if rls != "t" or force != "t" or int(npol) < 1:
                bad.append(line)
        if bad:
            print("db-apply: ✗ RLS law violated at catalog level:", bad)
            return 1
        print(f"• catalog: every non-global spine table FORCE-RLS'd with a policy "
              f"({len(rows.splitlines())} tables, {len(GLOBALS)} enumerated globals)")

        # 3b · THE POLICY ITSELF, not merely its existence (0008 door F1).
        # `npolicies >= 1` is satisfied by `USING (true)`. A synthetic
        # forward migration containing nothing but
        #   ALTER POLICY tenant_isolation ON spine.reports USING (true);
        # passed every migration lint AND printed the line above — "every
        # non-global spine table FORCE-RLS'd with a policy" — while a
        # victim tenant's visible report count went from 200 to 22 000.
        # Row-level security was ON, FORCED, and policied the whole time.
        # The catalog said yes to the wrong question.
        #
        # So the EXPRESSION is asserted now, for every non-global table
        # and for EVERY policy on it (a second permissive `USING (true)`
        # policy is an OR, and would otherwise pass unseen). One query,
        # no seeding, and nothing for a migration to re-spell around.
        # BOTH DIRECTIONS. `qual` governs what a session may READ;
        # `with_check` governs what it may WRITE, and a policy reading
        #   USING (tenant_id = spine.current_tenant()) WITH CHECK (true)
        # is an ordinary-looking new table that lets one campus INSERT
        # rows into another campus's data — measured, and it passed the
        # first version of this very check. `with_check` defaults to
        # `qual` when omitted (all 39 policies today), so `coalesce` is
        # the honest read of the effective write rule.
        #
        # And the ANCHOR ITSELF, because every policy above resolves
        # through one function: `CREATE OR REPLACE FUNCTION
        # spine.current_tenant()` can leave every policy's text intact
        # while changing what all 39 of them MEAN. The behavioural probes
        # do not catch it — a redefinition that only widens when the
        # session cooperates (`SET app.override_tenant = …`) leaves
        # steps 4 and 11 printing green, which was measured, not
        # imagined. So the anchor's body is pinned here too.
        #
        # What this still does NOT cover, stated so nobody rests on it:
        # **THIS DISCLOSURE WAS FALSE IN ALL THREE OF ITS CLAIMS**, three
        # lines above the code it described — a rider checked each. Step
        # 3 now sees `('r','p')`; a definer view over `spine.reports` IS
        # caught, by the anti-witness, measured; and "only ordinary
        # tables exist today" was untrue of a system carrying EIGHT
        # views (console ×3, graph ×4, spine ×1 — a later count of
        # "seven" was also wrong, which is why this one is stated as
        # measured on the date below rather than remembered).
        # **AND THE `'p'` HALF IS TRUE OF THE CODE AND VACUOUS IN
        # FACT**: there are zero partitioned tables today, so that
        # widening is a guard against a future, not a hole it closed.
        # Measured 2026-08-04: 53 tables, 8 views, 0 matviews, 0
        # partitioned, 0 foreign tables. A comment is a
        # specification, and this one had rotted into a false alibi for
        # the exact holes it named.
        #
        # THE ONE REAL REMAINING HOLE, named because it is real: a
        # MATERIALIZED VIEW. It holds rows, RLS cannot apply to it, and
        # the anti-witness — which does enumerate `'m'` — probes ROW
        # CONTENT against a canary planted after the matview's snapshot
        # was taken, so it sees nothing. Two checks, one blind spot
        # each. The census below therefore refuses matviews outright
        # rather than pretending to guard them: a snapshot of a
        # tenant-scoped table is a copy no policy governs, and if one is
        # ever genuinely needed that is a decision, not a migration.
        anchor = psql(
            "SELECT coalesce(prosrc,'<no body>') || ' | ' ||"
            " coalesce(proconfig::text,'<no config>') || ' | ' || prosecdef"
            " FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace"
            " WHERE n.nspname='spine' AND p.proname='current_tenant';")
        # …and the identity of what the anchor RESOLVES TO. Pinning the
        # body was not enough a second time: `CREATE OR REPLACE
        # FUNCTION pg_catalog.current_setting(text, boolean)` keeps the
        # builtin's OID, so all three pinned columns above stay
        # byte-identical while the anchor quietly answers to a different
        # function. A replacement cannot stay `LANGUAGE internal`, so
        # that is the thing to check.
        lang = psql(
            "SELECT l.lanname FROM pg_proc p"
            " JOIN pg_language l ON l.oid = p.prolang"
            " JOIN pg_namespace n ON n.oid = p.pronamespace"
            " WHERE n.nspname='pg_catalog' AND p.proname='current_setting'"
            "   AND p.pronargs = 2;")
        if lang.strip() != "internal":
            print("db-apply: ✗ pg_catalog.current_setting(text,boolean) is "
                  f"no longer the builtin (language={lang!r}) — the anchor "
                  "resolves through it and every policy resolves through "
                  "the anchor")
            return 1
        expected = f"{ANCHOR_BODY} | {ANCHOR_CONFIG} | false"
        if " ".join(anchor.split()) != expected:
            print("db-apply: ✗ spine.current_tenant() has been redefined, "
                  "re-aimed, or made SECURITY DEFINER — every policy "
                  f"resolves through it:\n  {anchor!r}")
            return 1
        # SECURITY DEFINER anywhere in spine is a wholesale RLS bypass:
        # the function runs as its OWNER, and a superuser owner is not
        # subject to any policy. The fourth door landed a five-line
        # `spine.overflow_dashboard()` that returned every tenant's
        # queue and printed GREEN — EXECUTE is granted to PUBLIC by
        # default, so nothing else in this file even looked at it.
        # EVERY non-system schema, mirroring the policy filter above. The
        # first version of this said "SECURITY DEFINER anywhere is a
        # wholesale bypass" and then enforced it in exactly two schemas;
        # the fifth door moved the same attack into `public` and it
        # printed GREEN. A function is also not a relation, so step 12's
        # row-scan cannot see it either — the enumeration WAS the guard.
        definers = psql(
            "SELECT n.nspname || '.' || p.proname FROM pg_proc p"
            " JOIN pg_namespace n ON n.oid = p.pronamespace"
            " WHERE p.prosecdef"
            "   AND n.nspname NOT IN ('pg_catalog','information_schema')"
            "   AND n.nspname NOT LIKE 'pg\\_%';")
        if definers:
            print("db-apply: ✗ SECURITY DEFINER function(s) in a "
                  "tenant-scoped schema — these run as their owner and "
                  "bypass every policy:", definers.splitlines())
            return 1
        # EVERY schema, not the two we happened to think of. The fourth
        # door landed a `reporting.report_index` carrying
        # `USING (true)` and every check here passed, because they all
        # looked only where they were told. Inverting the filter costs
        # nothing and has no false positives: a table with NO policy
        # never appears in `pg_policies`, so this can only ever judge
        # policies that exist. The two halves are complementary — this
        # catches a wide-open policy on an EMPTY table, which no
        # row-probe can; the anti-witness at step 12 catches a leak
        # through a mechanism that has no policy at all, like a view.
        quals = psql(
            "SELECT schemaname || '.' || tablename, policyname, cmd,"
            " coalesce(qual, '<no USING clause>'),"
            " coalesce(with_check, qual, '<no rule at all>')"
            " FROM pg_policies"
            " WHERE schemaname NOT IN ('pg_catalog','information_schema')"
            "   AND schemaname NOT LIKE 'pg\\_%';")
        wrong, checked = [], 0
        for line in quals.splitlines():
            name, policy, cmd, qual, with_check = line.split("|")
            if name in GLOBALS:
                continue
            # the reviewed second policy, held to its OWN pinned predicate
            # rather than waved through: the exception is one name on one
            # table, and it is still an expression this file asserts. It is
            # counted OUTSIDE `checked` — it does not carry the tenant
            # predicate, so counting it there made the line below claim one
            # more tenant-isolating policy than exists.
            if (name, policy) == GLOBAL_EPISODE_POLICY:
                shape = (cmd, " ".join(qual.split()),
                         " ".join(with_check.split()))
                if shape != ("ALL", GLOBAL_EPISODE_QUAL,
                             GLOBAL_EPISODE_QUAL):
                    wrong.append(line)
                continue
            checked += 1
            if (policy != "tenant_isolation" or cmd != "ALL"
                    or " ".join(qual.split()) != TENANT_QUAL
                    or " ".join(with_check.split()) != TENANT_QUAL):
                wrong.append(line)
        if wrong:
            print("db-apply: ✗ a policy EXISTS but does not isolate by "
                  f"tenant on READ and WRITE (expected {TENANT_QUAL!r} for "
                  "both qual and with_check):", wrong)
            return 1
        print(f"• policies: the anchor is unredefined and all {checked} "
              "tenant-scoped policies carry the tenant predicate ITSELF "
              "on BOTH read and write — not merely a policy count — plus "
              f"the ONE reviewed second policy, "
              f"{GLOBAL_EPISODE_POLICY[1]}, held to its own pinned "
              f"{GLOBAL_EPISODE_QUAL!r} (a WRITE grant too: any campus "
              "may write a tenant-NULL episode)")

        # 4 · behavioral probes — AS A NON-SUPERUSER APP ROLE (a superuser
        # bypasses RLS entirely, so superuser RLS probes prove nothing; the
        # app role is the only honest witness — the first live run taught it).
        # **SINCE 0116 THE ROLE IS THE MIGRATION'S, NOT THIS PROBE'S.**
        # This line used to CREATE an ad-hoc spine_app; 0116 now mints the
        # real one (NOLOGIN NOSUPERUSER NOBYPASSRLS, granted its
        # capability surface in the migration itself), so the probe's act
        # here is exactly the Gate-A deployment act, rehearsed: grant it
        # LOGIN and a scratch password. The GRANTs that follow are now
        # re-grants over 0116's — harmless, and kept so this probe stays
        # self-sufficient about what it needs rather than trusting the
        # migration's list.
        psql("ALTER ROLE spine_app LOGIN PASSWORD 'app';"
             "GRANT USAGE ON SCHEMA spine TO spine_app;"
             # UPDATE included: domain transitions (a notice approving, a card
             # advancing) are UPDATEs — the INSERT-only surfaces stay sealed
             # by their ENABLE ALWAYS triggers, not by privilege absence
             # (belt = trigger, proven by the probes even for superuser).
             "GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA spine TO spine_app;")
        assert psql("SELECT count(*) FROM spine.tenants;", tenant=TENANT,
                    user="spine_app") == "1", "app role with context must see its row"
        assert psql("SELECT count(*) FROM spine.tenants;",
                    user="spine_app") == "0", "fail-closed broken for the app role"
        psql("INSERT INTO spine.tenants (tenant_id, slug, display_name) "
             "VALUES (gen_random_uuid(), 'evil', 'Evil U');",
             user="spine_app", expect_fail=True,
             named="row-level security policy")
        print("• behavior (spine_app, NOSUPERUSER): context sees 1 · no-context "
              "sees 0 · context-free INSERT refused")

        # 4b · THE CONSOLE READER — the re-witness L6 demands for 0015's
        # CREATE ROLE. That shape is flagged for exactly one reason: a
        # created role can carry SUPERUSER or BYPASSRLS, which no text
        # lint sees. So the live server is asked directly, and asked the
        # question that matters rather than a proxy for it.
        # BOTH console roles: the reader that runs the query and (from
        # 0017) the unprivileged owner the DEFINER view executes as. The
        # owner is the one that matters most — a definer view's entire
        # risk is a privileged owner, and RLS binds it only while it is
        # NOSUPERUSER/NOBYPASSRLS.
        for role in ("spine_console_reader", "spine_console_owner"):
            assert psql("SELECT rolsuper::text || ',' || rolbypassrls::text "
                        f"FROM pg_roles WHERE rolname = '{role}';"
                        ) == "false,false", \
                f"{role} carries SUPERUSER or BYPASSRLS — RLS does not bind " \
                "it and the console's tenancy is decorative"
        # THE READER IS SEALED OUT OF THE BASE TABLES ENTIRELY (0017).
        # Under 0015 it held column-level grants, and a door showed those
        # let it walk around the view's elevated-content CASE:
        # `SELECT content_text FROM spine.reports WHERE
        #  shield_level='elevated'` returned the content.
        for reach in ("SELECT reporter_ref FROM spine.reports",
                      "SELECT content_text FROM spine.reports",
                      "SELECT * FROM spine.reports",
                      "SELECT card_id FROM spine.cards"):
            psql(f"SET ROLE spine_console_reader; {reach};",
                 tenant=TENANT, expect_fail=True,
                 named="permission denied")
        # …and the discriminator, because "denied everything" is equally
        # true of a role that cannot do its job: the projection WORKS.
        psql("SET ROLE spine_console_reader;"
             "SELECT count(*) FROM console.queue;", tenant=TENANT)
        assert psql("SET ROLE spine_console_reader;"
                    "SELECT count(*) FROM console.queue;") == "0", \
            "the console queue is not fail-closed without a tenant context"
        print("• console roles (both NOSUPERUSER, NOBYPASSRLS): reader "
              "SEALED OUT of spine.reports/spine.cards on all four reach "
              "shapes · its own projection still readable · no-context "
              "queue empty")

        # 4c · THE EVIDENCE SURFACE — the re-witness L6 demands for 0028's
        # two grants. The run envelope holds a model's paraphrase of member
        # content, so widening the DEFINER onto `spine.ai_runs` is the
        # largest reach this console has taken.
        #
        # BOTH HALVES, because "denied" alone is equally true of a role
        # holding no grant at all — a one-sided probe would pass against a
        # surface that cannot work.
        for reach in ("SELECT output FROM spine.ai_runs",
                      "SELECT prompt_hash FROM spine.ai_runs",
                      "SELECT * FROM spine.ai_runs"):
            psql(f"SET ROLE spine_console_reader; {reach};",
                 tenant=TENANT, expect_fail=True,
                 named="permission denied")
        # `input_refs` is withheld from the OWNER ITSELF, so it is
        # unreachable through the view rather than merely unselected by
        # it. **ASKED OF THE PRIVILEGE SYSTEM, NOT OF A QUERY SHAPE.**
        # The first draft probed `SELECT input_refs FROM
        # console.card_evidence` and expected "permission denied" — but
        # the column is not IN the view, so the refusal was "column does
        # not exist", a pass for the wrong reason. This harness's own
        # EMPTY-WITNESS guard caught it, which is the guard working.
        assert psql("SELECT has_column_privilege('spine_console_owner',"
                    " 'spine.ai_runs', 'input_refs', 'SELECT')::text;"
                    ) == "false", \
            "the console OWNER can read `spine.ai_runs.input_refs` — it " \
            "can name a report the viewer may not see, and a definer that " \
            "holds it can project it at any time"
        psql("SET ROLE spine_console_reader;"
             "SELECT count(*) FROM console.card_evidence;", tenant=TENANT)
        assert psql("SET ROLE spine_console_reader;"
                    "SELECT count(*) FROM console.card_evidence;") == "0", \
            "the evidence surface is not fail-closed without a tenant context"
        # …and the shield's own fail-closed direction, live: a run whose
        # ancestry cannot be resolved must WITHHOLD, never render. Empty
        # ancestry is the reachable-by-omission case (`NOT NULL DEFAULT
        # '[]'`), so it is the one probed here.
        psql("INSERT INTO spine.cards (tenant_id, card_id) VALUES "
             f"('{TENANT}', '00000000-0000-4000-8000-0000000000e1');",
             tenant=TENANT)
        psql("INSERT INTO spine.ai_runs (tenant_id, card_id, step, model_id,"
             " model_version, prompt_hash, input_refs, output, source_refs)"
             f" VALUES ('{TENANT}', '00000000-0000-4000-8000-0000000000e1',"
             " 'u1', 'm', 'v', '\\x01', '[]', '{\"rationale\":\"r\"}', '[]');",
             tenant=TENANT)
        assert psql("SET ROLE spine_console_reader;"
                    "SELECT evidence_withheld::text || ',' ||"
                    " coalesce(claim::text, 'NULL') FROM console.card_evidence"
                    " WHERE card_id ="
                    " '00000000-0000-4000-8000-0000000000e1';",
                    tenant=TENANT) == "true,NULL", \
            "a run with NO recorded ancestry rendered its claim — the " \
            "shield fails OPEN on the one case reachable by plain omission"
        # 0124's SHREDDABLE HOME joins this section, because its GRANT is
        # the same class of reach: a DEFINER widened onto a table that
        # holds a model's paraphrase of member content. Both halves again.
        for reach in ("SELECT prose FROM spine.ai_prose",
                      "SELECT person_ref FROM spine.ai_prose",
                      "SELECT * FROM spine.ai_prose"):
            psql(f"SET ROLE spine_console_reader; {reach};",
                 tenant=TENANT, expect_fail=True,
                 named="permission denied")
        # `person_ref` (reporter identity) and `card_id` (a card the
        # viewer may not see) are withheld from the OWNER ITSELF, on
        # 0028's `input_refs` rule — unreachable through the view rather
        # than merely unselected by it. Asked of the privilege system.
        for column in ("person_ref", "card_id"):
            assert psql("SELECT has_column_privilege('spine_console_owner',"
                        f" 'spine.ai_prose', '{column}', 'SELECT')::text;"
                        ) == "false", \
                f"the console OWNER can read `spine.ai_prose.{column}` — a " \
                "definer that holds it can project it at any time"
        # …and the discriminator, or "denied" would be equally true of a
        # table nobody granted anything on, which would pass while making
        # the rationale surface impossible to build.
        assert psql("SELECT has_column_privilege('spine_console_owner',"
                    " 'spine.ai_prose', 'prose', 'SELECT')::text;"
                    ) == "true", \
            "the console OWNER cannot read `spine.ai_prose.prose` — the " \
            "view that gives an operator a step's rationale cannot work"
        print("• evidence surface (0028): reader DENIED spine.ai_runs on "
              "three reach shapes · `input_refs` denied to the OWNER "
              "itself (asked of has_column_privilege, not of a query "
              "shape) · its own projection readable · no-context empty · "
              "empty ancestry WITHHELD live (fail-closed)")
        print("• prose store (0124): reader DENIED spine.ai_prose on three "
              "reach shapes · `person_ref` and `card_id` denied to the "
              "OWNER itself · `prose` held by the OWNER, so the rationale "
              "surface can actually be built")

        # 4d · THE WORKER RESTRAINT — §5.4/Goal §11: cross-card
        # per-worker aggregation is a **missing capability, not a
        # setting**. 0048 tried to prove this with a GRANT and a door
        # refused it: the view it shipped carried `assigned_by`, a NAMED
        # HUMAN, tenant-wide. 0049 withdrew both and moved §5.4's
        # assignment onto 0007's `spine.assignment_states`, which no
        # deployment role holds any column of and no view projects.
        #
        # ASKED OF THE PRIVILEGE SYSTEM over EVERY non-superuser role,
        # not of a query shape — and `pg_read_all_data` is NOT filtered
        # out: it genuinely holds these columns (no schema can deny a
        # predefined role table-level SELECT), so it is named, and the
        # law it leaves is a DEPLOYMENT law — never grant it to a campus
        # login. A witness that hid it behind a name pattern is what the
        # door found.
        exposed = psql(
            "SELECT coalesce(string_agg(r.rolname || '.' || a.attname,"
            " ' '), '-') FROM pg_roles r, pg_attribute a"
            " WHERE a.attrelid = 'spine.assignment_states'::regclass"
            "   AND a.attname IN ('assignee_ref', 'assigned_by')"
            "   AND NOT r.rolsuper"
            "   AND r.rolname NOT IN ('pg_read_all_data','pg_write_all_data',"
            "                          'spine_app')"
            "   AND has_column_privilege(r.rolname,"
            "         'spine.assignment_states', a.attname, 'SELECT');")
        assert exposed == "-", \
            f"a deployment role reads a restrained assignment column: " \
            f"{exposed} — the seat and the named human are per-card " \
            f"facts, never cross-card roll-ups"
        # `spine_app` is excluded BY NAME and that needs its own proof,
        # because excluding roles by name is exactly what the door
        # indicted. It is this harness's RLS PROBE FIXTURE, created ~140
        # lines above with `GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN
        # SCHEMA spine` so RLS can be measured behaviourally — not a
        # deployment role definition. THE ANCHOR THAT PROVES THE
        # EXCLUSION IS ABOUT THE FIXTURE'S BREADTH AND NOT ABOUT THE
        # ASSIGNMENT: it holds `spine.reports.reporter_ref`, the most
        # shielded column in the system, on the same blanket grant. If
        # that grant is ever narrowed, this assert fails and the
        # exclusion above must be re-argued rather than inherited.
        assert psql("SELECT has_column_privilege('spine_app',"
                    " 'spine.reports', 'reporter_ref', 'SELECT')::text;"
                    ) == "true", \
            "spine_app no longer holds reporter_ref — it is no longer a " \
            "blanket probe fixture, so excluding it from the worker " \
            "restraint sweep is no longer justified by its breadth"
        # THE ANCHOR: the same query must FIND the roles it is meant to
        # find, or "-" is equally true of a broken query. Asked without
        # the restraint filter, the reader's own projections show up.
        assert psql(
            "SELECT count(*) > 0 FROM pg_roles r, pg_attribute a"
            " WHERE a.attrelid = 'console.queue'::regclass AND a.attnum > 0"
            "   AND NOT r.rolsuper AND has_column_privilege(r.rolname,"
            "         'console.queue', a.attname, 'SELECT');") == "t", \
            "the privilege sweep finds nothing anywhere, so its silence " \
            "about the assignment proves nothing"
        print("• worker restraint (0048/0049): NO deployment role holds "
              "`assignment_states.assignee_ref` or `.assigned_by` — asked "
              "of has_column_privilege over every non-superuser role, "
              "with pg_read_all_data and the spine_app probe fixture "
              "NAMED rather than filtered, each with a live anchor; "
              "sweep anchored against console.queue")

        # 4b-queue · 0038's existence-scoping, THREE-SIDED on real rows.
        # W6-3: an elevated card's EXISTENCE is withheld from a reader
        # claiming a seat in its recorded implicated chain. Each psql()
        # here is its own process and therefore its own SESSION — so the
        # no-claim probe is the GENUINE never-set case (`current_setting`
        # returns NULL, not the empty string a shared session degrades
        # to), which is exactly the COALESCE fail-direction the suite
        # could only witness from a fresh connection.
        E2 = "00000000-0000-4000-8000-0000000000e2"
        psql(f"INSERT INTO spine.cards (tenant_id, card_id) VALUES "
             f"('{TENANT}', '{E2}');", tenant=TENANT)
        psql("INSERT INTO spine.reports (tenant_id, card_id, "
             "source_channel, verification_tier, shield_level, "
             "content_text, provenance, intake_priority) VALUES "
             f"('{TENANT}', '{E2}', 'member_web', 'unverified', "
             "'elevated', 'a matter under shield', '{}', 'normal');",
             tenant=TENANT)
        psql(f"UPDATE spine.cards SET implicated_refs = "
             f"ARRAY['seat-facilities-lead'] WHERE card_id = '{E2}';",
             tenant=TENANT)
        assert psql("SET ROLE spine_console_reader;"
                    "SET app.reader_seat = 'seat-facilities-lead';"
                    f"SELECT count(*) FROM console.queue WHERE card_id = "
                    f"'{E2}';", tenant=TENANT) == "0",             "the IMPLICATED seat can see the elevated card EXISTS — the "             "retaliation window W6-3 names is open on the live view"
        assert psql("SET ROLE spine_console_reader;"
                    "SET app.reader_seat = 'seat-grounds-night';"
                    "SELECT content_withheld::text || ',' || "
                    "coalesce(content_text, 'NULL') FROM console.queue "
                    f"WHERE card_id = '{E2}';", tenant=TENANT)             == "true,NULL",             "a bystander seat lost the row (aging harm) or saw shielded "             "content through it (the worse harm)"
        assert psql("SET ROLE spine_console_reader;"
                    f"SELECT count(*) FROM console.queue WHERE card_id = "
                    f"'{E2}';", tenant=TENANT) == "1",             "with NO seat context the elevated card vanished for "             "everyone — the predicate's NULL poisoned the WHERE and the "             "aging harm 0015 refused is back"
        # **THE FIXTURE IS WITHDRAWN, and the reason is another
        # probe's vacuity belt.** The two-tenant isolation census later
        # in this file counts `spine.reports` WHOLE and asserts exactly
        # the two rows it inserts itself — "both must really exist,
        # otherwise 'sees 1' is an empty witness a failed INSERT would
        # satisfy just as well." Leaving this elevated report in place
        # turned that 2 into a 3 and the census red — the guard doing
        # its job against MY fixture. Withdrawing mine keeps both
        # witnesses meaning what they say; widening the census to
        # absorb foreign rows would have dulled its point.
        psql(f"DELETE FROM spine.reports WHERE card_id = '{E2}';",
             tenant=TENANT)
        psql(f"DELETE FROM spine.cards WHERE card_id = '{E2}';",
             tenant=TENANT)
        print("• queue existence-scoping (0038): implicated seat SILENT "
              "on real rows · bystander sees the SHIELDED shape · "
              "fresh-session no-claim sees the row (the COALESCE's NULL "
              "path, live) · fixture withdrawn behind itself")

        # 5 · the sealed store's teeth — INSERT as the app role (RLS-real);
        # UPDATE/DELETE as postgres (superuser bypasses RLS and privilege but
        # NOT the trigger — which is exactly the belt the trigger is).
        psql("INSERT INTO spine.events (tenant_id, seq, card_id, literal, actor_type,"
             " actor_ref, payload, canonical_bytes, row_hash) VALUES"
             f" ('{TENANT}', 1, gen_random_uuid(), 'report.received', 'system_job',"
             " 'harness', '{}', '\\x00', '\\x00');", tenant=TENANT, user="spine_app")
        psql("UPDATE spine.events SET actor_ref='tamper';", expect_fail=True,
             named="INSERT-only")
        psql("DELETE FROM spine.events;", expect_fail=True, named="INSERT-only")
        # F-2's replica-mode bypass, probed shut (trigger is ENABLE ALWAYS):
        psql("SET session_replication_role=replica;"
             "UPDATE spine.events SET actor_ref='tamper';", expect_fail=True,
             named="INSERT-only")
        # F-1's honest FK witness: the unknown literal carries a card_id, so
        # card_scope passes and the FK is the ONLY refusal path (the first
        # probe design let the CHECK answer for the FK — an empty witness).
        psql("INSERT INTO spine.events (tenant_id, seq, card_id, literal, actor_type,"
             " actor_ref, payload, canonical_bytes, row_hash) VALUES"
             f" ('{TENANT}', 2, gen_random_uuid(), 'made.up_literal', 'system_job',"
             " 'harness', '{}', '\\x00', '\\x00');", tenant=TENANT,
             user="spine_app", expect_fail=True, named="events_literal_fkey")
        psql("INSERT INTO spine.events (tenant_id, seq, literal, actor_type,"
             " actor_ref, payload, canonical_bytes, row_hash) VALUES"
             f" ('{TENANT}', 3, 'report.received', 'system_job',"
             " 'harness', '{}', '\\x00', '\\x00');", tenant=TENANT,
             user="spine_app", expect_fail=True, named="card_scope")
        print("• sealed store: app-role INSERT lands · UPDATE raised · DELETE "
              "raised · replica-mode UPDATE still raised (ENABLE ALWAYS) · "
              "unknown literal (with card) FK-refused BY NAME · card-scoped "
              "literal without card CHECK-refused BY NAME")

        # 6 · the tuple's row-local invariants (0003) — each refusal BY NAME,
        # plus the F-3 scope law both directions.
        psql("INSERT INTO spine.cards (tenant_id, base) VALUES"
             f" ('{TENANT}', 'resolved');", tenant=TENANT, user="spine_app",
             expect_fail=True, named="resolved_requires_verified")
        psql("INSERT INTO spine.cards (tenant_id, prior_terminal) VALUES"
             f" ('{TENANT}', 'resolved');", tenant=TENANT, user="spine_app",
             expect_fail=True, named="prior_terminal_discipline")
        card = psql("INSERT INTO spine.cards (tenant_id) VALUES"
                    f" ('{TENANT}') RETURNING card_id;", tenant=TENANT,
                    user="spine_app")
        assert card, "valid card insert must land"
        # AFTER the card exists (an INSERT…SELECT over zero rows succeeds
        # vacuously — the empty-witness class again, caught by this harness's
        # own refusal semantics on first run):
        psql("INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status)"
             f" VALUES ('{TENANT}', '{card}', 0, 'discharged');",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="discharge_is_sealed")
        psql("INSERT INTO spine.events (tenant_id, seq, literal, actor_type,"
             " actor_ref, payload, canonical_bytes, row_hash) VALUES"
             f" ('{TENANT}', 4, 'degrade.entered', 'system_job',"
             " 'harness', '{}', '\\x00', '\\x00');", tenant=TENANT,
             user="spine_app", expect_fail=True, named="card_scope")
        psql("INSERT INTO spine.events (tenant_id, seq, literal, actor_type,"
             " actor_ref, payload, canonical_bytes, row_hash) VALUES"
             f" ('{TENANT}', 5, 'degrade.entered', 'system_job',"
             ' \'harness\', \'{"scope": "tenant"}\', \'\\x00\', \'\\x00\');',
             tenant=TENANT, user="spine_app")
        psql("INSERT INTO spine.events (tenant_id, seq, literal, actor_type,"
             " actor_ref, payload, canonical_bytes, row_hash) VALUES"
             f" ('{TENANT}', 6, 'access.export_generated', 'system_job',"
             ' \'harness\', \'{"scope": "x"}\', \'\\x00\', \'\\x00\');',
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="card_scope")
        print("• tuple (0003): bad combos refused BY NAME (resolved-without-"
              "verified · prior-without-reopened · unsealed discharge) · valid "
              "card lands · card-less degrade WITHOUT scope refused · WITH "
              "scope lands · card-tied access literal card-less refused (F-3)")

        # 7 · slice-4 witnesses (G5S3-4) + the intake surface + the cures.
        psql("INSERT INTO spine.cards (tenant_id, base, resolve, protect, overlay)"
             f" VALUES ('{TENANT}', 'resolved', 'verified_resolved',"
             " 'protect_complete', 'engaged');", tenant=TENANT, user="spine_app",
             expect_fail=True, named="overlay_blocks_terminals")
        psql("INSERT INTO spine.cards (tenant_id, base, resolve, protect)"
             f" VALUES ('{TENANT}', 'closed_unverified', 'verified_resolved',"
             " 'protect_complete');", tenant=TENANT, user="spine_app",
             expect_fail=True, named="closed_unverified_honest")
        psql("INSERT INTO spine.events (tenant_id, seq, card_id, literal,"
             " actor_type, actor_ref, payload, canonical_bytes, row_hash) VALUES"
             f" ('{TENANT}', 7, '{card}', 'degrade.entered', 'system_job',"
             ' \'harness\', \'{"scope": "x"}\', \'\\x00\', \'\\x00\');',
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="card_scope")
        psql("INSERT INTO spine.events (tenant_id, seq, literal, actor_type,"
             " actor_ref, payload, canonical_bytes, row_hash) VALUES"
             f" ('{TENANT}', 8, 'appeal.opened', 'system_job',"
             " 'harness', '{}', '\\x00', '\\x00');", tenant=TENANT,
             user="spine_app", expect_fail=True, named="card_scope")
        psql("INSERT INTO spine.events (tenant_id, seq, literal, actor_type,"
             " actor_ref, payload, canonical_bytes, row_hash) VALUES"
             f" ('{TENANT}', 9, 'appeal.opened', 'system_job',"
             ' \'harness\', \'{"scope": "appeal"}\', \'\\x00\', \'\\x00\');',
             tenant=TENANT, user="spine_app")
        psql("INSERT INTO spine.audiences (tenant_id, card_id, audience_idx)"
             f" VALUES ('{TENANT}', gen_random_uuid(), 0);", tenant=TENANT,
             user="spine_app", expect_fail=True,
             named="audiences_tenant_card_fkey")
        psql("INSERT INTO spine.audiences (tenant_id, card_id, audience_idx)"
             f" VALUES ('{TENANT}', '{card}', 0);", tenant=TENANT,
             user="spine_app")
        psql("INSERT INTO spine.notices (tenant_id, card_id, audience_idx,"
             " state, owner_ref) VALUES"
             f" ('{TENANT}', '{card}', 0, 'notice_active', 'op-1');",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="approval_before_flight")
        psql("INSERT INTO spine.notices (tenant_id, card_id, audience_idx,"
             f" owner_ref) VALUES ('{TENANT}', '{card}', 0, 'op-1');",
             tenant=TENANT, user="spine_app")
        psql("INSERT INTO spine.reports (tenant_id, card_id, source_channel,"
             " verification_tier, content_text, provenance, intake_priority)"
             f" VALUES ('{TENANT}', '{card}', 'member_web',"
             " 'authenticated_member',"
             " 'The east elevator in Harrow Hall is not moving.', '{}',"
             " 'normal');",
             tenant=TENANT, user="spine_app")
        psql("INSERT INTO spine.appeals (tenant_id, opened_by, concerns) VALUES"
             f" ('{TENANT}', 'member-fictional-1',"
             ' \'{"uncovered_claim": {"description": "no notice received"}}\');',
             tenant=TENANT, user="spine_app")
        psql("INSERT INTO spine.appeals (tenant_id, opened_by, concerns, state)"
             f" VALUES ('{TENANT}', 'member-fictional-2', '{{}}', 'answered');",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="answered_is_sealed")
        # 0112 — the OTHER removal routes (E5.3 floor 3, second half): until
        # that migration, ONLY the hollow seal above was refused; the DELETE
        # went through with no guard at all (D-121's measured finding), and
        # `test_appeal_permanence.py` proved an UPDATE answered→'opened' with
        # the answer nulled SATISFIED the CHECK. Both refuse BY NAME now.
        # as postgres, NOT spine_app (a door measured the app role holds no
        # DELETE grant anywhere, so the ACL would refuse BEFORE the trigger
        # and `named=` could never match — the house template at the sealed
        # store's DELETE probe above does the same). The trigger is the only
        # possible refuser on this path.
        psql("DELETE FROM spine.appeals WHERE opened_by ="
             " 'member-fictional-1';",
             tenant=TENANT, expect_fail=True,
             named="an_appeal_is_not_removed")
        # slice-4 door F-1: the coherence-in-the-key law on the report edge —
        # a media row pointing at a report outside the tenant-coherent key
        # refuses by the composite FK's name.
        psql("INSERT INTO spine.report_media (tenant_id, report_id, content_ref,"
             f" commitment) VALUES ('{TENANT}', gen_random_uuid(), 'ref-x',"
             " '\\x00');", tenant=TENANT, user="spine_app", expect_fail=True,
             named="report_media_tenant_report_fkey")
        print("• slice 4: I2 + I4 refused BY NAME · carded system literal "
              "refused · appeal event legs (scope law) both directions · "
              "composite audience FK refused BY NAME · approval_before_flight "
              "refused BY NAME · draft notice, report, un-anchored appeal all "
              "land · unsealed answer refused BY NAME")

        # 8 · the release contracts (0005) — the CROSS-ARTIFACT SCHEMA
        # ASSERTION (MERGED_DRAFTS: a taxonomy member is not buildable until
        # its verification row exists in the same ratified release) + seed
        # census + unknown-is-non-routing.
        assert psql("SELECT count(*) FROM spine.taxonomy_leaves"
                    " WHERE routing;") == "36"
        assert psql("SELECT count(*) FROM spine.taxonomy_leaves"
                    " WHERE leaf='unknown' AND NOT routing;") == "1"
        assert psql("SELECT count(*) FROM spine.taxonomy_leaves l"
                    " LEFT JOIN spine.verification_map v"
                    " ON v.release_id=l.release_id AND v.leaf=l.leaf"
                    " WHERE l.routing AND v.leaf IS NULL;") == "0", \
            "cross-artifact: a routing leaf without a verification row"
        assert psql("SELECT count(*) FROM spine.verification_map v"
                    " LEFT JOIN spine.taxonomy_leaves l"
                    " ON l.release_id=v.release_id AND l.leaf=v.leaf"
                    " WHERE l.leaf IS NULL;") == "0", \
            "cross-artifact: a verification row without its leaf"
        counts = psql("SELECT default_class, count(*) FROM spine.verification_map"
                      " GROUP BY 1 ORDER BY 1;")
        assert counts == ("affected_sample|18\noperator_attestation|6\n"
                          "reporter_ride_back|12"), counts
        assert psql("SELECT count(*) FROM spine.ontology_types"
                    " WHERE kind='entity';") == "24"
        assert psql("SELECT count(*) FROM spine.ontology_types"
                    " WHERE kind='edge';") == "24"
        assert psql("SELECT count(*) FROM spine.taxonomy_vocab"
                    " WHERE kind='condition';") == "11"
        assert psql("SELECT count(*) FROM spine.taxonomy_vocab"
                    " WHERE kind='facet';") == "12"
        assert psql("SELECT count(*) FROM spine.taxonomy_vocab"
                    " WHERE kind='impact';") == "12"
        assert psql("SELECT count(*) FROM spine.verification_params"
                    " WHERE kind='reason';") == "6"
        # F1's direction law + F4's immutability, probed:
        assert psql("SELECT meta->>'expands' FROM spine.ontology_types"
                    " WHERE kind='edge' AND name='serves';") == "fwd"
        psql("UPDATE spine.taxonomy_leaves SET routing=false"
             " WHERE leaf='access.entrance';", expect_fail=True,
             named="INSERT-only")
        print("• releases (0005): 36 routing leaves + non-routing unknown · "
              "cross-artifact assertion holds BOTH directions · 12/18/6 "
              "verification defaults · 24 entities · 24 edges · 11 conditions "
              "· 6 attestation reasons — the ratified contracts are data")

        # 9 · slice 6: the approval machinery + projections, plus the docketed
        # permanent witnesses — TWO-TENANT cross-attach in the gate (O-1) and
        # the release tables' replica-mode immutability (slice-5 residue a).
        T2 = "00000000-0000-4000-8000-000000000002"
        psql(f"INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic)"
             f" VALUES ('{T2}', 'ridge-annex', 'Ridge Annex College (synthetic)', true);")
        t2card = psql(f"INSERT INTO spine.cards (tenant_id) VALUES ('{T2}')"
                      " RETURNING card_id;", tenant=T2)
        psql("INSERT INTO spine.audiences (tenant_id, card_id, audience_idx)"
             f" VALUES ('{TENANT}', '{t2card}', 1);", tenant=TENANT,
             user="spine_app", expect_fail=True,
             named="audiences_tenant_card_fkey")
        psql("SET session_replication_role=replica;"
             "UPDATE spine.taxonomy_leaves SET routing=false"
             " WHERE leaf='access.route';", expect_fail=True,
             named="INSERT-only")
        approval = psql(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref,"
            " reason, rendering_hash, artifact) VALUES"
            f" ('{TENANT}', '{card}', 'named-human-op-1', 'audience verified',"
            " '\\x01', '{\"count\": 1, \"sample_refs\": []}') RETURNING approval_id;",
            tenant=TENANT, user="spine_app")
        psql(f"UPDATE spine.notices SET state='approved', approval_id='{approval}'"
             f" WHERE card_id='{card}' AND state='draft';",
             tenant=TENANT, user="spine_app")
        psql("INSERT INTO spine.approval_tokens (tenant_id, approval_id, kind,"
             f" digest) VALUES ('{TENANT}', '{approval}', 'addition_policy',"
             " '\\x02');", tenant=TENANT, user="spine_app", expect_fail=True,
             named="policy_shape")
        notice = psql(f"SELECT notice_id FROM spine.notices"
                      f" WHERE approval_id='{approval}';",
                      tenant=TENANT, user="spine_app")
        psql("INSERT INTO spine.delivery_projections (tenant_id, notice_id,"
             f" recipient_ref, channel, state) VALUES ('{TENANT}', '{notice}',"
             " 'member-fictional-3', 'email', 'confirmed_read');",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="delivery_honesty_ceiling")
        psql("INSERT INTO spine.delivery_projections (tenant_id, notice_id,"
             f" recipient_ref, channel, state) VALUES ('{TENANT}', '{notice}',"
             " 'member-fictional-3', 'in_app', 'confirmed_read');",
             tenant=TENANT, user="spine_app")
        # 0070 widened the state list (queued/sending/carrier_delivered) —
        # the L6 entry's demanded re-witness: the list is still CLOSED (a
        # state outside it refuses BY THE CONSTRAINT'S OWN NAME), and the
        # ceiling probe above keeps proving confirmed_read unreachable
        # for sms/email. (The `named=` here is the CHECK's real name —
        # the harness's empty-witness guard caught the first attempt
        # naming a law that does not exist, which is the guard working.)
        psql("INSERT INTO spine.delivery_projections (tenant_id, notice_id,"
             f" recipient_ref, channel, state) VALUES ('{TENANT}', '{notice}',"
             " 'member-fictional-3', 'sms', 'teleported');",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="delivery_projections_state_check")
        # 0071's L6 re-witness: the replaced guard body must REFUSE the
        # two rewrites its predecessor allowed (it compared `state`
        # alone), and the contacts guard must refuse a resurrection.
        # Each names the law it proves — an empty witness would be a
        # refusal from something else entirely.
        # (0071's law, spoken by 0072's replaced body — the harness sees
        # the FINAL schema, so a probe must name the sentence that
        # actually refuses today, not the one that refused when the law
        # was written.)
        psql("UPDATE spine.delivery_projections SET endpoint = '+15550199'"
             f" WHERE tenant_id = '{TENANT}' AND channel = 'in_app';",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="all history, not fields")
        psql("UPDATE spine.delivery_projections SET receipt_ref = 'SM-a'"
             f" WHERE tenant_id = '{TENANT}' AND channel = 'in_app';",
             tenant=TENANT, user="spine_app")
        psql("UPDATE spine.delivery_projections SET receipt_ref = 'SM-b'"
             f" WHERE tenant_id = '{TENANT}' AND channel = 'in_app';",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="fills once and never moves")
        # 0072's re-witness: the ceiling's two-step bypass dies at step
        # ONE — `channel` is history, so an sms row can never become an
        # in_app row and then claim a read it never had.
        #
        # **THE FIRST VERSION OF THIS PROBE WALKED THE WRONG STEP, ON A
        # ROW A SECOND LAW ALSO REFUSED** (in_app→sms on the harness's
        # only in_app row, which sits at `confirmed_read` where the
        # ceiling CHECK refuses the change too): it passed for the right
        # reason — a BEFORE trigger fires ahead of constraint checks —
        # but a probe shadowed by another law proves the wrong thing.
        # So it now runs the BYPASS'S OWN direction (sms→in_app) on a
        # `dispatched` row, where the ceiling has nothing to say and only
        # the freeze can refuse.
        psql("INSERT INTO spine.delivery_projections (tenant_id, notice_id,"
             f" recipient_ref, channel, state) VALUES ('{TENANT}',"
             f" '{notice}', 'member-fictional-4', 'sms', 'dispatched');",
             tenant=TENANT, user="spine_app")
        psql("UPDATE spine.delivery_projections SET channel = 'in_app'"
             f" WHERE tenant_id = '{TENANT}'"
             " AND recipient_ref = 'member-fictional-4';",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="all history, not fields")
        # 0073's re-witness — THE INVERSION, proven the only way it can be:
        # on a column that DID NOT EXIST when any enumeration was written.
        # 0072's comment claimed the freeze inverted; its code listed the
        # seven frozen columns by name, so `page_token` would have been
        # freely rewritable the day it landed — and a rewritable capability
        # token is a page whose address can be reassigned to another
        # person's notice. 0073 compares the whole row in jsonb, so this
        # refusal is structural: every column added after today is frozen
        # until someone widens the mutable list in a migration a reviewer
        # reads. (Not shadowed: the unique index only speaks on collision,
        # and gen_random_uuid() does not collide.)
        psql("UPDATE spine.delivery_projections SET"
             " page_token = gen_random_uuid()"
             f" WHERE tenant_id = '{TENANT}'"
             " AND recipient_ref = 'member-fictional-4';",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="all history, not fields")
        # The fetch record's own two laws, each with its lawful move proven
        # first so the refusal cannot be mistaken for a column that simply
        # never accepts a write. (0074 renamed both columns off the word
        # "open" — a handset prefetch fetches with no human present, so
        # `opened` was a claim the record cannot support. The refusals'
        # cited words are unchanged, which is why these probes still name
        # them.)
        psql("UPDATE spine.delivery_projections SET first_fetched_at = now()"
             f" WHERE tenant_id = '{TENANT}'"
             " AND recipient_ref = 'member-fictional-4';",
             tenant=TENANT, user="spine_app")
        psql("UPDATE spine.delivery_projections SET"
             " first_fetched_at = '2026-01-01T00:00:00Z'"
             f" WHERE tenant_id = '{TENANT}'"
             " AND recipient_ref = 'member-fictional-4';",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="never re-dated")
        psql("UPDATE spine.delivery_projections SET fetch_count = 5"
             f" WHERE tenant_id = '{TENANT}'"
             " AND recipient_ref = 'member-fictional-4';",
             tenant=TENANT, user="spine_app")
        psql("UPDATE spine.delivery_projections SET fetch_count = 1"
             f" WHERE tenant_id = '{TENANT}'"
             " AND recipient_ref = 'member-fictional-4';",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="counted forward only")
        # 0075's OTHER re-witness — the policy allowlist it widened.
        # `send_policy_value_is_typed` (0068) refused this migration's own
        # seed rows, correctly, because it pairs every policy_key with the
        # SHAPE of its value and neither new key was typed. Widening it is
        # the declared L6 act; these probes prove the WIDER constraint is
        # still a constraint, on the two arms that did not exist before.
        # A malformed window and a malformed clock must both die — a
        # policy row is a number the send worker obeys, and an untyped one
        # is a number nobody checked.
        psql("INSERT INTO spine.send_policy (policy_key, value, ratified_by,"
             " ratified_at) VALUES ('fallback_cascade_window',"
             " '{\"minutes\": \"soon\"}', 'probe', '2026-08-07');",
             user="postgres", expect_fail=True,
             named="send_policy_value_is_typed")
        psql("INSERT INTO spine.send_policy (policy_key, value, ratified_by,"
             " ratified_at) VALUES ('quiet_hours',"
             " '{\"start\": \"9pm\", \"end\": \"08:00\"}', 'probe',"
             " '2026-08-07');",
             user="postgres", expect_fail=True,
             named="send_policy_value_is_typed")
        # and the KEY-PRESENCE half, which is the one 0068 learned the
        # hard way: a typo'd key leaves the type test NULL, and a NULL
        # CHECK ADMITS the row.
        psql("INSERT INTO spine.send_policy (policy_key, value, ratified_by,"
             " ratified_at) VALUES ('quiet_hours',"
             " '{\"strat\": \"21:00\", \"end\": \"08:00\"}', 'probe',"
             " '2026-08-07');",
             user="postgres", expect_fail=True,
             named="send_policy_value_is_typed")
        # 0076's re-witness — the widened allowlist is still a constraint
        # on its NEW arm (Q-28's policy row), in both failure shapes.
        psql("INSERT INTO spine.send_policy (policy_key, value, ratified_by,"
             " ratified_at) VALUES ('page_fetch_suppression',"
             " '{\"seconds\": \"soon\"}', 'probe', '2026-08-07');",
             user="postgres", expect_fail=True,
             named="send_policy_value_is_typed")
        psql("INSERT INTO spine.send_policy (policy_key, value, ratified_by,"
             " ratified_at) VALUES ('page_fetch_suppression',"
             " '{\"second\": 10}', 'probe', '2026-08-07');",
             user="postgres", expect_fail=True,
             named="send_policy_value_is_typed")
        # and the RULINGS are rows, not comments: the ratified windows and
        # the suppression seed carry the founder's own ratified_by. A
        # ratification that only lived in prose would be the
        # comment-as-false-specification class all over again.
        assert psql(
            "SELECT count(*) FROM spine.send_policy WHERE policy_key IN"
            " ('fallback_cascade_window','quiet_hours',"
            "'page_fetch_suppression') AND ratified_by LIKE 'founder%';",
            user="postgres") == "3", \
            "the 2026-08-07 rulings are not rows: expected all three " \
            "policy keys ratified_by the founder"
        # ...and the VALUES are pinned, not just the authority: the door's
        # P2-7 showed every test overrides these numbers, so editing a
        # seed left the gate green while the founder's ratified numbers
        # silently changed. What he ratified is 15 / 22:00-07:00 (card 7 re-affirmed) / 10.
        assert psql(
            "SELECT value->>'minutes' FROM spine.send_policy WHERE "
            "policy_key = 'fallback_cascade_window';",
            user="postgres") == "15", "the ratified cascade window moved"
        assert psql(
            "SELECT (value->>'start') || '-' || (value->>'end') FROM "
            "spine.send_policy WHERE policy_key = 'quiet_hours';",
            user="postgres") == "22:00-07:00", \
            "the ratified quiet window moved"
        assert psql(
            "SELECT value->>'seconds' FROM spine.send_policy WHERE "
            "policy_key = 'page_fetch_suppression';",
            user="postgres") == "10", "the ratified prefetch window moved"
        # 0080's re-witness — the widened allowlist is still a constraint
        # on ITS new arm (the spend ceiling, slate I), across all three
        # failure shapes the arm guards: a mistyped amount, a mis-keyed
        # amount (the NULL-CHECK-admits trap 0068 learned), and a NEGATIVE
        # amount — because a ceiling the send worker will price real
        # tokens against must be a non-negative number nobody skipped.
        psql("INSERT INTO spine.send_policy (policy_key, value, ratified_by,"
             " ratified_at) VALUES ('ai_spend_ceiling',"
             " '{\"usd_month\": \"lots\", \"usd_per_mtok_in\": 3.0,"
             " \"usd_per_mtok_out\": 15.0}', 'probe', '2026-08-08');",
             user="postgres", expect_fail=True,
             named="send_policy_value_is_typed")
        psql("INSERT INTO spine.send_policy (policy_key, value, ratified_by,"
             " ratified_at) VALUES ('ai_spend_ceiling',"
             " '{\"usd_moth\": 200, \"usd_per_mtok_in\": 3.0,"
             " \"usd_per_mtok_out\": 15.0}', 'probe', '2026-08-08');",
             user="postgres", expect_fail=True,
             named="send_policy_value_is_typed")
        psql("INSERT INTO spine.send_policy (policy_key, value, ratified_by,"
             " ratified_at) VALUES ('ai_spend_ceiling',"
             " '{\"usd_month\": -1, \"usd_per_mtok_in\": 3.0,"
             " \"usd_per_mtok_out\": 15.0}', 'probe', '2026-08-08');",
             user="postgres", expect_fail=True,
             named="send_policy_value_is_typed")
        # the >= 0 pin is on ALL THREE amounts, so it is witnessed on all
        # three, not just usd_month (a door's P3: a guard asserted in SQL
        # but never exercised by a probe is a claim, not a proof).
        psql("INSERT INTO spine.send_policy (policy_key, value, ratified_by,"
             " ratified_at) VALUES ('ai_spend_ceiling',"
             " '{\"usd_month\": 200, \"usd_per_mtok_in\": -1,"
             " \"usd_per_mtok_out\": 15.0}', 'probe', '2026-08-08');",
             user="postgres", expect_fail=True,
             named="send_policy_value_is_typed")
        psql("INSERT INTO spine.send_policy (policy_key, value, ratified_by,"
             " ratified_at) VALUES ('ai_spend_ceiling',"
             " '{\"usd_month\": 200, \"usd_per_mtok_in\": 3.0,"
             " \"usd_per_mtok_out\": -1}', 'probe', '2026-08-08');",
             user="postgres", expect_fail=True,
             named="send_policy_value_is_typed")
        # ...and the ceiling's VALUES are pinned, not just its shape: the
        # $200/mo AND the two rates are ALL seeds awaiting the founder
        # (slate I) — all three pinned so NO edit to a seed slips past
        # green while a number the send worker will obey silently moves
        # (the P2-7 lesson, applied the moment the arm was born).
        assert psql(
            "SELECT (value->>'usd_month') || '/' || (value->>'usd_per_mtok_in')"
            " || '/' || (value->>'usd_per_mtok_out') FROM spine.send_policy"
            " WHERE policy_key = 'ai_spend_ceiling';",
            user="postgres") == "200/3.0/15.0", \
            "the spend ceiling or its seeded rate basis moved"
        # ...and the AUTHORSHIP is HONEST: this row is a SEED awaiting the
        # founder, NOT a ruling he has made. A door REFUSED the first cut
        # for recording `ratified_by = 'founder RULED…'` on a ceiling the
        # WIRE_GATE checklist still asks him to confirm — the machine must
        # not record a human's endorsement he has not given, least of all
        # on its own spend limit. So the row must READ as a seed and must
        # NOT answer the founder-ratification audit (the `LIKE 'founder%'`
        # pattern this harness itself trusts, a few lines below for the
        # 08-07 rulings). This assertion fails RED against that first cut.
        assert psql(
            "SELECT ratified_by LIKE 'founder%' FROM spine.send_policy WHERE"
            " policy_key = 'ai_spend_ceiling';",
            user="postgres") == "t", \
            "ai_spend_ceiling must NOW answer the founder audit (card 7 ratified)"
        assert psql(
            "SELECT value->>'cap' FROM spine.send_policy WHERE "
            "policy_key = 'blast_radius_cap';",
            user="postgres") == "150", \
            "the ratified blast-radius cap moved (founder, 2026-08-06)"
        # 0091's re-witness — the RESTORE-REACH SLATE (founder ruling 4,
        # 2026-08-11). Same declared act as 0075/0076/0080's, four keys
        # further, so the same two failure shapes are probed on the new
        # arms: a mistyped value and a MIS-KEYED one (0068's NULL-CHECK-
        # admits trap, which is how `{"forzen": true}` once slipped).
        psql("INSERT INTO spine.send_policy (policy_key, value, ratified_by,"
             " ratified_at) VALUES ('channel_timeout_sms',"
             " '{\"minutes\": \"half an hour\"}', 'probe', '2026-08-11');",
             user="postgres", expect_fail=True,
             named="send_policy_value_is_typed")
        psql("INSERT INTO spine.send_policy (policy_key, value, ratified_by,"
             " ratified_at) VALUES ('channel_timeout_email',"
             " '{\"minute\": 60}', 'probe', '2026-08-11');",
             user="postgres", expect_fail=True,
             named="send_policy_value_is_typed")
        # ...and the `> 0` pin, which is NOT the `>= 0` its siblings carry
        # and the difference is a law, not a taste: a zero-minute timeout
        # would declare every accepted send unreached the instant the
        # bytes left, which is not a faster clock — it is every recipient
        # of every notice becoming last-inch work for one business-hours
        # human.
        psql("INSERT INTO spine.send_policy (policy_key, value, ratified_by,"
             " ratified_at) VALUES ('channel_timeout_sms',"
             " '{\"minutes\": 0}', 'probe', '2026-08-11');",
             user="postgres", expect_fail=True,
             named="send_policy_value_is_typed")
        # the two BEHAVIOUR rows are typed too — they are read by
        # `notify/restore_reach.py` and refused when they say anything but
        # immediate, so a string that looks true must not reach that read.
        psql("INSERT INTO spine.send_policy (policy_key, value, ratified_by,"
             " ratified_at) VALUES ('restore_reach_opens_at_timeout',"
             " '{\"immediate\": \"yes\"}', 'probe', '2026-08-11');",
             user="postgres", expect_fail=True,
             named="send_policy_value_is_typed")
        # ...and the four ratified VALUES are pinned, not just their
        # shapes: these numbers decide when a person counts as unreached,
        # and an edit that moved one silently would still be green.
        assert psql(
            "SELECT string_agg(policy_key || '=' || coalesce("
            "value->>'minutes', value->>'immediate'), ' ' ORDER BY"
            " policy_key) FROM spine.send_policy WHERE policy_key IN"
            " ('channel_timeout_sms','channel_timeout_email',"
            "'restore_reach_opens_at_timeout','high_need_pages_at_timeout');",
            user="postgres") == (
                "channel_timeout_email=60 channel_timeout_sms=30 "
                "high_need_pages_at_timeout=true "
                "restore_reach_opens_at_timeout=true"), \
            "the founder's restore-reach slate moved (ruled 2026-08-11)"
        assert psql(
            "SELECT bool_and(ratified_by LIKE 'founder%' AND ratified_at ="
            " '2026-08-11') FROM spine.send_policy WHERE policy_key IN"
            " ('channel_timeout_sms','channel_timeout_email',"
            "'restore_reach_opens_at_timeout','high_need_pages_at_timeout');",
            user="postgres") == "t", \
            "a restore-reach SLA carries no founder ratification — the " \
            "slate is his, and a value nobody ratified is a value nobody " \
            "can be asked about"
        print("• the restore-reach slate (0091): the four ratified rows are "
              "seated with the founder's own hand and their VALUES pinned; "
              "the widened allowlist still refuses a mistyped timeout, a "
              "mis-keyed one, a ZERO one, and a non-boolean behaviour row")
        # 0091's OTHER half — the ratified task table (0007) learning what
        # the law asks it to carry. The uniqueness is the WHOLE idempotence
        # of the sweep, so it is proven on the live server rather than in
        # the worker: a second OPEN task for the same person on the same
        # notice dies by the index's own name, and a RESOLVED one stops
        # blocking (which is what makes it partial, and what lets the same
        # person be unreached again tomorrow).
        psql("INSERT INTO spine.restore_reach_tasks (tenant_id, notice_id,"
             " member_ref, reason, high_need) SELECT %s, notice_id,"
             " 'member-fictional-rr', 'unreached_timeout', true FROM"
             " spine.notices WHERE tenant_id = %s LIMIT 1;"
             % (f"'{TENANT}'", f"'{TENANT}'"),
             tenant=TENANT, user="spine_app")
        psql("INSERT INTO spine.restore_reach_tasks (tenant_id, notice_id,"
             " member_ref, reason, high_need) SELECT %s, notice_id,"
             " 'member-fictional-rr', 'endpoint_suppressed', false FROM"
             " spine.notices WHERE tenant_id = %s LIMIT 1;"
             % (f"'{TENANT}'", f"'{TENANT}'"),
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="restore_reach_one_open_task_per_person_notice")
        # RE-OPEN: close the standing task so the partial index admits a
        # second one. Since 0095 (R4a) a close carries its human and their
        # reason — `restore_reach_resolved_together` refuses the bare
        # `SET resolved_at` this line used to be, which is the CHECK doing
        # its job on the harness itself.
        psql("UPDATE spine.restore_reach_tasks SET resolved_at = now(),"
             " resolved_by = 'ops-lead',"
             " resolved_reason = 'reached by hand (harness re-open probe)'"
             f" WHERE tenant_id = '{TENANT}'"
             " AND member_ref = 'member-fictional-rr';"
             " INSERT INTO spine.restore_reach_tasks (tenant_id, notice_id,"
             " member_ref, reason, high_need) SELECT %s, notice_id,"
             " 'member-fictional-rr', 'endpoint_suppressed', false FROM"
             " spine.notices WHERE tenant_id = %s LIMIT 1;"
             % (f"'{TENANT}'", f"'{TENANT}'"),
             tenant=TENANT, user="spine_app")
        # and the reason is an ALLOWLIST: canon opens this task from two
        # facts and a third would be a canon question, not a free-text
        # field a worker fills in.
        psql("INSERT INTO spine.restore_reach_tasks (tenant_id, notice_id,"
             " member_ref, reason, high_need) SELECT %s, notice_id,"
             " 'member-fictional-rr2', 'seemed_quiet', false FROM"
             " spine.notices WHERE tenant_id = %s LIMIT 1;"
             % (f"'{TENANT}'", f"'{TENANT}'"),
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="restore_reach_tasks_reason_check")
        # ...and the notice link is a REAL edge carrying tenancy in the
        # key (the coherence law's own shape), so a task cannot be opened
        # about a notice this campus does not have.
        psql("INSERT INTO spine.restore_reach_tasks (tenant_id, notice_id,"
             " member_ref, reason, high_need) VALUES"
             f" ('{TENANT}', gen_random_uuid(), 'member-fictional-rr3',"
             " 'unreached_timeout', false);",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="restore_reach_tasks_notice_fkey")
        print("• the restore-reach task (0091 on 0007): ONE open task per "
              "person per notice — the second refused by the index's own "
              "name, a RESOLVED one no longer blocking, an unruled reason "
              "refused, and a task about a notice this campus does not "
              "have refused by the tenancy-carrying FK")
        # 0094's re-witness — R6 (frontier council, 2026-08-12). The
        # allowlist WIDENED by one arm, so both directions are probed on
        # the live server: the ratified third word LANDS, and an unruled
        # fourth still dies by the constraint's own name (the probe above,
        # `named="restore_reach_tasks_reason_check"`, which re-witnesses
        # the RE-ADDED constraint because this harness applies every
        # migration before it runs).
        psql("UPDATE spine.restore_reach_tasks SET resolved_at = now(),"
             " resolved_by = 'ops-lead',"
             " resolved_reason = 'reached by hand (harness re-open probe)'"
             f" WHERE tenant_id = '{TENANT}'"
             " AND member_ref = 'member-fictional-rr';"
             " INSERT INTO spine.restore_reach_tasks (tenant_id, notice_id,"
             " member_ref, reason, high_need) SELECT %s, notice_id,"
             " 'member-fictional-rr', 'channel_failed', false FROM"
             " spine.notices WHERE tenant_id = %s LIMIT 1;"
             % (f"'{TENANT}'", f"'{TENANT}'"),
             tenant=TENANT, user="spine_app")
        # …and the minted WORD, with the property that decides where its
        # seal may live: `restore_reach.*` is NOT one of the four
        # system-scoped namespaces, so a seal without a card is refused
        # by 0002's own CHECK. The worker therefore carries the notice's
        # card, and this is the proof it must.
        assert psql("SELECT namespace || '/' || added_version FROM"
                    " spine.event_literals WHERE literal ="
                    " 'restore_reach.opened';", user="postgres") == \
            "restore_reach/v1-r6", \
            "the R6-ratified last-inch word is not seated as its own " \
            "namespace — a literal nobody minted cannot be sealed"
        psql("INSERT INTO spine.events (tenant_id, seq, literal, actor_type,"
             " actor_ref, payload, canonical_bytes, row_hash) VALUES"
             f" ('{TENANT}', 941, 'restore_reach.opened', 'system_job',"
             " 'harness', '{}', '\\x00', '\\x00');",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="card_scope")
        print("• the last inch's word + widened reason (0094, R6 "
              "2026-08-12): `restore_reach.opened` is minted in its own "
              "namespace and REFUSED a card-free seal by card_scope; the "
              "task's reason allowlist admits the ratified "
              "`channel_failed` and still refuses an unruled word")
        # 0130's reason re-witness (ruling 131): the re-added allowlist
        # admits the fourth word — and the unruled word above still dies by
        # the constraint's own name, because this harness applies every
        # migration before any probe runs.
        psql("UPDATE spine.restore_reach_tasks SET resolved_at = now(),"
             " resolved_by = 'ops-lead',"
             " resolved_reason = 'reached by hand (harness 0130 probe)'"
             f" WHERE tenant_id = '{TENANT}'"
             " AND member_ref = 'member-fictional-rr' AND resolved_at IS NULL;"
             " INSERT INTO spine.restore_reach_tasks (tenant_id, notice_id,"
             " member_ref, reason, high_need) SELECT %s, notice_id,"
             " 'member-fictional-rr', 'outcome_unknown', false FROM"
             " spine.notices WHERE tenant_id = %s LIMIT 1;"
             % (f"'{TENANT}'", f"'{TENANT}'"),
             tenant=TENANT, user="spine_app")
        print("• the exhausted send's word (0130, ruling 131): the task's "
              "reason allowlist admits `outcome_unknown`")
        # The expired dispatch's re-witness (issue #483, its migration). It
        # drops and re-adds TWO named CHECKs, each widened by one word, and
        # this harness applies every migration before any probe runs, so
        # these re-witness the RE-ADDED constraints in both directions.
        # (1) notices_state_check is still CLOSED: a state outside it dies
        # by the constraint's own name, the near miss included.
        psql("INSERT INTO spine.notices (tenant_id, card_id, audience_idx,"
             " state, owner_ref) VALUES"
             f" ('{TENANT}', '{card}', 0, 'dispatch_lapsed', 'op-1');",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="notices_state_check")
        # (2) …and it admits the tenth state, the deferred hold check
        # included. Rolled back: the probes after this one read "a notice
        # of this campus" with LIMIT 1, and an extra row must not change
        # which notice that is.
        assert psql("BEGIN; INSERT INTO spine.notices (tenant_id, card_id,"
                    " audience_idx, state, owner_ref) VALUES"
                    f" ('{TENANT}', '{card}', 0, 'dispatch_expired', 'op-1')"
                    " RETURNING state; SET CONSTRAINTS ALL IMMEDIATE;"
                    " ROLLBACK;",
                    tenant=TENANT, user="spine_app") == "dispatch_expired", \
            "notices_state_check does not admit `dispatch_expired`"
        # (3) restore_reach_tasks_reason_check is still CLOSED to an unruled
        # word, by its own name…
        psql("INSERT INTO spine.restore_reach_tasks (tenant_id, notice_id,"
             " member_ref, reason, high_need) SELECT %s, notice_id,"
             " 'member-fictional-rr2', 'dispatch_lapsed', false FROM"
             " spine.notices WHERE tenant_id = %s LIMIT 1;"
             % (f"'{TENANT}'", f"'{TENANT}'"),
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="restore_reach_tasks_reason_check")
        # (4) …and admits the fifth word (0130's form: the open task is
        # closed by a name first, so one task stays open per person).
        psql("UPDATE spine.restore_reach_tasks SET resolved_at = now(),"
             " resolved_by = 'ops-lead',"
             " resolved_reason = 'reached by hand (harness 483 probe)'"
             f" WHERE tenant_id = '{TENANT}'"
             " AND member_ref = 'member-fictional-rr' AND resolved_at IS NULL;"
             " INSERT INTO spine.restore_reach_tasks (tenant_id, notice_id,"
             " member_ref, reason, high_need) SELECT %s, notice_id,"
             " 'member-fictional-rr', 'dispatch_expired', false FROM"
             " spine.notices WHERE tenant_id = %s LIMIT 1;"
             % (f"'{TENANT}'", f"'{TENANT}'"),
             tenant=TENANT, user="spine_app")
        print("• the expired dispatch's words (issue #483): "
              "notices_state_check refuses an unruled state by name and "
              "admits `dispatch_expired`; the task's reason allowlist "
              "refuses an unruled word by name and admits "
              "`dispatch_expired`")
        # 0095's re-witness — R4a (the same council). The RESOLVE act's
        # schema half: a task closes with its human and their reason or it
        # does not close. The three probes are the three ways a caller can
        # write the lie, and the fourth statement is the positive control
        # WITHOUT which a constraint that refused everything would pass:
        # the lawful close LANDS. Probed as `spine_app`, the app role, not
        # as postgres — a superuser bypasses RLS and privilege but never a
        # CHECK, and the role that will actually write this is the one
        # worth measuring.
        # THE BLANK-HUMAN CASE MOVED CONSTRAINTS, 2026-08-20 (0107), and it
        # is named here rather than left to whichever CHECK Postgres happens
        # to evaluate first: `restore_reach_resolved_together` spelled the
        # blank test as `btrim(resolved_by) <> ''`, which strips ASCII space
        # and nothing else. `restore_reach_resolved_by_is_visible` refuses
        # the same three spaces AND the invisibles btrim never saw, so it is
        # now the constraint that answers this write. The together-law is
        # untouched and still owns the other three shapes — the ones about
        # the three columns MOVING TOGETHER, which is what it is for.
        for bad, constraint in (
                ("resolved_at = now()",                          # no human
                 "restore_reach_resolved_together"),
                ("resolved_at = now(), resolved_by = 'ops-lead'",
                 "restore_reach_resolved_together"),
                ("resolved_at = now(), resolved_by = '   ',"
                 " resolved_reason = 'walked it'",               # blank human
                 "restore_reach_resolved_by_is_visible"),
                ("resolved_by = 'ops-lead',"
                 " resolved_reason = 'walked it'",               # no moment
                 "restore_reach_resolved_together")):
            psql(f"UPDATE spine.restore_reach_tasks SET {bad}"
                 f" WHERE tenant_id = '{TENANT}'"
                 " AND member_ref = 'member-fictional-rr';",
                 tenant=TENANT, user="spine_app", expect_fail=True,
                 named=constraint)
        psql("UPDATE spine.restore_reach_tasks SET resolved_at = now(),"
             " resolved_by = 'ops-lead',"
             " resolved_reason = 'reached by hand — coordinator relay'"
             f" WHERE tenant_id = '{TENANT}'"
             " AND member_ref = 'member-fictional-rr';",
             tenant=TENANT, user="spine_app")
        assert psql("SELECT namespace || '/' || added_version FROM"
                    " spine.event_literals WHERE literal ="
                    " 'restore_reach.resolved';", user="postgres") == \
            "restore_reach/v1-r4a", \
            "the R4a-ratified closing word is not seated in the namespace " \
            "0094 opened — a literal nobody minted cannot be sealed"
        psql("INSERT INTO spine.events (tenant_id, seq, literal, actor_type,"
             " actor_ref, payload, canonical_bytes, row_hash) VALUES"
             f" ('{TENANT}', 942, 'restore_reach.resolved', 'human',"
             " 'harness', '{}', '\\x00', '\\x00');",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="card_scope")
        print("• the last inch is CLOSED BY A NAME (0095, R4a "
              "2026-08-12): `restore_reach.resolved` is minted beside the "
              "opening word and REFUSED a card-free seal by card_scope; "
              "restore_reach_resolved_together refuses a close with no "
              "human, no reason, a whitespace human, or no moment — and "
              "admits the lawful close that carries all three")
        # 0083's witnesses — Q-25's BIND, which is the whole point of the
        # migration: the door refused a version where the episode was
        # written by one Python caller, because the schema still let a
        # bare UPDATE throw the gravest switch in the system anonymously.
        # As postgres, deliberately: a superuser bypasses RLS and
        # privilege but NOT the trigger, so this is the switch's own
        # refusal and not a missing grant answering for it.
        psql("UPDATE spine.send_policy SET value = '{\"frozen\": true}'"
             " WHERE policy_key = 'global_send_freeze';",
             user="postgres", expect_fail=True,
             named="the gravest switch is never anonymous")
        # …and the same flip, NAMED, lands — with the episodes appearing
        # underneath it because the trigger wrote them, which no probe
        # against a caller could ever prove. Thrown and lifted, so the
        # world this leaves behind is the unfrozen one it found.
        psql("SET app.freeze_actor = 'harness';"
             "SET app.freeze_reason = 'probe: the bind is real';"
             "UPDATE spine.send_policy SET value = '{\"frozen\": true}'"
             " WHERE policy_key = 'global_send_freeze';"
             "UPDATE spine.send_policy SET value = '{\"frozen\": false}'"
             " WHERE policy_key = 'global_send_freeze';", user="postgres")
        assert psql("SELECT count(*) FROM spine.send_freeze_episodes WHERE"
                    " scope = 'global' AND actor_ref = 'harness';",
                    user="postgres") == "2", \
            "the freeze trigger did not write the episodes it claims to " \
            "— 'every freeze is an EPISODE' is back to being a claim"
        psql("DELETE FROM spine.send_freeze_episodes;", user="postgres",
             expect_fail=True, named="a freeze episode is history")
        # and the replica-mode bypass, probed shut on the newest sealed
        # store the day it lands (the F-2 lesson, ENABLE ALWAYS):
        psql("SET session_replication_role=replica;"
             "DELETE FROM spine.send_freeze_episodes;", user="postgres",
             expect_fail=True, named="a freeze episode is history")
        # the ruling's LAST LEG (Q-25: "never DELETE") on the SWITCH, not
        # only on its log. Seated NAMED first, because a BEFORE DELETE row
        # trigger over zero rows never fires and the refusal below would
        # be a probe of nothing.
        # AND THIS SEAT IS ITSELF THE FOURTH AND FIFTH DOORS' WITNESS. It
        # is the FIRST row this campus has ever had. Arriving at `false`
        # changes NOTHING — the fence reads a missing campus row as NOT
        # FROZEN — and the fourth door caught this harness recording that
        # non-act as an 'unfrozen' EPISODE, manufacturing a lift that
        # never happened in the very table it was proving honest. The
        # fifth door took the other half: a write that moves nothing is
        # refused BY NAME on the UPDATE arm, so it is refused on this one
        # too. So the seat-open is now a REFUSAL probe…
        psql("SET app.freeze_actor = 'harness';"
             "SET app.freeze_reason = 'probe: seating a rowless campus "
             "open';"
             "INSERT INTO spine.tenant_send_freeze (tenant_id, frozen,"
             f" thrown_by, reason) VALUES ('{TENANT}', false, 'harness',"
             " 'probe: seating a rowless campus open');",
             user="postgres", expect_fail=True,
             named="this switch is already where you are putting it")
        # …and the row the DELETE probe needs arrives the only way a first
        # row lawfully can: FROZEN, which IS the throw, and which IS one
        # episode.
        psql("SET app.freeze_actor = 'harness';"
             "SET app.freeze_reason = 'probe: the campus switch has a row "
             "to guard';"
             "INSERT INTO spine.tenant_send_freeze (tenant_id, frozen,"
             f" thrown_by, reason) VALUES ('{TENANT}', true, 'harness',"
             " 'probe: the campus switch has a row to guard');",
             user="postgres")
        assert psql("SELECT count(*) FROM spine.tenant_send_freeze WHERE"
                    f" tenant_id = '{TENANT}';", user="postgres") == "1", \
            "the campus switch has no row — the DELETE probe below would " \
            "refuse nothing and read green"
        assert psql("SELECT count(*) FROM spine.send_freeze_episodes WHERE"
                    f" scope = 'tenant' AND tenant_id = '{TENANT}';",
                    user="postgres") == "1", \
            "a campus's FIRST row arriving FROZEN is the throw and must " \
            "be exactly one episode — no more (a double-counted upsert) " \
            "and no fewer (an arrival read as a non-act)"
        # …and the same seat's other direction, on a campus that has one:
        # a re-statement of a switch that is already where it is being put
        # is REFUSED BY NAME, instead of being passed over while the human
        # who wrote it is never told their words went nowhere.
        psql("SET app.freeze_actor = 'harness';"
             "SET app.freeze_reason = 'probe: this write moves nothing';"
             "UPDATE spine.tenant_send_freeze SET frozen = true WHERE "
             f"tenant_id = '{TENANT}';", user="postgres", expect_fail=True,
             named="this switch is already where you are putting it")
        psql("SET app.freeze_actor = 'harness';"
             "SET app.freeze_reason = 'probe: this write moves nothing';"
             "UPDATE spine.send_policy SET value = '{\"frozen\": false}' "
             "WHERE policy_key = 'global_send_freeze';", user="postgres",
             expect_fail=True,
             named="this switch is already where you are putting it")
        psql("DELETE FROM spine.tenant_send_freeze WHERE tenant_id = "
             f"'{TENANT}';", user="postgres", expect_fail=True,
             named="an unfreeze is an UPDATE to false")
        psql("SET session_replication_role=replica;"
             "DELETE FROM spine.tenant_send_freeze WHERE tenant_id = "
             f"'{TENANT}';", user="postgres", expect_fail=True,
             named="an unfreeze is an UPDATE to false")
        psql("TRUNCATE spine.tenant_send_freeze;", user="postgres",
             expect_fail=True, named="an unfreeze is an UPDATE to false")
        # the DELETE wearing an UPDATE's clothes — no GUCs on purpose:
        # the re-key guard fires ahead of the naming one (trigger name
        # order), so this refusal is the re-key's own and not the
        # anonymity refusal answering for it.
        psql("UPDATE spine.tenant_send_freeze SET tenant_id = "
             f"'00000000-0000-4000-8000-0000000000ff' WHERE tenant_id = "
             f"'{TENANT}';", user="postgres", expect_fail=True,
             named="never a re-key")
        # THE FIFTH DOOR'S CURE: the same three on the PLATFORM store,
        # whose absence the arrival test READS. Unguarded, a DELETE (or a
        # TRUNCATE, or an UPDATE re-keying the row away) manufactured the
        # absence, and the INSERT after it entered the log as a LIFT no
        # human threw. The first probe below IS that fabrication, refused
        # at its first statement.
        psql("DELETE FROM spine.send_policy WHERE policy_key = "
             "'global_send_freeze';", user="postgres", expect_fail=True,
             named="an unfreeze is an UPDATE to false")
        psql("SET session_replication_role=replica;"
             "DELETE FROM spine.send_policy WHERE policy_key = "
             "'global_send_freeze';", user="postgres", expect_fail=True,
             named="an unfreeze is an UPDATE to false")
        psql("TRUNCATE spine.send_policy;", user="postgres",
             expect_fail=True, named="an unfreeze is an UPDATE to false")
        # both directions, and no GUCs on either: a key is a policy row's
        # IDENTITY, so the re-key guard fires ahead of the naming one
        # (trigger name order) and these refusals are its own.
        psql("UPDATE spine.send_policy SET policy_key = 'not_the_switch' "
             "WHERE policy_key = 'global_send_freeze';", user="postgres",
             expect_fail=True, named="never a re-key")
        psql("UPDATE spine.send_policy SET policy_key = "
             "'global_send_freeze' WHERE policy_key = 'quiet_hours';",
             user="postgres", expect_fail=True, named="never a re-key")
        # and the campus switch is left the way an unfreeze is done —
        # which is also the proof that a row this guarded is still
        # LIFTABLE: the guards refuse the erasure, never the act.
        psql("SET app.freeze_actor = 'harness';"
             "SET app.freeze_reason = 'probe done; lifting the way an "
             "unfreeze is done';"
             "UPDATE spine.tenant_send_freeze SET frozen = false WHERE "
             f"tenant_id = '{TENANT}';", user="postgres")
        print("• the gravest switch (0083): an UNNAMED flip refused BY "
              "NAME · the NAMED flip lands and its two episodes appear "
              "without anyone inserting one (the bind) · episode DELETE "
              "refused BY NAME · a rowless campus SEATED OPEN refused BY "
              "NAME and its FROZEN arrival is exactly ONE episode (the "
              "arrival test is the FENCE's reading) · a re-statement that "
              "moves NEITHER switch refused BY NAME · BOTH SWITCHES' own "
              "DELETE, TRUNCATE and RE-KEY refused BY NAME (an unfreeze "
              "is an UPDATE) — so the platform row's ABSENCE cannot be "
              "manufactured · ALL THREE DELETEs (the log, the campus "
              "switch, the platform switch) still refused under "
              "session_replication_role=replica (ENABLE ALWAYS)")
        # 0086's re-witness — THE LINEAGE COLUMN IS BORN SEALED. The
        # migration claims DDL on a guarded table is lawful because 0006's
        # ENABLE ALWAYS trigger binds DML, and that claim is exactly the
        # kind that must be re-measured rather than reasoned: an
        # append-only column on an INSERT-only table has to be immutable
        # THE DAY IT EXISTS, or the marker every "newest snapshot" read
        # now trusts could be flipped after the fact — re-aiming a sealed
        # approval at another lineage's audience without touching a byte
        # the digest covers. The DEFAULT is probed first, because
        # "false" is the claim that every row sealed before this migration
        # is an ordinary assessment, which is what makes the change
        # behaviour-neutral for everything that already existed.
        snap86 = psql("INSERT INTO spine.impact_snapshots (tenant_id,"
                      " card_id, criteria_version, graph_release_ref,"
                      " memberships_digest, threshold_versions,"
                      f" recipient_count) VALUES ('{TENANT}', '{card}',"
                      " 'v0', 'synthetic-campus-ontology/v0', '\\x0a', '{}',"
                      " 1) RETURNING harm_correction;",
                      tenant=TENANT, user="spine_app")
        assert snap86 == "f", \
            f"a snapshot sealed with no lineage stated reads {snap86!r}, " \
            "not false — every row sealed before 0086 would be claiming " \
            "to be a confession"
        psql("UPDATE spine.impact_snapshots SET harm_correction = true;",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="INSERT-only")
        print("• the lineage split (0086): a snapshot sealed without a "
              "lineage defaults to the ORDINARY one (so nothing sealed "
              "before this migration changed meaning) · flipping "
              "`harm_correction` after the seal refused BY NAME — the "
              "ADD COLUMN was lawful DDL and the row's DML guard covers "
              "the new column the day it exists")
        # 0078's re-witness — the ruled word lands; an unruled one dies
        # by the constraint's own name.
        psql("INSERT INTO spine.reports (tenant_id, card_id, "
             "source_channel, reporter_ref, verification_tier, "
             "content_text, provenance, intake_priority) VALUES "
             f"('{TENANT}', '{card}', 'member_sms', '+15550145', "
             "'unverified', 'probe: the pivot reaches the vocabulary', "
             "'{}', 'normal');", tenant=TENANT, user="spine_app")
        psql("INSERT INTO spine.reports (tenant_id, card_id, "
             "source_channel, reporter_ref, verification_tier, "
             "content_text, provenance, intake_priority) VALUES "
             f"('{TENANT}', '{card}', 'member_fax', '+15550145', "
             "'unverified', 'probe: no ruling covers this word', "
             "'{}', 'normal');", tenant=TENANT, user="spine_app",
             expect_fail=True, named="reports_source_channel_check")
        # 0077's re-witness — the ONE edge a notice's ending needs, and
        # the proof the widening is one edge rather than a hole. The
        # lawful move goes WITH its reason (the ending's own shape); the
        # unlisted edge still dies by the guard's own sentence.
        psql("INSERT INTO spine.delivery_projections (tenant_id, "
             f"notice_id, recipient_ref, channel, state) VALUES ('{TENANT}',"
             f" '{notice}', 'member-fictional-6', 'sms', 'queued');",
             tenant=TENANT, user="spine_app")
        psql("UPDATE spine.delivery_projections SET "
             "state = 'endpoint_suppressed', detail = 'notice resolved: "
             "never sent — probe' WHERE tenant_id = "
             f"'{TENANT}' AND recipient_ref = 'member-fictional-6';",
             tenant=TENANT, user="spine_app")
        psql("INSERT INTO spine.delivery_projections (tenant_id, "
             f"notice_id, recipient_ref, channel, state) VALUES ('{TENANT}',"
             f" '{notice}', 'member-fictional-7', 'sms', 'queued');",
             tenant=TENANT, user="spine_app")
        psql("UPDATE spine.delivery_projections SET "
             "state = 'confirmed_read' WHERE tenant_id = "
             f"'{TENANT}' AND recipient_ref = 'member-fictional-7';",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="no such edge")
        # 0088's re-witness — the ONE INBOUND edge `dispatched` never had.
        # 0070 minted the state and gave it four ways OUT and no way IN, so
        # §5.6a's email rung ("ESP accept = dispatched") was unreachable and
        # the worker landed an ESP accept one rung above it. The lawful move
        # is proven, then the rung ABOVE it is proven reachable from there —
        # `dispatched` is a way-point, not a dead end — and the control
        # proves the widening is ONE edge: `sending → carrier_delivered`,
        # the rung a DLR must earn and email may never claim at all, still
        # dies by the guard's own sentence.
        psql("INSERT INTO spine.delivery_projections (tenant_id, "
             f"notice_id, recipient_ref, channel, state) VALUES ('{TENANT}',"
             f" '{notice}', 'member-fictional-8', 'email', 'sending');",
             tenant=TENANT, user="spine_app")
        psql("UPDATE spine.delivery_projections SET "
             "state = 'dispatched' WHERE tenant_id = "
             f"'{TENANT}' AND recipient_ref = 'member-fictional-8';",
             tenant=TENANT, user="spine_app")
        psql("UPDATE spine.delivery_projections SET "
             "state = 'gateway_accepted' WHERE tenant_id = "
             f"'{TENANT}' AND recipient_ref = 'member-fictional-8';",
             tenant=TENANT, user="spine_app")
        psql("INSERT INTO spine.delivery_projections (tenant_id, "
             f"notice_id, recipient_ref, channel, state) VALUES ('{TENANT}',"
             f" '{notice}', 'member-fictional-9', 'sms', 'sending');",
             tenant=TENANT, user="spine_app")
        psql("UPDATE spine.delivery_projections SET "
             "state = 'carrier_delivered' WHERE tenant_id = "
             f"'{TENANT}' AND recipient_ref = 'member-fictional-9';",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="no such edge")
        print("• the email rung (0088): `sending → dispatched` is lawful and "
              "leads on to `gateway_accepted` · `sending → "
              "carrier_delivered` still refused BY NAME — one edge, not a "
              "hole")
        # 0089's re-witness — the anchor that does not move. TWO laws, the
        # lawful write proven FIRST so the refusal cannot be mistaken for
        # a column that simply never accepts a write:
        #  (1) THE WIDENED MUTABLE LIST — `accepted_at` is writable at
        #      all, which unwidened it would not be (the jsonb inversion
        #      freezes every column added after 0073 until a migration a
        #      reviewer reads says otherwise). That is the entire purchase
        #      of the widening, and it is what the L6 entry authorizes;
        #  (2) IT FILLS ONCE — the second write dies by the guard's own
        #      sentence. This is the cure itself, not a nicety: email
        #      reaches an accept-class rung TWICE (`dispatched`, then
        #      `gateway_accepted` when the MX answers), and an anchor a
        #      later provider event can re-date is the defect 0089 closed.
        psql("UPDATE spine.delivery_projections SET accepted_at = now()"
             f" WHERE tenant_id = '{TENANT}'"
             " AND recipient_ref = 'member-fictional-8';",
             tenant=TENANT, user="spine_app")
        psql("UPDATE spine.delivery_projections SET"
             " accepted_at = '2026-01-01T00:00:00Z'"
             f" WHERE tenant_id = '{TENANT}'"
             " AND recipient_ref = 'member-fictional-8';",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="not a second accept")
        # ...and ERASING it is the same rewrite from the other side: an
        # anchor that can be nulled is one the next write re-stamps.
        psql("UPDATE spine.delivery_projections SET accepted_at = NULL"
             f" WHERE tenant_id = '{TENANT}'"
             " AND recipient_ref = 'member-fictional-8';",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="not a second accept")
        print("• the accept anchor (0089): `accepted_at` is writable ONCE "
              "— the re-stamp and the erase both refused BY NAME, which is "
              "what makes it an anchor a suppression window can trust")
        # 0130's re-witness (AC-10 round 2, item 8; the L6 entry's bar) —
        # the edges OUT of `outcome_ambiguous`, each lawful move proven
        # first so no refusal below is a row that never moves:
        #  (1) the RECONCILE lands on the row's accept rung, which since
        #      0144 (#512, founder ruling 161) is `dispatched` on BOTH
        #      channels, and never on `gateway_accepted`, the carrier's or
        #      the MX's rung — each refused by the edge sentence. The SMS
        #      leg made lawful by 0144 walks a FRESH row (14), so row 12
        #      stays ambiguous for the resend witnesses in (3);
        #  (2) the CONTROL: `→ carrier_delivered`, a rung a reconcile never
        #      earns, still dies by the edge sentence — three edges, not a
        #      hole;
        #  (3) the RESEND's own trigger: under a live notice, inside one
        #      rolled-back transaction, the first resend is lawful and
        #      stages its seal; then, under a notice that may no longer be
        #      served (this fixture's notice is `approved`), it dies by its
        #      own sentence; and the second resend under a live notice dies
        #      by the once-bound's sentence.
        for ref, ch in (("member-fictional-10", "sms"),
                        ("member-fictional-11", "email"),
                        ("member-fictional-12", "sms"),
                        ("member-fictional-13", "email"),
                        ("member-fictional-14", "sms")):
            psql("INSERT INTO spine.delivery_projections (tenant_id, "
                 f"notice_id, recipient_ref, channel, state) VALUES "
                 f"('{TENANT}', '{notice}', '{ref}', '{ch}', "
                 "'outcome_ambiguous');", tenant=TENANT, user="spine_app")
        for ref, to in (("member-fictional-14", "dispatched"),
                        ("member-fictional-11", "dispatched")):
            psql(f"UPDATE spine.delivery_projections SET state = '{to}' "
                 f"WHERE tenant_id = '{TENANT}' AND recipient_ref = '{ref}';",
                 tenant=TENANT, user="spine_app")
        for ref, to in (("member-fictional-10", "gateway_accepted"),
                        ("member-fictional-13", "gateway_accepted"),
                        ("member-fictional-12", "carrier_delivered")):
            psql(f"UPDATE spine.delivery_projections SET state = '{to}' "
                 f"WHERE tenant_id = '{TENANT}' AND recipient_ref = '{ref}';",
                 tenant=TENANT, user="spine_app", expect_fail=True,
                 named="no such edge")
        live = ("BEGIN; UPDATE spine.notices SET state = 'dispatching', "
                "expiry = now() + interval '1 day' "
                f"WHERE tenant_id = '{TENANT}' AND notice_id = '{notice}'; ")
        move = ("UPDATE spine.delivery_projections SET state = '%s' "
                f"WHERE tenant_id = '{TENANT}' "
                "AND recipient_ref = 'member-fictional-12'; ")
        sealed = psql(live + move % "queued"
                      + "SELECT count(*) FROM spine.event_staging WHERE "
                      f"tenant_id = '{TENANT}' AND literal = "
                      "'delivery.resent_on_ambiguity' AND payload->>"
                      "'delivery_id' = (SELECT delivery_id::text FROM "
                      "spine.delivery_projections WHERE recipient_ref = "
                      "'member-fictional-12'); ROLLBACK;",
                      tenant=TENANT, user="spine_app")
        assert sealed == "1", \
            f"a lawful resend staged {sealed!r} seals, not exactly one"
        # …and only now the refusal: the same move under the fixture's own
        # `approved` notice (round 3: door 5075's round-2 A4 — the lawful
        # move first, as the comment above says).
        psql("UPDATE spine.delivery_projections SET state = 'queued' "
             f"WHERE tenant_id = '{TENANT}' "
             "AND recipient_ref = 'member-fictional-12';",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="may still be served")
        psql(live + "".join(move % s for s in (
                 "queued", "sending", "outcome_ambiguous", "queued"))
             + "ROLLBACK;", tenant=TENANT, user="spine_app",
             expect_fail=True, named="already resent on ambiguity once")
        # 0144's own refusal (#512): no accept earns the ceiling. An SMS row
        # in `sending` may not move to `gateway_accepted` (the provider's
        # accept is `dispatched`), refused BY NAME, and the same row's
        # lawful accept is proven after it, so the refusal is not a row
        # that never moves.
        psql("INSERT INTO spine.delivery_projections (tenant_id, "
             f"notice_id, recipient_ref, channel, state) VALUES ('{TENANT}',"
             f" '{notice}', 'member-fictional-15', 'sms', 'sending');",
             tenant=TENANT, user="spine_app")
        psql("UPDATE spine.delivery_projections SET "
             "state = 'gateway_accepted' WHERE tenant_id = "
             f"'{TENANT}' AND recipient_ref = 'member-fictional-15';",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="no such edge")
        psql("UPDATE spine.delivery_projections SET "
             "state = 'dispatched' WHERE tenant_id = "
             f"'{TENANT}' AND recipient_ref = 'member-fictional-15';",
             tenant=TENANT, user="spine_app")
        print("• no accept earns the ceiling (0144): `sending → "
              "gateway_accepted` refused BY NAME, `sending → dispatched` "
              "lawful on the same SMS row")
        print("• the ambiguous send leaves (0130, 0144): reconciled onto "
              "`dispatched` on each channel and refused onto "
              "`gateway_accepted` on each BY NAME · "
              "`→ carrier_delivered` still refused BY NAME · the resend "
              "refused under a notice that may not be served, lawful once "
              "under a live one with its seal staged by the schema, and the "
              "second refused BY NAME")
        # 0130 round 3 (door 5075's round-2 B1): the staged seal the
        # once-bound reads is kept — each tamper refused BY NAME as
        # `spine_app` (UPDATE) and as the owner (UPDATE and DELETE), and the
        # fold's one write, `folded` false → true, admitted. Each runs in a
        # rolled-back transaction that first resends the row, so the seal
        # exists to be tampered with.
        seal = ("spine.event_staging WHERE tenant_id = "
                f"'{TENANT}' AND literal = 'delivery.resent_on_ambiguity' "
                "AND payload->>'delivery_id' = (SELECT delivery_id::text "
                "FROM spine.delivery_projections WHERE recipient_ref = "
                "'member-fictional-12')")
        resent = live + move % "queued"
        for who in ("spine_app", "postgres"):
            for tamper in ("UPDATE " + seal.replace(
                               "WHERE", "SET literal = "
                               "'delivery.state_changed' WHERE", 1),
                           "UPDATE " + seal.replace(
                               "WHERE", "SET payload = jsonb_set(payload, "
                               "'{delivery_id}', to_jsonb(gen_random_uuid()"
                               "::text)) WHERE", 1)):
                psql(resent + tamper + "; ROLLBACK;", tenant=TENANT,
                     user=who, expect_fail=True,
                     named="resend_seal_immutable")
        psql(resent + "DELETE FROM " + seal + "; ROLLBACK;", tenant=TENANT,
             user="postgres", expect_fail=True, named="resend_seal_immutable")
        # …and `spine_app`'s DELETE, refused before the guard is asked: 0116
        # grants it no DELETE at all, so the refusal is the privilege's own
        # (42501), in its own words (round 5; door 5074's round-4 A-r4-2).
        psql(resent + "DELETE FROM " + seal + "; ROLLBACK;", tenant=TENANT,
             user="spine_app", expect_fail=True, named="permission denied")
        flipped = psql(resent + "UPDATE " + seal.replace(
                           "WHERE", "SET folded = true WHERE", 1)
                       + " RETURNING folded; ROLLBACK;",
                       tenant=TENANT, user="spine_app")
        assert flipped == "t", \
            f"the fold's one write on a resend seal returned {flipped!r}"
        print("• the resend's seal is kept (0130 round 3): its literal and "
              "its delivery_id rewritten refused BY NAME for spine_app and "
              "the owner, the owner's DELETE refused BY NAME, spine_app's "
              "refused by privilege (42501), and the fold's `folded` flip "
              "admitted")
        # 0090's re-witness — founder ruling 5, in the LIVE catalog rather
        # than in prose. A marker nobody reads is the same defect as the
        # comment that claimed a guard existed; this makes the declaration
        # machine-held, so a later migration that quietly replaces it
        # fails the gate instead of restoring the ambiguity.
        dead = psql("SELECT obj_description("
                    "'spine.endpoint_suppressions'::regclass, 'pg_class');",
                    tenant=TENANT, user="spine_app")
        assert "DEAD" in dead and "channel_suppressions" in dead, \
            ("0007's endpoint_suppressions carries no deadness marker, so "
             "founder ruling 5 is prose again and the next reader meets "
             f"two stores for one law: {dead!r}")
        print("• one store for one law (0090): endpoint_suppressions "
              "declares its own deadness in the live catalog and names "
              "channel_suppressions as the store")
        # 0075's re-witness — the deferral clock's own law. The lawful
        # moves are proven FIRST (a deferral set, then brought FORWARD),
        # so the refusal that follows cannot be mistaken for a column that
        # simply never accepts a write. Not shadowed: `deferred_until` is
        # in the mutable list, so the jsonb freeze is silent on it, and
        # nothing else in the body speaks about it.
        psql("UPDATE spine.delivery_projections SET"
             " deferred_until = now() + interval '1 hour'"
             f" WHERE tenant_id = '{TENANT}'"
             " AND recipient_ref = 'member-fictional-4';",
             tenant=TENANT, user="spine_app")
        psql("UPDATE spine.delivery_projections SET"
             " deferred_until = now() + interval '10 minutes'"
             f" WHERE tenant_id = '{TENANT}'"
             " AND recipient_ref = 'member-fictional-4';",
             tenant=TENANT, user="spine_app")
        psql("UPDATE spine.delivery_projections SET"
             " deferred_until = now() + interval '9 hours'"
             f" WHERE tenant_id = '{TENANT}'"
             " AND recipient_ref = 'member-fictional-4';",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="never pushed back")
        # 0073's contacts half — D1's docketed residual. `as_of` BEFORE
        # `now()` (so 0072's future-belief law stays silent) but AFTER
        # `mirrored_at`: the source could not have told us something it had
        # not yet believed. A fresh member_ref keeps the one-live partial
        # index out of it.
        psql("INSERT INTO spine.member_contacts (tenant_id, member_ref,"
             " channel, endpoint, source, as_of, mirrored_at) VALUES"
             f" ('{TENANT}', 'member-fictional-5', 'sms', '+15550197',"
             " 'sis.contacts', now() - interval '1 minute',"
             " now() - interval '1 hour');",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="as-of after it was mirrored")
        psql("INSERT INTO spine.member_contacts (tenant_id, member_ref,"
             " channel, endpoint, source, as_of, mirrored_at,"
             f" superseded_at) VALUES ('{TENANT}', 'member-fictional-3',"
             " 'sms', '+15550198', 'sis.contacts', now(), now(), now());",
             tenant=TENANT, user="spine_app")
        psql("UPDATE spine.member_contacts SET superseded_at = NULL"
             f" WHERE tenant_id = '{TENANT}'"
             " AND member_ref = 'member-fictional-3';",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="already superseded and is closed")
        psql("INSERT INTO spine.workorder_create_leases (tenant_id, card_id,"
             f" claimed_by, expires_at) VALUES ('{TENANT}', '{card}', 'w-1',"
             " now() + interval '5 minutes');", tenant=TENANT, user="spine_app")
        psql("INSERT INTO spine.workorder_create_leases (tenant_id, card_id,"
             f" claimed_by, expires_at) VALUES ('{TENANT}', '{card}', 'w-2',"
             " now() + interval '5 minutes');", tenant=TENANT, user="spine_app",
             expect_fail=True, named="workorder_create_leases_pkey")
        # G5S6-1/2/3's witnesses: the immutable-at-rest class sealed even for
        # the granted app role; the triad's expiry leg; the target domain.
        psql("UPDATE spine.approvals SET reason='rewritten';",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="INSERT-only")
        psql("UPDATE spine.impact_snapshots SET recipient_count=0;",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="INSERT-only")
        psql("UPDATE spine.event_literals SET namespace='evil'"
             " WHERE literal='card.merged';", user="spine_app",
             expect_fail=True, named="INSERT-only")
        psql("INSERT INTO spine.notices (tenant_id, card_id, audience_idx,"
             f" state, owner_ref, approval_id) VALUES ('{TENANT}', '{card}',"
             f" 0, 'notice_active', 'op-1', '{approval}');",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="expiry_in_flight")
        psql("INSERT INTO spine.declared_dependencies (tenant_id, member_ref,"
             " target_ref, target_kind, relation) VALUES"
             f" ('{TENANT}', 'member-fictional-4', 'person:someone', 'person',"
             " 'depends');", tenant=TENANT, user="spine_app",
             expect_fail=True, named="target_kind")
        print("• slice 6: TWO-TENANT cross-attach refused BY NAME in the gate "
              "(O-1) · release replica-mode UPDATE refused (slice-5a) · "
              "approval row + notice approved with its FK leg · malformed "
              "token shape refused BY NAME · email confirmed_read refused BY "
              "NAME (the honesty ceiling) · in_app confirmed_read lands · the "
              "create LEASE excludes a second writer BY NAME · approval/"
              "snapshot/literal rewrites refused BY NAME (immutable-at-rest, "
              "even granted) · notice_active without expiry refused BY NAME "
              "(the triad's third leg) · person-target refused BY NAME")

        # 10 · the closing slice (0007): residue + retention machinery.
        psql("INSERT INTO spine.impact_deltas (tenant_id, card_id, kind,"
             " direction, delta, cause) VALUES"
             f" ('{TENANT}', '{card}', 'reassessed', 'removal',"
             " '{\"member\": \"x\"}', 'batch departure');", tenant=TENANT,
             user="spine_app", expect_fail=True, named="removal_is_ratified")
        psql("INSERT INTO spine.dek_registry (tenant_id, person_ref, data_class,"
             f" card_id, wrapped_dek, salt_commitment) VALUES ('{TENANT}',"
             f" 'member-fictional-5', 'report_content', '{card}', '\\x01', '\\x02');",
             tenant=TENANT, user="spine_app")
        psql("INSERT INTO spine.dek_registry (tenant_id, person_ref, data_class,"
             f" card_id, wrapped_dek, salt_commitment) VALUES ('{TENANT}',"
             f" 'member-fictional-5', 'report_content', '{card}', '\\x03', '\\x04');",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="dek_envelope_unique")
        clock = psql("INSERT INTO spine.retention_clocks (tenant_id, subject_ref,"
                     f" data_class, policy_ref, expires_at) VALUES ('{TENANT}',"
                     " 'member-fictional-5', 'report_content', 'policy-v0',"
                     " now() + interval '30 days') RETURNING clock_id;",
                     tenant=TENANT, user="spine_app")
        psql("INSERT INTO spine.retention_pauses (tenant_id, clock_id, cause)"
             f" VALUES ('{TENANT}', '{clock}', 'sunshine');", tenant=TENANT,
             user="spine_app", expect_fail=True,
             named="retention_pauses_cause_check")
        psql("INSERT INTO spine.retention_pauses (tenant_id, clock_id, cause)"
             f" VALUES ('{TENANT}', '{clock}', 'discovery');", tenant=TENANT,
             user="spine_app")
        psql("UPDATE spine.ai_runs SET model_id='tampered';", tenant=TENANT,
             user="spine_app", expect_fail=True, named="INSERT-only")
        # S7-1: the NULL-card DEK slice is one envelope too (NULLS NOT DISTINCT):
        psql("INSERT INTO spine.dek_registry (tenant_id, person_ref, data_class,"
             f" wrapped_dek, salt_commitment) VALUES ('{TENANT}',"
             " 'member-fictional-6', 'appeal_content', '\\x05', '\\x06');",
             tenant=TENANT, user="spine_app")
        psql("INSERT INTO spine.dek_registry (tenant_id, person_ref, data_class,"
             f" wrapped_dek, salt_commitment) VALUES ('{TENANT}',"
             " 'member-fictional-6', 'appeal_content', '\\x07', '\\x08');",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="dek_envelope_unique")
        # S7-2: a pause can never attach to another tenant's clock:
        t2clock = psql("INSERT INTO spine.retention_clocks (tenant_id,"
                       f" subject_ref, data_class, policy_ref, expires_at)"
                       f" VALUES ('{T2}', 'member-fictional-7', 'x', 'p',"
                       " now() + interval '1 day') RETURNING clock_id;")
        psql("INSERT INTO spine.retention_pauses (tenant_id, clock_id, cause)"
             f" VALUES ('{TENANT}', '{t2clock}', 'hold');", tenant=TENANT,
             user="spine_app", expect_fail=True,
             named="pauses_tenant_clock_fkey")
        # S7-3: an unratified expansion is refused:
        psql("INSERT INTO spine.impact_deltas (tenant_id, card_id, kind,"
             " direction, delta, cause) VALUES"
             f" ('{TENANT}', '{card}', 'expanded', 'addition', '{{}}', 'ai');",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="removal_is_ratified")
        # S7-4: the snapshot rewrite witness goes ROW-REAL:
        psql("INSERT INTO spine.impact_snapshots (tenant_id, card_id,"
             " criteria_version, graph_release_ref, memberships_digest,"
             " threshold_versions, recipient_count) VALUES"
             f" ('{TENANT}', '{card}', 'v0', 'synthetic-campus-ontology/v0',"
             " '\\x09', '{}', 1);", tenant=TENANT, user="spine_app")
        psql("UPDATE spine.impact_snapshots SET recipient_count=0;",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="INSERT-only")
        print("• closing slice (0007): unratified removal AND unratified "
              "expansion refused BY NAME · DEK envelope unique per "
              "person×class×card INCLUDING the NULL-card slice BY NAME "
              "(NULLS NOT DISTINCT) · cross-tenant pause→clock refused BY "
              "NAME (coherence in the key) · pause cause domain BY NAME · "
              "lawful DEK + clock + discovery-pause land · R4's ai_runs "
              "sealed · snapshot rewrite refused BY NAME on a REAL row")

        # 11 · 0008, the first FORWARD migration — the damper's three read
        # paths (door F12). 0008 creates no table, alters no type and drops
        # no constraint, so there is no weakening here to witness.
        #
        # The queue's priority CHECK is probed anyway, and honestly labelled
        # as what it is: a NET ADDITION. `git show d2823ea:db/apply_harness.py`
        # carries no `priority` probe at all — the constraint was never
        # witnessed before today, which is exactly why the first version of
        # 0008 could propose replacing it and describe the swap as "probed
        # as it was probed before". It had never been probed.
        psql("INSERT INTO spine.intake_overflow (tenant_id, payload, priority)"
             f" VALUES ('{TENANT}', '{{}}', 'urgent');", tenant=TENANT,
             user="spine_app", expect_fail=True,
             named="intake_overflow_priority_check")
        # 0010 replaced the tenant-wide claim index with a CHANNEL-SCOPED
        # one and added the unchanneled sweep's partial index — the claim
        # is aimed at the same axis the cap uses, which is what stopped
        # the worker oscillating between over-landing and stalling.
        assert psql(
            "SELECT count(*) FROM pg_indexes WHERE schemaname='spine'"
            " AND indexname IN ('intake_overflow_claim_by_channel',"
            " 'intake_overflow_unchanneled', 'intake_overflow_age',"
            " 'reports_admission_window');") == "4", (
            "all FOUR damper read paths are indexed — the channel-scoped "
            "claim, the unchanneled sweep, the queue-age alarm's reading, "
            "and the admission window")
        assert psql(
            "SELECT count(*) FROM pg_indexes WHERE schemaname='spine'"
            " AND indexname = 'intake_overflow_claim';") == "0", (
            "0008's tenant-wide claim index was REPLACED, not joined — a "
            "redundant index on the queue's write path is cost with no "
            "reader")
        # ONE SOURCE OF TRUTH, witnessed two ways. The queue's channel
        # is GENERATED from the payload (0010), so (a) no writer can set
        # it independently — which is what let a copied column disagree
        # with the payload and hand a lawful member report to a sweep
        # that deleted it — and (b) a payload naming a channel outside
        # the law's vocabulary yields NULL, so the row is swept to the
        # dead-letter instead of being claimed against some channel's
        # budget.
        psql("INSERT INTO spine.intake_overflow (tenant_id, payload,"
             f" source_channel) VALUES ('{TENANT}', '{{}}', 'member_web');",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="generated column")
        psql("INSERT INTO spine.intake_overflow (tenant_id, payload) VALUES"
             f" ('{TENANT}', '{{\"source_channel\": \"smoke_signal\"}}');",
             tenant=TENANT, user="spine_app")
        assert psql(
            "SELECT count(*) FROM spine.intake_overflow WHERE"
            " payload->>'source_channel' = 'smoke_signal'"
            "   AND source_channel IS NULL;", tenant=TENANT,
            user="spine_app") == "1", (
            "an out-of-vocabulary channel must derive to NULL, so the row "
            "is swept rather than charged to a channel")
        # …and the isolation law read from ROWS, not from the schema's own
        # account of itself (door F1). Steps 3/3b both interrogate the
        # catalog; this interrogates the data, on the table that actually
        # holds a reporter's words. `spine.tenants` has carried a
        # behavioural witness since slice 1 — `spine.reports` never had one.
        psql("INSERT INTO spine.reports (tenant_id, card_id, source_channel,"
             " verification_tier, content_text, provenance, intake_priority)"
             f" VALUES ('{T2}', '{t2card}', 'member_web', 'unverified',"
             f" '{CANARY}', '{{}}', 'normal');",
             tenant=T2, user="spine_app")
        # BOTH rows must really exist first — otherwise "sees 1" is an
        # empty witness that a failed INSERT would satisfy just as well.
        # counts updated for 0078's probe row (one member_sms report in
        # tenant A, inserted above): 3 total, tenant A sees 2. The pin
        # stays a pin — the numbers moved because a NEW same-tenant row
        # exists, not because isolation loosened, and tenant B's 1 and
        # no-context's 0 are the isolation halves that must not move.
        assert psql("SELECT count(*) FROM spine.reports;") == "3", \
            "both tenants' reports + the 0078 probe row must exist for " \
            "the probe to mean anything"
        assert psql("SELECT count(*) FROM spine.reports;", tenant=TENANT,
                    user="spine_app") == "2", "tenant A sees ONLY its own reports"
        assert psql("SELECT count(*) FROM spine.reports;", tenant=T2,
                    user="spine_app") == "1", "tenant B sees ONLY its own report"
        assert psql("SELECT count(*) FROM spine.reports;",
                    user="spine_app") == "0", "no context sees NOTHING"
        print("• 0008: an out-of-domain priority refused BY NAME (the closed "
              "vocabulary, witnessed for the first time — a net addition, "
              "not a parity claim) · all four damper read-path indexes "
              "present (channel-scoped claim · unchanneled sweep · "
              "queue-age · admission window), 0008's tenant-wide claim "
              "index PROVEN GONE · REPORTS "
              "isolation proven on real rows: 2 exist, each tenant sees 1, "
              "no-context sees 0")

        # 11b · 0107 — A STATED LINE MUST BE VISIBLE, driven on ROWS.
        #
        # The store said this law as `btrim(x) <> ''`, and `btrim` with no
        # second argument strips exactly ONE character: ASCII space. Every
        # other invisible walked through. Measured on the shipped chain
        # 0001-0106 before 0107 existed, each of these INSERTs SUCCEEDED —
        # including a real `send_freeze_episodes` row, in the append-only
        # record of the gravest switch in the product, carrying a reason
        # that renders as nothing at all.
        #
        # Every probe below is `named`: a refusal that came from something
        # other than the constraint it claims is an empty witness (the F-1
        # lesson). The characters are spread across the class on purpose —
        # a zero-width SPACE, a byte-order mark, a SOFT HYPHEN and an
        # IDEOGRAPHIC SPACE — because `.strip()`/`btrim` miss different
        # ones and a witness that only ever drove U+200B would prove one
        # code point rather than the class.
        visible_class = [
            ("spine.tenant_send_freeze", "tenant_send_freeze_reason_is_visible",
             # `false`, not `true`: each psql() is its own docker exec and
             # its own session, but NOT its own transaction — a LOCAL
             # setting would die between these two statements and the
             # 0083 trigger, not the CHECK, would be what refused.
             "SELECT set_config('app.freeze_actor','dean-rivera',false),"
             " set_config('app.freeze_reason', U&'\\200b', false);"
             " INSERT INTO spine.tenant_send_freeze"
             " (tenant_id, frozen, reason, thrown_by) VALUES"
             f" ('{TENANT}', true, U&'\\200b', 'dean-rivera');"),
            ("spine.send_freeze_episodes",
             "send_freeze_episodes_reason_is_visible",
             "INSERT INTO spine.send_freeze_episodes"
             " (scope, tenant_id, action, actor_ref, reason) VALUES"
             f" ('tenant', '{TENANT}', 'frozen', 'dean-rivera', U&'\\200b');"),
            ("spine.operators", "operators_display_name_is_visible",
             "INSERT INTO spine.operators"
             " (tenant_id, handle, display_name, password_hash) VALUES"
             f" ('{TENANT}', 'ghost-seat', U&'\\3000',"
             " '$2b$12$aaaaaaaaaaaaaaaaaaaaaa');"),
            ("spine.restore_reach_tasks", "restore_reach_resolved_by_is_visible",
             "INSERT INTO spine.restore_reach_tasks (tenant_id, member_ref,"
             " notice_id, reason, high_need, resolved_at, resolved_by,"
             f" resolved_reason) SELECT '{TENANT}', 'member-ghost', notice_id,"
             " 'endpoint_suppressed', false, now(), U&'\\FEFF', U&'\\FEFF'"
             f" FROM spine.notices WHERE tenant_id = '{TENANT}'"
             " ORDER BY notice_id LIMIT 1;"),
            ("spine.staging_quarantine",
             "staging_quarantine_reconciled_by_is_visible",
             "INSERT INTO spine.staging_quarantine (tenant_id, staging_row,"
             " reason, reconciled_at, reconciled_by, reconciled_reason)"
             f" VALUES ('{TENANT}',"
             " '{\"source\": \"spine.intake_overflow\"}'::jsonb,"
             " 'undrainable', now(), U&'\\00AD', U&'\\00AD');"),
            ("spine.notices", "notices_instruction_is_visible",
             # An INSERT minting its OWN draft row on purpose, twice
             # measured on the shipped chain: an UPDATE against approved
             # rows is refused FIRST by 0106's immutability trigger (the
             # signed content), and by the time this leg runs no
             # draft-state notice survives, so a draft-scoped UPDATE
             # matches zero rows and "succeeds". A fresh draft INSERT
             # from a REAL audiences row (the belt door's own cure — a
             # minimal-difference probe; CHECKs fire in name order before
             # the FK triggers, so this CHECK is the deciding law) meets
             # exactly one refusal: this one.
             "INSERT INTO spine.notices (tenant_id, card_id, audience_idx,"
             " owner_ref, instruction) SELECT"
             f" tenant_id, card_id, audience_idx, 'op-1', U&'\\200b'"
             f" FROM spine.audiences WHERE tenant_id = '{TENANT}'"
             " ORDER BY card_id, audience_idx LIMIT 1;"),
            ("spine.approvals", "approvals_approver_ref_is_visible",
             # BLOCKING-2's first row: the SIGNATURE column's brand-new
             # law, driven alone — the reason stays visible so only the
             # approver_ref constraint can refuse.
             "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref,"
             " reason, rendering_hash, artifact) SELECT"
             f" '{TENANT}', card_id, U&'\\200b', 'a visible reason', '\\x01',"
             f" '{{}}'::jsonb FROM spine.cards WHERE tenant_id = '{TENANT}'"
             " ORDER BY card_id LIMIT 1;"),
            ("spine.restore_reach_tasks",
             "restore_reach_resolved_reason_is_visible",
             # BLOCKING-2's second row: visible _by, invisible _reason —
             # the _by twin cannot be the refuser here.
             "INSERT INTO spine.restore_reach_tasks (tenant_id, member_ref,"
             " notice_id, reason, high_need, resolved_at, resolved_by,"
             f" resolved_reason) SELECT '{TENANT}', 'member-ghost', notice_id,"
             " 'endpoint_suppressed', false, now(), 'dean-rivera', U&'\\FEFF'"
             f" FROM spine.notices WHERE tenant_id = '{TENANT}'"
             " ORDER BY notice_id LIMIT 1;"),
            ("spine.staging_quarantine",
             "staging_quarantine_reconciled_reason_is_visible",
             # BLOCKING-2's third row: same isolation for the quarantine
             # pair.
             "INSERT INTO spine.staging_quarantine (tenant_id, staging_row,"
             " reason, reconciled_at, reconciled_by, reconciled_reason)"
             f" VALUES ('{TENANT}',"
             " '{\"source\": \"spine.intake_overflow\"}'::jsonb,"
             " 'undrainable', now(), 'dean-rivera', U&'\\00AD');"),
            ("spine.approvals", "approvals_reason_is_visible",
             "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref,"
             " reason, rendering_hash, artifact) SELECT"
             f" '{TENANT}', card_id, 'dean-rivera', U&'\\200b', '\\x01',"
             f" '{{}}'::jsonb FROM spine.cards WHERE tenant_id = '{TENANT}'"
             " ORDER BY card_id LIMIT 1;"),
        ]
        for _rel, constraint, stmt in visible_class:
            psql(stmt, tenant=TENANT, expect_fail=True, named=constraint)
        # AND THE LAWFUL DOOR IS STILL OPEN — including the one the founder
        # already ruled on. A real sentence CARRYING an invisible character
        # is ACCEPTED and stored byte for byte: refuse or accept, never
        # silently mutate (`packages/spine/reasons.py`, and its driven
        # witness `test_the_operators_words_are_sealed_exactly_as_typed`).
        psql("INSERT INTO spine.send_freeze_episodes"
             " (scope, tenant_id, action, actor_ref, reason) VALUES"
             f" ('tenant', '{TENANT}', 'unfrozen', 'dean-rivera',"
             " 'the pump repair is confirmed' || U&'\\200b');", tenant=TENANT)
        kept = psql("SELECT (reason = 'the pump repair is confirmed'"
                    " || U&'\\200b') FROM spine.send_freeze_episodes"
                    " WHERE action = 'unfrozen' AND reason LIKE"
                    " 'the pump repair is confirmed%';", tenant=TENANT)
        assert kept.strip() == "t", \
            ("the operator's words were EDITED on the way to the seal: "
             f"byte-equality returned {kept!r} (expected exactly the typed "
             "sentence + the U+200B, sealed as typed)")
        print(f"• 0107: a stated line must be VISIBLE — "
              f"{len(visible_class)} probes — every column of the class refused an "
              f"all-invisible value BY ITS OWN CONSTRAINT NAME (U+200B, "
              f"U+3000, U+FEFF, U+00AD), and a real sentence carrying a "
              f"zero-width character is still sealed byte for byte")

        # 11c · 0109 — A STATED LINE MAY NOT REVERSE ITSELF.
        #
        # 0107's clause (2) refuses what BREAKS a line and admitted what
        # REORDERS one: `U+202E` RIGHT-TO-LEFT OVERRIDE reverses every
        # character after it, so `'stopping sends' || U&'\202E' || 'detacnuf'`
        # renders backwards on the standing row beside the name of the human
        # the record says typed it. MEASURED on the shipped chain 0001-0108
        # before 0109 existed: the predicate answered TRUE and the INSERT into
        # `send_freeze_episodes` — the append-only record of the gravest
        # switch — SUCCEEDED. The value ALONE was always refused (clause (1)
        # strips the whole Cf class); the value INSIDE a visible sentence is
        # the shape a forgery takes, and it is what this probe drives.
        psql("INSERT INTO spine.send_freeze_episodes"
             " (scope, tenant_id, action, actor_ref, reason) VALUES"
             f" ('tenant', '{TENANT}', 'frozen', 'dean-rivera',"
             " 'stopping sends' || U&'\\202E' || 'detacnuf');",
             tenant=TENANT, expect_fail=True,
             named="send_freeze_episodes_reason_is_visible")
        # …and the BIDI MARKS are still admitted, deliberately: U+200F RLM
        # gives one character a direction and reorders no run, and refusing it
        # would refuse lawful bidirectional writing to catch nothing 0109 is
        # about. Refuse or accept — and say which, out loud.
        psql("INSERT INTO spine.send_freeze_episodes"
             " (scope, tenant_id, action, actor_ref, reason) VALUES"
             f" ('tenant', '{TENANT}', 'unfrozen', 'dean-rivera',"
             " 'the main is capped' || U&'\\200F' || ' and tested');",
             tenant=TENANT)
        print("• 0109: a stated line may not REVERSE itself — the "
              "append-only record of the gravest switch refuses a "
              "U+202E-inside-a-visible-line reason BY ITS 0107 CONSTRAINT "
              "NAME (the function is replaced; the constraints follow it), "
              "and a bidi MARK is still admitted")

        # 12 · THE ANTI-WITNESS — what a tenant CANNOT see, read from
        # ROWS, over EVERY relation in EVERY non-system schema.
        #
        # Four doors taught one lesson, and this is it: every guard in
        # this leg was a textual pin on a catalog artifact, and each was
        # defeated by something the artifact does not encode. A policy
        # COUNT did not encode the predicate. `qual` did not encode the
        # write rule. `prosrc` did not encode name resolution. And every
        # check above shares one blind spot by construction — they all
        # ask the schema to describe itself, and read only the two
        # schemas they were told to look in.
        #
        # So this asks nothing. It plants ONE canary string in campus
        # TWO's data and then, as the app role holding campus ONE's
        # context, looks for it in every table, partitioned parent, view
        # and materialized view that exists — whatever schema it lives
        # in, whatever mechanism was supposed to protect it. A wide-open
        # policy in a new schema, a view without `security_invoker`, a
        # partitioned parent with RLS never enabled: all of them are the
        # same failure here, and none of them can hide behind a catalog
        # that says the right thing.
        #
        # The vacuity guard comes FIRST: campus TWO must actually SEE
        # its own canary, or "campus ONE cannot see it" proves only that
        # nothing was written.
        assert psql(f"SELECT count(*) FROM spine.reports WHERE content_text"
                    f" = '{CANARY}';", tenant=T2, user="spine_app") == "1", \
            "the canary must be visible to its OWN tenant, or this probe " \
            "proves only that the INSERT failed"
        rels = psql(
            "SELECT n.nspname || '.' || quote_ident(c.relname)"
            " FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace"
            " WHERE c.relkind IN ('r','p','v','m','f')"
            "   AND n.nspname NOT IN ('pg_catalog','information_schema')"
            "   AND n.nspname NOT LIKE 'pg\\_%';")
        leaks, unreadable = [], 0
        for rel in rels.splitlines():
            probe = (f"SELECT count(*) FROM {rel} t"
                     f" WHERE t::text LIKE '%{CANARY}%';")
            for label, ctx in (("campus ONE", TENANT), ("no context", None)):
                p = run("docker", "exec", "-i", CONTAINER, "psql", "-U",
                        "spine_app", "-d", "spine", "-v", "ON_ERROR_STOP=1",
                        "-qtA", "-f", "-", check=False,
                        stdin=((f"SET app.tenant_id = '{ctx}';\n" if ctx
                                else "") + probe).encode())
                if p.returncode != 0:
                    unreadable += 1          # cannot read ⇒ cannot leak
                elif p.stdout.decode().strip() not in ("0", ""):
                    leaks.append(f"{rel} → {label}")
        if leaks:
            print("db-apply: ✗ ANTI-WITNESS: one tenant's data is readable "
                  "by another (or with no context at all):", leaks)
            return 1
        print(f"• anti-witness: campus TWO's canary is invisible from campus "
              f"ONE and from no-context across ALL {len(rels.splitlines())} "
              f"relations in every non-system schema "
              f"({unreadable} ungranted to the app role, so unreadable by "
              f"it) — read from ROWS, not from the schema's own account "
              f"of itself")

        # ── 0113: the tenth cause floors the queue (D-135 door F1) ──
        # The §5.1a(iv) floor view was re-stated with `card_deadline`
        # in its guarded outage clause. Re-witnessed LIVE, both ways:
        # the widened law floors, and the guard it rode in under still
        # holds (an ungated card_deadline does not floor).
        CD1 = "00000000-0000-4000-8000-000000000113"
        CD2 = "00000000-0000-4000-8000-000000000114"
        for cd in (CD1, CD2):
            psql(f"INSERT INTO spine.cards (tenant_id, card_id) VALUES "
                 f"('{TENANT}', '{cd}');", tenant=TENANT)
            psql("INSERT INTO spine.reports (tenant_id, card_id, "
                 "source_channel, verification_tier, shield_level, "
                 "content_text, provenance, intake_priority) VALUES "
                 f"('{TENANT}', '{cd}', 'member_web', 'unverified', "
                 "'elevated', 'floor probe', '{}', 'normal');",
                 tenant=TENANT)
        psql("INSERT INTO spine.event_staging (tenant_id, card_id, "
             "literal, payload) VALUES "
             f"('{TENANT}', '{CD1}', 'understand.pipeline_degraded', "
             "'{\"cause\": [\"card_deadline\"], "
             "\"gated_at_u1\": true, \"steps_degraded\": []}');",
             tenant=TENANT)
        psql("INSERT INTO spine.event_staging (tenant_id, card_id, "
             "literal, payload) VALUES "
             f"('{TENANT}', '{CD2}', 'understand.pipeline_degraded', "
             "'{\"cause\": [\"card_deadline\"], "
             "\"gated_at_u1\": false, \"steps_degraded\": []}');",
             tenant=TENANT)
        assert psql("SELECT degraded::text FROM spine.card_triage_signals"
                    f" WHERE card_id = '{CD1}';", tenant=TENANT) == "true", \
            "0113's law does not hold: a gated card_deadline abstention " \
            "did NOT floor — the first cards of a hang outage are " \
            "unprotected again (the D-135 door's F1)"
        assert psql("SELECT degraded::text FROM spine.card_triage_signals"
                    f" WHERE card_id = '{CD2}';", tenant=TENANT) == "false", \
            "0113 over-widened: an UNGATED card_deadline floored — the " \
            "gated/half-DAG guard its siblings carry did not survive " \
            "the re-statement"
        print("• 0113: card_deadline floors gated (true) and honors the "
              "guard ungated (false) — the widened §5.1a(iv) law holds "
              "live")
        probe_0133_native_refusal_reaches_triage()

        # ── 0115: the clock over waiting (floor 4's engine) ──
        # THREE re-witnesses. (1) The widened typed CHECK is still a
        # constraint on BOTH new arms, in both failure shapes — a
        # mistyped value and a typo'd key (0068's NULL-admits lesson).
        psql("INSERT INTO spine.send_policy (policy_key, value, ratified_by,"
             " ratified_at) VALUES ('approval_escalation',"
             " '{\"urgent_minutes\": \"soon\", \"routine_minutes\": 240}',"
             " 'probe', '2026-08-27');",
             user="postgres", expect_fail=True,
             named="send_policy_value_is_typed")
        psql("INSERT INTO spine.send_policy (policy_key, value, ratified_by,"
             " ratified_at) VALUES ('waiting_card_escalation',"
             " '{\"minute\": 240}', 'probe', '2026-08-27');",
             user="postgres", expect_fail=True,
             named="send_policy_value_is_typed")
        # (2) stale_blocks_terminals: a card carrying an OPEN escalation
        # cannot reach any terminal — floor 4's wall, at the store.
        SP1 = "00000000-0000-4000-8000-000000000115"
        psql(f"INSERT INTO spine.cards (tenant_id, card_id, base, "
             f"stale_pending) VALUES ('{TENANT}', '{SP1}', "
             "'triage_review', true);", tenant=TENANT)
        psql(f"UPDATE spine.cards SET base = 'closed_not_campus' "
             f"WHERE tenant_id = '{TENANT}' AND card_id = '{SP1}';",
             tenant=TENANT, expect_fail=True,
             named="stale_blocks_terminals")
        # ...and answering the clock frees it: the same terminal write
        # succeeds once stale_pending clears (the law blocks the QUIET
        # veto, never the answered one).
        psql(f"UPDATE spine.cards SET stale_pending = false "
             f"WHERE tenant_id = '{TENANT}' AND card_id = '{SP1}';",
             tenant=TENANT)
        psql(f"UPDATE spine.cards SET base = 'closed_not_campus' "
             f"WHERE tenant_id = '{TENANT}' AND card_id = '{SP1}';",
             tenant=TENANT)
        # (3) a resolution is NAMED and REASONED, all-or-none: a
        # resolved_at with no resolver, and one with no note, both die.
        psql("INSERT INTO spine.escalation_tasks (tenant_id, card_id, "
             f"kind, resolved_at) VALUES ('{TENANT}', '{SP1}', "
             "'probe', now());",
             tenant=TENANT, expect_fail=True,
             named="escalation_resolution_is_named")
        psql("INSERT INTO spine.escalation_tasks (tenant_id, card_id, "
             f"kind, resolved_at, resolved_by) VALUES ('{TENANT}', "
             "'" + SP1 + "', 'probe', now(), 'dean-probe');",
             tenant=TENANT, expect_fail=True,
             named="escalation_resolution_is_named")
        print("• 0115: the widened policy CHECK refuses both new arms both "
              "ways · a stale card cannot close until the clock is "
              "answered (and closes cleanly after) · a resolution is "
              "named and reasoned all-or-none — floor 4's engine holds "
              "live")

        # ── 0116: the role that RLS binds (Q8's ruled arc begins) ──
        # THE FIRST LIVE PROOF, EVER, that isolation holds on a role the
        # app can become. Every prior RLS witness used a probe role a
        # test minted; the shipped connection was superuser and FORCE RLS
        # was inert on it — the Movement-3 census measured exactly that.
        # Four probes: the row EXISTS (control, bypassing role) · the
        # right campus READS it as spine_app · the WRONG campus reads
        # ZERO rows as spine_app · the wrong campus's WRITE is refused by
        # the policy itself.
        OT = "00000000-0000-4000-8000-000000000116"
        SP2 = "00000000-0000-4000-8000-000000000117"
        psql(f"INSERT INTO spine.tenants (tenant_id, slug, display_name, "
             f"synthetic) VALUES ('{OT}', 'other-campus-0116', "
             "'Other Campus 0116', true);", user="postgres")
        psql(f"INSERT INTO spine.cards (tenant_id, card_id) VALUES "
             f"('{TENANT}', '{SP2}');", tenant=TENANT)
        assert psql(f"SELECT count(*) FROM spine.cards WHERE card_id = "
                    f"'{SP2}';", user="postgres") == "1",             "0116 control failed: the probe card does not exist at all"
        assert psql(f"SET ROLE spine_app; SELECT count(*) FROM spine.cards "
                    f"WHERE card_id = '{SP2}';", tenant=TENANT) == "1",             "0116: spine_app cannot read its OWN campus's row — the "             "grants are wrong and the app role is blind, which would "             "ship as a silent empty campus"
        assert psql(f"SET ROLE spine_app; SELECT count(*) FROM spine.cards "
                    f"WHERE card_id = '{SP2}';", tenant=OT) == "0",             "0116: RLS DOES NOT BIND on spine_app — a foreign campus "             "read another campus's card on the role the app will "             "connect as; isolation is still convention"
        psql(f"SET ROLE spine_app; INSERT INTO spine.cards (tenant_id, "
             f"card_id) VALUES ('{TENANT}', "
             "'00000000-0000-4000-8000-000000000118');",
             tenant=OT, expect_fail=True,
             named="row-level security policy")
        print("• 0116: RLS BINDS on spine_app — proven live for the first "
              "time: the right campus reads, the wrong campus reads ZERO "
              "rows, and a cross-campus write is refused by the policy "
              "itself. Isolation is the database's now, not convention.")

        # ── 0118: the window hour came, as the 0115 seeds promised ──
        # Both clock rows must be VERSION 2 (the seeds' own promise: "his
        # number at the window hour supersedes by a version-2 row"), the
        # ratified_by must carry his 2026-08-28 word, and the VALUES must
        # be byte-stable — the sitting moved the authority, not the
        # numbers.
        for key, want_val in (
                ("approval_escalation",
                 '{"urgent_minutes": 30, "routine_minutes": 240}'),
                ("waiting_card_escalation", '{"minutes": 240}')):
            got = psql(
                f"SELECT version || '|' || (value::text = "
                f"'{want_val}'::jsonb::text) || '|' || "
                f"(ratified_by LIKE 'founder RATIFIED 2026-08-28%') "
                f"FROM spine.send_policy WHERE policy_key = '{key}';",
                user="postgres")
            assert got == "2|true|true", (
                f"0118: {key} is {got!r}, not the promised version-2 row "
                "with his word and unmoved values — the window hour's "
                "record is wrong")
        print("• 0118: the window hour came — both clock rows are the "
              "version-2 rows 0115 promised: his word, his authority, "
              "the numbers unmoved.")

        # ── 0119: the campus window — his numbers, typed at the CHECK ──
        psql("INSERT INTO spine.send_policy (policy_key, value, "
             "ratified_by, ratified_at) VALUES ('campus_window', "
             "'{\"open_local\": \"8am\", \"close_local\": \"18:00\", "
             "\"days\": \"weekdays\"}', 'probe', '2026-08-28');",
             expect_fail=True, named="send_policy_value_is_typed")
        psql("INSERT INTO spine.send_policy (policy_key, value, "
             "ratified_by, ratified_at) VALUES ('campus_window', "
             "'{\"open_local\": \"08:00\", \"close_local\": \"18:00\", "
             "\"days\": \"sundays\"}', 'probe', '2026-08-28');",
             expect_fail=True, named="send_policy_value_is_typed")
        got = psql("SELECT (value->>'open_local') || '-' || "
                   "(value->>'close_local') || '|' || (value->>'days') "
                   "|| '|' || (ratified_by LIKE 'founder RULED 2026-08-28%') "
                   "FROM spine.send_policy WHERE policy_key = "
                   "'campus_window';", user="postgres")
        assert got == "08:00-18:00|weekdays|true", (
            f"0119: the campus_window row is {got!r}, not his ruled "
            "numbers under his word")
        print("• 0119: the campus window is HIS — 08:00-18:00 weekdays "
              "typed at the CHECK (a malformed hour and an unmodelled "
              "days word both refuse), the row under his ruling's word.")

        # ── 0120: the page lane — both widened laws re-witnessed ──
        # (a) the typed CHECK's new oncall_page_ack arm refuses a
        # malformed value exactly as its ten siblings do.
        psql("INSERT INTO spine.send_policy (policy_key, value, "
             "ratified_by, ratified_at) VALUES ('oncall_page_ack', "
             "'{\"minutes\": \"thirty\"}', 'probe', '2026-08-28');",
             expect_fail=True, named="send_policy_value_is_typed")
        # (b) card_scope after its widening: a card-free page seal
        # WITHOUT its scope key refuses…
        psql("INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
             "actor_type, actor_ref, payload, canonical_bytes, row_hash) "
             f"VALUES ('{TENANT}', 999901, NULL, 'page.sent', "
             "'system_job', 'probe', '{\"x\": 1}', "
             "'\\x00'::bytea, '\\x00'::bytea);",
             expect_fail=True, named="card_scope", user="postgres")
        # …and a card-free literal OUTSIDE the enumerated list still
        # refuses even WITH a scope key — the widening admitted three
        # named words, not the wall.
        psql("INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
             "actor_type, actor_ref, payload, canonical_bytes, row_hash) "
             f"VALUES ('{TENANT}', 999902, NULL, 'notice.approved', "
             "'system_job', 'probe', '{\"scope\": \"system\"}', "
             "'\\x00'::bytea, '\\x00'::bytea);",
             expect_fail=True, named="card_scope", user="postgres")
        got = psql("SELECT (value->>'minutes') || '|' || "
                   "(ratified_by LIKE 'BORROWED INTERIM%') "
                   "FROM spine.send_policy WHERE policy_key = "
                   "'oncall_page_ack';", user="postgres")
        assert got == "30|true", (
            f"0120: the oncall_page_ack row is {got!r}, not the named "
            "30-minute borrow awaiting his version-2")
        print("• 0120: the page lane's two widened laws hold — the ack "
              "clock typed at the CHECK, card_scope admitting exactly "
              "the three ratified page words card-free (scope required) "
              "and nothing else, the seeded clock a NAMED borrow.")

        # ── 0121: the high-need arm — the subject CHECK re-witnessed ──
        psql("INSERT INTO spine.pages (tenant_id, subject_kind, "
             "subject_id, contact_ref, channel, ack_deadline) "
             f"VALUES ('{TENANT}', 'bogus_kind', gen_random_uuid(), "
             "'probe', 'seam', now() + interval '30 minutes');",
             expect_fail=True, named="pages_subject_kind_check",
             user="postgres")
        print("• 0121: its historical subject addition remains — the high-need "
              "arm was the third incumbent class (under his 'Both, "
              "staged' ruling), a bogus kind refused by name.")

        # ── 0122: the assign forks — the three re-stated laws re-witnessed ──
        # (a) the widened state CHECK still refuses a state outside its
        # four words, by its own name.
        acard = psql("INSERT INTO spine.cards (tenant_id) VALUES "
                     f"('{TENANT}') RETURNING card_id;", tenant=TENANT)
        psql("INSERT INTO spine.assignment_states (tenant_id, card_id, "
             f"state, assignee_ref, assigned_by, assigned_at, ack_deadline)"
             f" VALUES ('{TENANT}', '{acard}', 'bogus_state', 'seat-a', "
             "'probe', now(), now() + interval '30 minutes');",
             expect_fail=True, named="assignment_states_state_check",
             tenant=TENANT)
        # (b) the by-column's both-or-neither: an ack closer with no ack
        # time refuses at the new CHECK's own name (the isolating half —
        # a time with no closer would also trip the 0049 state CHECKs).
        psql("INSERT INTO spine.assignment_states (tenant_id, card_id, "
             f"state, assignee_ref, assigned_by, assigned_at, ack_deadline,"
             f" acknowledged_by) VALUES ('{TENANT}', '{acard}', 'assigned',"
             " 'seat-a', 'probe', now(), now() + interval '30 minutes', "
             "'probe');",
             expect_fail=True, named="assignment_states_ack_is_named",
             tenant=TENANT)
        # (c) the ratified pair is in the closed table.
        got = psql("SELECT count(*) FROM spine.event_literals WHERE "
                   "literal IN ('assign.reassigned', "
                   "'assign.acknowledged_on_behalf');")
        assert got == "2", (
            f"0122: the assign forks' ratified pair is {got!r}/2 in "
            "spine.event_literals")
        # (d) ONE OPEN PER CARD, both halves: a 'reassigned' history row
        # and a live 'assigned' row coexist (a reassignment's shape at
        # rest — the swap's whole point), while a SECOND open row still
        # refuses at the partial unique's own name.
        psql("INSERT INTO spine.assignment_states (tenant_id, card_id, "
             f"state, assignee_ref, assigned_by, assigned_at, ack_deadline)"
             f" VALUES ('{TENANT}', '{acard}', 'reassigned', 'seat-a', "
             "'probe', now(), now() + interval '30 minutes'), "
             f"('{TENANT}', '{acard}', 'assigned', 'seat-b', 'probe', "
             "now(), now() + interval '30 minutes');", tenant=TENANT)
        psql("INSERT INTO spine.assignment_states (tenant_id, card_id, "
             f"state, assignee_ref, assigned_by, assigned_at, ack_deadline)"
             f" VALUES ('{TENANT}', '{acard}', 'assigned', 'seat-c', "
             "'probe', now(), now() + interval '30 minutes');",
             expect_fail=True, named="assignment_one_open_per_card",
             tenant=TENANT)
        print("• 0122: the assign forks' laws hold — four states and no "
              "fifth (refused by name), the ack closer travels with its "
              "time, both ratified words seated, one OPEN assignment per "
              "card with 'reassigned' history lawfully beside it.")

        # ── 0123: the supersession word — seated, and card-scoped ──
        # (a) the word is minted in the namespace its sibling already
        # holds, at this act's own version.
        assert psql("SELECT namespace || '/' || added_version FROM"
                    " spine.event_literals WHERE literal ="
                    " 'claim.reratified';", user="postgres") == \
            "claim/v1-supersession", \
            "0123: the supersession word is not seated in `claim` at its " \
            "own version — a literal nobody minted cannot be sealed"
        # (b) it carries the ruling that authorized it AND the pointer law
        # the whole act turns on (`seq`, never `event_id`).
        note = psql("SELECT note FROM spine.event_literals WHERE literal ="
                    " 'claim.reratified';", user="postgres")
        for anchor in ("2026-08-29", "supersedes_seq", "never event_id"):
            assert anchor in note, (
                f"0123: the supersession word's note is missing {anchor!r} "
                "— the word must carry its ruling and its pointer law")
        # (c) `claim.*` is NOT one of 0002's four card-free namespaces, so
        # a card-free seal of this word is refused by the store's own
        # CHECK — the same probe 0094/0095 run for `restore_reach.*`. A
        # supersession with no card is a record of nobody's verdict.
        psql("INSERT INTO spine.events (tenant_id, seq, literal, actor_type,"
             " actor_ref, payload, canonical_bytes, row_hash) VALUES"
             f" ('{TENANT}', 943, 'claim.reratified', 'human',"
             " 'harness', '{}', '\\x00', '\\x00');",
             tenant=TENANT, user="spine_app", expect_fail=True,
             named="card_scope")
        print("• 0123: the supersession word (founder 2026-08-29, his "
              "ruling on the road walk's F-T1) is seated in `claim` with "
              "its ruling and its `seq`-not-`event_id` pointer law, and "
              "REFUSED a card-free seal by card_scope.")

        probe_0131_staged_event_is_kept()  # before 0127's: see its docstring
        probe_0127_governed_handoff()
        probe_page_delivery_word()  # PG-1: card_scope's newest widening
        probe_page_escalation_word()  # PG-2: card_scope and backup clock
        probe_0135_ri_rechecks()
        probe_0137_operator_roles()
        probe_0138_role_zone_name()
        probe_0158_app_assumes_console_reader()
        probe_stopped_beat_pages()
        run_migration_probes(psql)

        print("db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL")
        return 0
    finally:
        run("docker", "rm", "-f", "-v", CONTAINER, check=False, timeout=30)


if __name__ == "__main__":
    raise SystemExit(main())
