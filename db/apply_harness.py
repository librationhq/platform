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

import collections
import hashlib
import json
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent
MIGRATIONS = sorted((ROOT / "migrations").glob("*.sql"))
#: schema-qualified (slice-4 door O-4): a same-named table in another schema
#: can never ride the exemption.
GLOBALS = {
    "activation.global_source_epoch",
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
#: stack-true image (D-002: pgvector rides the spine); already local from the
#: RESEARCH §S11 PG18 spike, so no network pull on the build machine.
IMAGE = "pgvector/pgvector:pg18"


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


def psql(sql: str, *, expect_fail: bool = False, tenant: str | None = None,
         user: str = "postgres", named: str | None = None) -> str:
    """Run SQL in the scratch container. `named` (door N-2): on an expected
    refusal, the refusing constraint/mechanism's NAME must appear in stderr —
    a probe that is refused for a different reason than it claims is an empty
    witness (the F-1 lesson, made structural)."""
    if tenant:
        sql = f"SET app.tenant_id = '{tenant}';\n" + sql
    p = run("docker", "exec", "-i", CONTAINER, "psql", "-U", user,
            "-d", "spine", "-v", "ON_ERROR_STOP=1", "-qtA", "-f", "-",
            stdin=sql.encode(), check=False)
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
    return p.stdout.decode().strip()




# ── Q92 R2: THE ONE ADMITTED SECURITY DEFINER ──────────────────────────────
# The founder's release of 2026-10-11 selected Q92 R2's first option: the
# policy of `DEFINER-GATE-POLICY-PROPOSAL.r1.md` (31,931 B, sha256
# 009b55920d9ce2a7285853ca71b370c22d111a6734a5b4a57d4fefd54362fd1c),
# conditions D1–D6 (D7 is the review that follows this code). Step 3b still
# refuses every user SECURITY DEFINER. This admits ONE shape and no class:
# the STORE's epoch-only invalidation hook `activation.invalidate_owned_source()`,
# and only when the frozen 0129 is in the migration set AND every catalogue
# condition below holds at the post-apply snapshot. A name match earns
# nothing. The hook must have no overload in `activation` and no same-name
# definer anywhere, carry its reviewed body byte for byte, belong to its
# isolated role, hold exactly its finite privileges, rest on counters of
# exactly 0129's shape, and be attached exactly where 0129 attaches it.
#   0129 absent  ⇒ inert: every user definer is refused exactly as before.
#   0129 present ⇒ the hook is REQUIRED: absent or failing any condition, the
#                  composition is refused even when no other definer exists.
# A green admission says these finite conditions held at that snapshot. It
# says nothing about a hostile superuser (this file's docstring) or about the
# hook's runtime behaviour, which is the native witness's to observe.
# D4's RLS clause (campus_control's ENABLE/FORCE RLS with the exact tenant
# USING/WITH CHECK) is not re-checked here. Step 3 holds ENABLE/FORCE and a
# policy for every non-global table before this step, and step 3b's policy
# check, which runs right after it, holds every policy to TENANT_QUAL on read
# and write. The admission line says so by name.

#: Policy step 1: the frozen source this exception was reviewed against.
#: That is `f62e42663bb8…:db/migrations/0129_notification_activation_store.sql`,
#: blob 5b57dd3552b7…, 56,040 B. A changed 0129 comes back as a NEW policy
#: candidate; it can never re-hash its own exception.
STORE_MIGRATION = "0129_notification_activation_store.sql"
STORE_MIGRATION_SHA256 = (
    "93465f2498a932df8b4fecf40396e8bed6630348a52b647109b18c7950b09330")
STORE_HOOK = "invalidate_owned_source"
STORE_INVALIDATOR = "spine_activation_invalidator"
STORE_REGISTRAR = "spine_activation_registrar"
#: D1/D6: the one configuration each of the five functions carries. That is
#: exactly one search_path entry, and no row_security or any other setting.
STORE_CONFIG = ["search_path=pg_catalog, pg_temp"]

# D1: each expected prosrc is cut from the 0129 bytes above by one rule: the
# bytes after the first `$$` that follows `CREATE FUNCTION <name>`, up to the
# next `$$`. Both markers are excluded and nothing is trimmed or normalized.
# These are the gate's OWN constants. They are never read back from the
# installed function, a schema_migrations row, or a file on disk.

#: 0129 lines 501-574: 5231 B, sha256 ef313536288e4a259771929a2a57a9335b083ed791b0fe8d0eab193451e460f8
STORE_HOOK_BODY = """
DECLARE v_effective oid; v_tenant uuid; v_row_tenant uuid; v_global boolean:=false;
    v_changed boolean:=false; v_role text; v_old jsonb; v_new jsonb;
BEGIN
 IF TG_LEVEL<>'ROW' OR TG_WHEN<>'AFTER' OR TG_OP NOT IN ('INSERT','UPDATE','DELETE')
   OR TG_RELID NOT IN ('spine.tenants'::regclass,'spine.operators'::regclass,'spine.notices'::regclass,
     'spine.approval_tokens'::regclass,'spine.tenant_send_freeze'::regclass,'spine.send_policy'::regclass) THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
 v_role:=current_setting('role');
 v_effective:=CASE WHEN v_role='none' THEN session_user::regrole::oid ELSE v_role::regrole::oid END;
 IF v_effective <> 'spine_app'::regrole::oid AND v_effective IS DISTINCT FROM
    (SELECT n.nspowner FROM pg_catalog.pg_namespace n WHERE n.nspname='activation') THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
 BEGIN v_tenant:=spine.current_tenant(); EXCEPTION WHEN invalid_text_representation THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END;
 IF v_tenant IS NULL THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END IF;
 IF TG_OP<>'INSERT' THEN v_old:=to_jsonb(OLD); END IF;
 IF TG_OP<>'DELETE' THEN v_new:=to_jsonb(NEW); END IF;
 IF TG_RELID='spine.send_policy'::regclass THEN
   v_global:=true;
   IF TG_OP='UPDATE' THEN
     IF (v_old->>'policy_key') NOT IN ('global_send_freeze','blast_radius_cap')
       AND (v_new->>'policy_key') NOT IN ('global_send_freeze','blast_radius_cap') THEN RETURN NEW; END IF;
     IF v_old->'policy_key' IS DISTINCT FROM v_new->'policy_key' THEN
       RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
     v_changed:=(v_old->'value',v_old->'version') IS DISTINCT FROM (v_new->'value',v_new->'version');
   ELSE
     v_changed:=coalesce(v_new->>'policy_key',v_old->>'policy_key') IN ('global_send_freeze','blast_radius_cap');
   END IF;
 ELSE
   v_row_tenant:=coalesce((v_new->>'tenant_id')::uuid,(v_old->>'tenant_id')::uuid);
   IF v_row_tenant IS DISTINCT FROM v_tenant OR (TG_OP='UPDATE' AND v_old->'tenant_id' IS DISTINCT FROM v_new->'tenant_id') THEN
     RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END IF;
   IF TG_RELID='spine.tenants'::regclass THEN
     IF TG_OP<>'UPDATE' THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
     v_changed:=(v_old->'synthetic',v_old->'timezone') IS DISTINCT FROM (v_new->'synthetic',v_new->'timezone');
   ELSIF TG_RELID='spine.operators'::regclass THEN
     v_changed:=TG_OP<>'UPDATE' OR (v_old->'tenant_id',v_old->'operator_id',v_old->'active',v_old->'display_name')
       IS DISTINCT FROM (v_new->'tenant_id',v_new->'operator_id',v_new->'active',v_new->'display_name');
   ELSIF TG_RELID='spine.notices'::regclass THEN
     IF TG_OP<>'UPDATE' THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
     v_changed:=(v_old->'approval_id',v_old->'card_id',v_old->'template_release',v_old->'template_id',v_old->'template_slots',
       v_old->'instruction',v_old->'urgency',v_old->'safety_adjacent',v_old->'harm_correction',v_old->'expiry') IS DISTINCT FROM
       (v_new->'approval_id',v_new->'card_id',v_new->'template_release',v_new->'template_id',v_new->'template_slots',
        v_new->'instruction',v_new->'urgency',v_new->'safety_adjacent',v_new->'harm_correction',v_new->'expiry');
     IF v_old->'state' IS DISTINCT FROM v_new->'state'
       AND (v_old->>'state',v_new->>'state') NOT IN (('approved','dispatching'),('dispatching','notice_active'))
       AND EXISTS(SELECT 1 FROM activation.campus_control x WHERE x.tenant_id=v_tenant) THEN
       -- Conservative source fence for every other state change; never revive.
       v_changed:=true;
     END IF;
   ELSIF TG_RELID='spine.approval_tokens'::regclass THEN
     IF coalesce(v_old->>'kind','')='case' OR coalesce(v_new->>'kind','')='case' THEN
       v_changed:=TG_OP<>'UPDATE' OR (v_old->'tenant_id',v_old->'token_id',v_old->'approval_id',v_old->'kind',v_old->'digest',v_old->'revoked_at')
         IS DISTINCT FROM (v_new->'tenant_id',v_new->'token_id',v_new->'approval_id',v_new->'kind',v_new->'digest',v_new->'revoked_at');
     END IF;
   ELSIF TG_RELID='spine.tenant_send_freeze'::regclass THEN
     v_changed:=TG_OP<>'UPDATE' OR (v_old->'tenant_id',v_old->'frozen',v_old->'version')
       IS DISTINCT FROM (v_new->'tenant_id',v_new->'frozen',v_new->'version');
   END IF;
 END IF;
 IF v_changed THEN
   IF v_global THEN
     UPDATE activation.global_source_epoch SET epoch=epoch+1 WHERE singleton=1;
     IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MISSING_BINDING'; END IF;
   ELSE
     -- Absent control is deliberately not auto-provisioned. Fixture sources may
     -- be prepared before the owner provisions their zero-authority control.
     UPDATE activation.campus_control SET source_epoch=source_epoch+1 WHERE tenant_id=v_tenant;
   END IF;
 END IF;
 IF TG_OP='DELETE' THEN RETURN OLD; END IF; RETURN NEW;
END """

#: 0129 lines 226-227: 96 B, sha256 2c8c938b591739da8c477e4b8c34a98c5f86185646e8ff1372ff30e1563df303
STORE_REFUSE_BODY = """ BEGIN
 RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END """

#: 0129 lines 229-234: 459 B, sha256 ca15093f57f9c31cf1ef55c348ad776a1afb19cde78caba85574cbc6e59bc81f
STORE_CONTROL_INSERT_BODY = """ BEGIN
 IF current_user::regrole::oid IS DISTINCT FROM (SELECT n.nspowner FROM pg_catalog.pg_namespace n WHERE n.nspname='activation')
   OR NEW.source_epoch IS DISTINCT FROM 0 OR NEW.authority_revision IS DISTINCT FROM 0
   OR NEW.last_act_id IS NOT NULL OR NEW.last_act_digest IS NOT NULL OR NEW.activation_lock_guard IS DISTINCT FROM true THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
 RETURN NEW; END """

#: 0129 lines 236-240: 340 B, sha256 75ef358d08482c13904f9ea9ca72284627c829deeae643768428deec798bd2c7
STORE_GLOBAL_UPDATE_BODY = """ BEGIN
 IF current_user <> 'spine_activation_invalidator' OR NEW.singleton IS DISTINCT FROM OLD.singleton
   OR NEW.activation_lock_guard IS DISTINCT FROM OLD.activation_lock_guard OR NEW.epoch IS DISTINCT FROM OLD.epoch+1 THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
 RETURN NEW; END """

#: 0129 lines 242-261: 1480 B, sha256 10d855dab82bd2a27b78e9a9a7ac39a6f9f4f25d2a747845f51aa57118cdaf62
STORE_CONTROL_UPDATE_BODY = """ DECLARE a activation.notice_acts;
BEGIN
 IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id OR NEW.activation_lock_guard IS DISTINCT FROM OLD.activation_lock_guard THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
 IF current_user='spine_activation_invalidator' THEN
   IF NEW.source_epoch IS DISTINCT FROM OLD.source_epoch+1 OR NEW.authority_revision IS DISTINCT FROM OLD.authority_revision
     OR NEW.last_act_id IS DISTINCT FROM OLD.last_act_id OR NEW.last_act_digest IS DISTINCT FROM OLD.last_act_digest THEN
     RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
 ELSE
   IF current_user <> 'spine_activation_registrar' OR NEW.source_epoch IS DISTINCT FROM OLD.source_epoch
     OR NEW.authority_revision IS DISTINCT FROM OLD.authority_revision+1 THEN
     RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
   SELECT x.* INTO a FROM activation.notice_acts x WHERE x.tenant_id=OLD.tenant_id AND x.act_id=NEW.last_act_id;
   IF NOT FOUND OR a.expected_revision IS DISTINCT FROM OLD.authority_revision OR a.revision IS DISTINCT FROM NEW.authority_revision
     OR a.act_digest IS DISTINCT FROM NEW.last_act_digest
     OR a.previous_digest IS DISTINCT FROM coalesce(OLD.last_act_digest,decode(repeat('00',32),'hex')) THEN
     RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
 END IF;
 RETURN NEW;
END """

#: D1: name → (SECURITY DEFINER?, expected prosrc). Each must exist exactly
#: once in `activation` (no overload), with no same-name SECURITY DEFINER
#: anywhere, and be a plain zero-argument plpgsql function returning
#: pg_catalog.trigger with STORE_CONFIG. A same-name invoker in another
#: schema is outside D1. Only the hook is a definer. The four guards are the
#: invoker functions D4 attaches. The proposal's table lists three; the
#: insert guard is D4's fourth attached guard and is held to the same rule.
#: Each body's sha256 is on its `#:` line above.
STORE_FUNCTIONS = {
    STORE_HOOK: (True, STORE_HOOK_BODY),
    "refuse_mutation": (False, STORE_REFUSE_BODY),
    "control_before_insert": (False, STORE_CONTROL_INSERT_BODY),
    "global_epoch_before_update": (False, STORE_GLOBAL_UPDATE_BODY),
    "control_before_update": (False, STORE_CONTROL_UPDATE_BODY),
}
STORE_COUNTERS = ("activation.global_source_epoch", "activation.campus_control")
#: D5 (0129:618–636): exactly these six attachments of the hook and no
#: other attachment of it anywhere. Each is AFTER · ROW · ENABLE ALWAYS,
#: with no WHEN and no arguments: (relation, trigger, events, UPDATE OF).
STORE_SOURCE_ATTACHMENTS = (
    ("spine.tenants", "activation_tenant_source", ("UPDATE",),
     ("synthetic", "timezone")),
    ("spine.operators", "activation_operator_source",
     ("INSERT", "DELETE", "UPDATE"),
     ("tenant_id", "operator_id", "active", "display_name")),
    ("spine.notices", "activation_notice_source", ("UPDATE",),
     ("approval_id", "card_id", "template_release", "template_id",
      "template_slots", "instruction", "urgency", "safety_adjacent",
      "harm_correction", "expiry", "state")),
    ("spine.approval_tokens", "activation_case_source",
     ("INSERT", "DELETE", "UPDATE"),
     ("tenant_id", "token_id", "approval_id", "kind", "digest", "revoked_at")),
    ("spine.tenant_send_freeze", "activation_freeze_source",
     ("INSERT", "DELETE", "UPDATE"), ("tenant_id", "frozen", "version")),
    ("spine.send_policy", "activation_policy_source",
     ("INSERT", "DELETE", "UPDATE"), ("policy_key", "value", "version")),
)
#: D4 (0129:576–608): every trigger, anywhere, that calls one of the four
#: guards, together with every non-internal trigger on the two counters. All
#: are ENABLE ALWAYS: (relation, trigger, function, timing, level, events,
#: UPDATE OF). They are D4's eight (576–599) plus 0129's two other
#: refuse_mutation attachments (600–608), so the set is exact against 0129
#: and an attachment of a guard added anywhere else is refused.
STORE_GUARD_ATTACHMENTS = (
    ("spine.tenants", "activation_lock_guard_no_update", "refuse_mutation",
     "BEFORE", "STATEMENT", ("UPDATE",), ("activation_lock_guard",)),
    ("activation.global_source_epoch", "activation_lock_guard_no_update",
     "refuse_mutation", "BEFORE", "STATEMENT", ("UPDATE",),
     ("activation_lock_guard",)),
    ("activation.global_source_epoch", "global_epoch_no_reprovision",
     "refuse_mutation", "BEFORE", "STATEMENT",
     ("INSERT", "DELETE", "TRUNCATE"), ()),
    ("activation.global_source_epoch", "global_epoch_before_update",
     "global_epoch_before_update", "BEFORE", "ROW", ("UPDATE",), ()),
    ("activation.campus_control", "activation_lock_guard_no_update",
     "refuse_mutation", "BEFORE", "STATEMENT", ("UPDATE",),
     ("activation_lock_guard",)),
    ("activation.campus_control", "control_before_insert",
     "control_before_insert", "BEFORE", "ROW", ("INSERT",), ()),
    ("activation.campus_control", "control_no_delete", "refuse_mutation",
     "BEFORE", "STATEMENT", ("DELETE", "TRUNCATE"), ()),
    ("activation.campus_control", "control_before_update",
     "control_before_update", "BEFORE", "ROW", ("UPDATE",), ()),
    ("activation.notice_bundles", "bundles_insert_only", "refuse_mutation",
     "BEFORE", "STATEMENT", ("DELETE", "UPDATE", "TRUNCATE"), ()),
    ("activation.notice_acts", "acts_insert_only", "refuse_mutation",
     "BEFORE", "STATEMENT", ("DELETE", "UPDATE", "TRUNCATE"), ()),
)
#: D4's first sentence (0129:25–40 and 98–100): the two counters' exact
#: columns as (name, format_type, NOT NULL)…
STORE_COUNTER_COLUMNS = {
    "activation.global_source_epoch": (
        ("singleton", "smallint", True), ("epoch", "bigint", True),
        ("activation_lock_guard", "boolean", True)),
    "activation.campus_control": (
        ("tenant_id", "uuid", True), ("source_epoch", "bigint", True),
        ("authority_revision", "bigint", True), ("last_act_id", "uuid", False),
        ("last_act_digest", "bytea", False),
        ("activation_lock_guard", "boolean", True)),
}
#: …and their exact key, foreign-key and CHECK constraints, and no others:
#: (relation, contype, columns, FK target, FK target columns, DEFERRABLE
#: INITIALLY DEFERRED?, CHECK text). Keys and FKs are compared through
#: pg_constraint by OID and attribute number (conkey, confrelid, confkey),
#: enforced, validated, NO ACTION and MATCH SIMPLE. CHECKs are compared by
#: their columns and their text. The comparison counts duplicates, so a
#: second identical constraint under another name is refused.
# ponytail: the eight CHECK texts are pg_get_constraintdef's non-pretty
# deparse as read from PostgreSQL's rules and never observed. They fail
# closed, and the admission output prints them with proconfig, a regprocedure
# text, the format_type names and both FKs' conenforced/convalidated for the
# first native run to confirm; then this comment goes.
STORE_COUNTER_CONSTRAINTS = (
    ("activation.global_source_epoch", "p", ("singleton",), None, (), False,
     None),
    ("activation.global_source_epoch", "c", ("singleton",), None, (), False,
     "CHECK ((singleton = 1))"),
    ("activation.global_source_epoch", "c", ("epoch",), None, (), False,
     "CHECK ((epoch >= 0))"),
    ("activation.global_source_epoch", "c", ("activation_lock_guard",), None,
     (), False, "CHECK (activation_lock_guard)"),
    ("activation.campus_control", "p", ("tenant_id",), None, (), False, None),
    ("activation.campus_control", "f", ("tenant_id",), "spine.tenants",
     ("tenant_id",), False, None),
    ("activation.campus_control", "f", ("tenant_id", "last_act_id"),
     "activation.notice_acts", ("tenant_id", "act_id"), True, None),
    ("activation.campus_control", "c", ("source_epoch",), None, (), False,
     "CHECK ((source_epoch >= 0))"),
    ("activation.campus_control", "c", ("authority_revision",), None, (),
     False, "CHECK ((authority_revision >= 0))"),
    ("activation.campus_control", "c", ("last_act_digest",), None, (), False,
     "CHECK ((octet_length(last_act_digest) = 32))"),
    ("activation.campus_control", "c", ("activation_lock_guard",), None, (),
     False, "CHECK (activation_lock_guard)"),
    ("activation.campus_control", "c",
     ("authority_revision", "last_act_id", "last_act_digest"), None, (), False,
     "CHECK ((((authority_revision = 0) AND (last_act_id IS NULL) AND "
     "(last_act_digest IS NULL)) OR ((authority_revision > 0) AND "
     "(last_act_id IS NOT NULL) AND (last_act_digest IS NOT NULL))))"),
)
#: every relation the admission resolves: the attached ones and the FK targets.
STORE_RELATIONS = tuple(dict.fromkeys(
    [a[0] for a in STORE_SOURCE_ATTACHMENTS + STORE_GUARD_ATTACHMENTS]
    + [k[3] for k in STORE_COUNTER_CONSTRAINTS if k[3]]))
#: D3 (0129:640–666): the finite grant closure, as the EFFECTIVE privilege
#: rows the catalogue must answer TRUE, and no others. The key is (role,
#: privilege, relation) → columns, where None means the table-level privilege.
#: The rows are checked over every relation in every non-system schema for
#: PUBLIC, the registrar and the invalidator; for spine_app over `activation`.
# ponytail: spine_app's spine-side writes are 0116's admitted grants and are
# not pinned here; pin its whole closure when the STORE contract lists it.
# ponytail: the universe is tables, views, foreign tables and matviews under
# the seven DML-class privileges; sequences and MAINTAIN lie outside it, so
# add has_sequence_privilege rows if a sequence ever joins the store.
# ponytail: EXECUTE is closed over `activation` only, and relations and reach
# over the four principals only; other roles (spine_console_owner and the
# like) sit outside. Widen both if a contract names them.
STORE_RELATION_GRANTS = {
    ("spine_app", "SELECT", "activation.global_source_epoch"): None,
    ("spine_app", "SELECT", "activation.campus_control"): None,
    ("spine_app", "SELECT", "activation.notice_bundles"): None,
    ("spine_app", "SELECT", "activation.notice_acts"): None,
    ("spine_app", "UPDATE", "activation.global_source_epoch"):
        ("activation_lock_guard",),
    ("spine_app", "UPDATE", "activation.campus_control"):
        ("activation_lock_guard",),
    (STORE_REGISTRAR, "SELECT", "activation.global_source_epoch"): None,
    (STORE_REGISTRAR, "SELECT", "activation.campus_control"): None,
    (STORE_REGISTRAR, "SELECT", "activation.notice_bundles"): None,
    (STORE_REGISTRAR, "SELECT", "activation.notice_acts"): None,
    (STORE_REGISTRAR, "UPDATE", "activation.global_source_epoch"):
        ("activation_lock_guard",),
    (STORE_REGISTRAR, "UPDATE", "activation.campus_control"):
        ("activation_lock_guard", "authority_revision", "last_act_id",
         "last_act_digest"),
    (STORE_REGISTRAR, "UPDATE", "spine.tenants"): ("activation_lock_guard",),
    (STORE_REGISTRAR, "INSERT", "activation.notice_bundles"):
        ("tenant_id", "bundle_id", "notice_id", "approval_id",
         "actor_operator_id", "supersedes_bundle_id"),
    (STORE_REGISTRAR, "INSERT", "activation.notice_acts"):
        ("tenant_id", "request_id", "act_id", "bundle_id", "act_kind",
         "actor_operator_id", "expected_revision", "prior_act_id"),
    (STORE_REGISTRAR, "SELECT", "spine.tenants"):
        ("tenant_id", "synthetic", "timezone"),
    (STORE_REGISTRAR, "SELECT", "spine.operators"):
        ("tenant_id", "operator_id", "active", "display_name"),
    (STORE_REGISTRAR, "SELECT", "spine.notices"):
        ("tenant_id", "notice_id", "card_id", "approval_id",
         "template_release", "template_id", "template_slots", "instruction",
         "urgency", "safety_adjacent", "harm_correction", "expiry", "state"),
    (STORE_REGISTRAR, "SELECT", "spine.approvals"):
        ("tenant_id", "approval_id", "card_id", "rendering_hash", "artifact"),
    (STORE_REGISTRAR, "SELECT", "spine.send_policy"):
        ("policy_key", "value", "version"),
    (STORE_REGISTRAR, "SELECT", "spine.tenant_send_freeze"):
        ("tenant_id", "frozen", "version"),
    (STORE_REGISTRAR, "SELECT", "spine.approval_tokens"):
        ("tenant_id", "approval_id", "token_id", "kind", "digest",
         "revoked_at"),
    (STORE_INVALIDATOR, "SELECT", "activation.global_source_epoch"):
        ("singleton", "epoch"),
    (STORE_INVALIDATOR, "SELECT", "activation.campus_control"):
        ("tenant_id", "source_epoch"),
    (STORE_INVALIDATOR, "UPDATE", "activation.global_source_epoch"):
        ("epoch",),
    (STORE_INVALIDATOR, "UPDATE", "activation.campus_control"):
        ("source_epoch",),
}
#: …and EXECUTE on every function in `activation`, by regprocedure. PUBLIC
#: holds none. The invalidator holds its own hook only by owning it.
STORE_EXECUTE_GRANTS = {
    "spine_app": (
        "activation.source_commitments_v1(uuid,uuid,uuid,uuid)",
        "activation.read_notice_authority_v1(uuid,uuid,uuid)",
        "activation.refuse_mutation()"),
    STORE_REGISTRAR: (
        "activation.source_commitments_v1(uuid,uuid,uuid,uuid)",
        "activation.read_notice_authority_v1(uuid,uuid,uuid)",
        "activation.bundle_bytes_v1(activation.notice_bundles)",
        "activation.request_bytes_v1(activation.notice_acts)",
        "activation.act_bytes_v1(activation.notice_acts)",
        "activation.bundle_before_insert()", "activation.act_before_insert()",
        "activation.act_after_insert()", "activation.control_before_update()",
        "activation.check_deferred_chain()", "activation.refuse_mutation()"),
    STORE_INVALIDATOR: (
        "activation.control_before_update()",
        "activation.global_epoch_before_update()",
        "activation.refuse_mutation()", f"activation.{STORE_HOOK}()"),
}
_STORE_ROLES = (f"ARRAY['public','spine_app','{STORE_REGISTRAR}',"
                f"'{STORE_INVALIDATOR}']::name[]")
_USER_SCHEMA = ("n.nspname NOT IN ('pg_catalog','information_schema')"
                " AND n.nspname NOT LIKE 'pg\\_%'")
_PRIVS = ("SELECT", "INSERT", "UPDATE", "DELETE", "TRUNCATE", "REFERENCES",
          "TRIGGER")
_COLUMN_PRIVS = ("SELECT", "INSERT", "UPDATE", "REFERENCES")


def _sql_list(items) -> str:
    return ",".join(f"'{i}'" for i in items)


def user_definers() -> list[dict]:
    """Every user SECURITY DEFINER function, by OID and full signature: the
    population step 3b has always refused (every non-system schema)."""
    return json.loads(psql(
        "SELECT coalesce(jsonb_agg(jsonb_build_object('oid', p.oid::bigint,"
        " 'schema', n.nspname, 'name', p.proname,"
        " 'args', pg_get_function_identity_arguments(p.oid),"
        " 'returns', pg_get_function_result(p.oid), 'lang', l.lanname,"
        " 'secdef', p.prosecdef, 'config', p.proconfig, 'owner', o.rolname)"
        " ORDER BY p.oid), '[]') FROM pg_proc p"
        " JOIN pg_namespace n ON n.oid = p.pronamespace"
        " JOIN pg_language l ON l.oid = p.prolang"
        " JOIN pg_roles o ON o.oid = p.proowner"
        " WHERE p.prosecdef"
        "   AND n.nspname NOT IN ('pg_catalog','information_schema')"
        "   AND n.nspname NOT LIKE 'pg\\_%';"))


def store_hook_facts() -> dict:
    """D1–D6's catalogue facts. Raw rows come from ONE read-only query, plus
    D3's default-privilege probe inside a transaction that is rolled back.
    No verdict is reached in SQL. Every verdict is a check_* below, made
    against this module's constants. Privileges are what the catalogue's
    own has_*_privilege answers, so PUBLIC and memberships are included;
    they are never parsed out of ACL text. search_path is pinned so every
    regprocedure prints schema-qualified."""
    priv_go = [p + s for p in _PRIVS for s in ("", " WITH GRANT OPTION")]
    col_go = [p + s for p in _COLUMN_PRIVS for s in ("", " WITH GRANT OPTION")]
    facts = json.loads(psql(
        "SET search_path = pg_catalog;"
        f" WITH fn AS (SELECT oid FROM pg_proc WHERE proname IN"
        f" ({_sql_list(STORE_FUNCTIONS)})),"
        " rel AS (SELECT u.r AS name, to_regclass(u.r) AS oid"
        f" FROM unnest(ARRAY[{_sql_list(STORE_RELATIONS)}]) AS u(r)),"
        f" roles AS (SELECT unnest({_STORE_ROLES}) AS r),"
        " hook AS (SELECT p.oid FROM pg_proc p"
        " JOIN pg_namespace n ON n.oid = p.pronamespace"
        f" WHERE n.nspname = 'activation' AND p.proname = '{STORE_HOOK}'"
        " AND p.pronargs = 0),"
        f" inv AS (SELECT oid FROM pg_roles WHERE rolname = '{STORE_INVALIDATOR}')"
        " SELECT jsonb_build_object("
        " 'applier', current_user::text,"
        " 'functions', (SELECT coalesce(jsonb_agg(jsonb_build_object("
        "  'oid', p.oid::bigint, 'schema', n.nspname, 'name', p.proname,"
        "  'kind', p.prokind::text, 'nargs', p.pronargs,"
        "  'args', pg_get_function_identity_arguments(p.oid),"
        "  'ret', tn.nspname || '.' || t.typname, 'retset', p.proretset,"
        "  'lang', l.lanname, 'secdef', p.prosecdef, 'config', p.proconfig,"
        "  'owner', o.rolname,"
        "  'src', encode(convert_to(p.prosrc, 'UTF8'), 'hex'))), '[]')"
        "  FROM fn JOIN pg_proc p ON p.oid = fn.oid"
        "  JOIN pg_namespace n ON n.oid = p.pronamespace"
        "  JOIN pg_type t ON t.oid = p.prorettype"
        "  JOIN pg_namespace tn ON tn.oid = t.typnamespace"
        "  JOIN pg_language l ON l.oid = p.prolang"
        "  JOIN pg_roles o ON o.oid = p.proowner),"
        " 'invalidator', (SELECT jsonb_build_object('login', r.rolcanlogin,"
        "  'superuser', r.rolsuper, 'bypassrls', r.rolbypassrls,"
        "  'createdb', r.rolcreatedb, 'createrole', r.rolcreaterole,"
        "  'replication', r.rolreplication) FROM pg_roles r"
        f"  WHERE r.rolname = '{STORE_INVALIDATOR}'),"
        " 'registrar', (SELECT jsonb_build_object('login', r.rolcanlogin,"
        "  'superuser', r.rolsuper, 'bypassrls', r.rolbypassrls,"
        "  'createdb', r.rolcreatedb, 'createrole', r.rolcreaterole,"
        "  'replication', r.rolreplication) FROM pg_roles r"
        f"  WHERE r.rolname = '{STORE_REGISTRAR}'),"
        " 'memberships', (SELECT coalesce(jsonb_agg(m.rolname || ' IN ' ||"
        "  g.rolname), '[]') FROM pg_auth_members a"
        "  JOIN pg_roles g ON g.oid = a.roleid"
        "  JOIN pg_roles m ON m.oid = a.member"
        "  WHERE (SELECT oid FROM inv) IN (a.roleid, a.member, a.grantor)),"
        " 'owned', (SELECT coalesce(jsonb_agg(d.classid::regclass::text"
        "  || ':' || d.objid::text), '[]') FROM pg_shdepend d"
        "  WHERE d.refclassid = 'pg_authid'::regclass AND d.deptype = 'o'"
        "  AND d.refobjid = (SELECT oid FROM inv)),"
        " 'owners', (SELECT coalesce(jsonb_object_agg(x.label,"
        "  jsonb_build_object('owner', o.rolname, 'reach', (SELECT"
        "  coalesce(jsonb_agg(rr.rolname::text ORDER BY rr.rolname), '[]')"
        "  FROM pg_roles rr WHERE rr.rolname IN ('spine_app',"
        f"  '{STORE_REGISTRAR}', '{STORE_INVALIDATOR}')"
        "  AND pg_has_role(rr.oid, x.owner, 'MEMBER')))), '{}')"
        "  FROM (SELECT 'schema activation' AS label, nspowner AS owner"
        "  FROM pg_namespace WHERE nspname = 'activation'"
        "  UNION ALL SELECT n.nspname || '.' || p.proname || '()', p.proowner"
        "  FROM fn JOIN pg_proc p ON p.oid = fn.oid"
        "  JOIN pg_namespace n ON n.oid = p.pronamespace"
        "  UNION ALL SELECT rel.name, c.relowner FROM rel"
        "  JOIN pg_class c ON c.oid = rel.oid) x"
        "  JOIN pg_roles o ON o.oid = x.owner),"
        " 'hook_execute', (SELECT coalesce(jsonb_agg(e.who ORDER BY e.who),"
        "  '[]') FROM (SELECT a.rolname::text AS who FROM pg_roles a, hook"
        "  WHERE NOT a.rolsuper"
        "  AND has_function_privilege(a.oid, hook.oid, 'EXECUTE')"
        "  UNION ALL SELECT 'PUBLIC' FROM hook"
        "  WHERE has_function_privilege('public'::name, hook.oid, 'EXECUTE')) e),"
        " 'execute', (SELECT coalesce(jsonb_agg(jsonb_build_array(roles.r,"
        "  p.oid::regprocedure::text)), '[]')"
        "  FROM roles, pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace"
        "  WHERE n.nspname = 'activation'"
        "  AND has_function_privilege(roles.r, p.oid, 'EXECUTE')),"
        f" 'current_tenant', has_function_privilege('{STORE_INVALIDATOR}'::name,"
        "  to_regprocedure('spine.current_tenant()'), 'EXECUTE'),"
        " 'schemas', (SELECT coalesce(jsonb_agg(jsonb_build_array(roles.r,"
        "  pr.p, n.nspname)), '[]')"
        "  FROM roles, unnest(ARRAY['USAGE','CREATE']) pr(p), pg_namespace n"
        f"  WHERE {_USER_SCHEMA} AND has_schema_privilege(roles.r, n.oid, pr.p)),"
        " 'relations', (SELECT coalesce(jsonb_agg(jsonb_build_array(g.r, g.p,"
        "  g.rel, g.col)), '[]') FROM ("
        "  SELECT roles.r, pr.p, n.nspname || '.' || c.relname AS rel,"
        "  NULL::text AS col"
        f"  FROM roles, unnest(ARRAY[{_sql_list(priv_go)}]) pr(p),"
        "  pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace"
        f"  WHERE c.relkind IN ('r','p','v','f','m') AND {_USER_SCHEMA}"
        "  AND has_table_privilege(roles.r, c.oid, pr.p)"
        "  UNION ALL SELECT roles.r, pr.p, n.nspname || '.' || c.relname,"
        "  a.attname::text"
        f"  FROM roles, unnest(ARRAY[{_sql_list(col_go)}]) pr(p),"
        "  pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace"
        "  JOIN pg_attribute a ON a.attrelid = c.oid AND a.attnum > 0"
        "  AND NOT a.attisdropped"
        f"  WHERE c.relkind IN ('r','p','v','f','m') AND {_USER_SCHEMA}"
        "  AND NOT has_table_privilege(roles.r, c.oid, pr.p)"
        "  AND has_column_privilege(roles.r, c.oid, a.attnum, pr.p)) g),"
        " 'triggers', (SELECT coalesce(jsonb_agg(jsonb_build_object("
        "  'rel', t.tgrelid::bigint, 'name', t.tgname, 'fn', t.tgfoid::bigint,"
        "  'type', t.tgtype, 'enabled', t.tgenabled::text,"
        "  'cols', to_jsonb(string_to_array(t.tgattr::text, ' ')::int[]),"
        "  'nargs', t.tgnargs, 'when', t.tgqual IS NOT NULL,"
        "  'constraint', t.tgconstraint <> 0)), '[]') FROM pg_trigger t"
        "  WHERE NOT t.tgisinternal AND (t.tgfoid IN (SELECT oid FROM fn)"
        "  OR t.tgrelid IN (SELECT oid::oid FROM rel"
        f"  WHERE name IN ({_sql_list(STORE_COUNTERS)})))),"
        " 'constraints', (SELECT coalesce(jsonb_agg(jsonb_build_object("
        "  'rel', k.conrelid::bigint, 'type', k.contype::text,"
        "  'key', to_jsonb(k.conkey), 'frel', k.confrelid::bigint,"
        "  'fkey', to_jsonb(k.confkey), 'deferrable', k.condeferrable,"
        "  'deferred', k.condeferred, 'validated', k.convalidated,"
        "  'enforced', k.conenforced,"
        "  'actions', k.confupdtype::text || k.confdeltype::text"
        "  || k.confmatchtype::text, 'def', pg_get_constraintdef(k.oid))),"
        "  '[]') FROM pg_constraint k WHERE k.contype IN ('p','u','f','c','x')"
        "  AND k.conrelid IN (SELECT oid::oid FROM rel"
        f"  WHERE name IN ({_sql_list(STORE_COUNTERS)}))),"
        " 'columns', (SELECT coalesce(jsonb_agg(jsonb_build_array(rel.name,"
        "  a.attname::text, format_type(a.atttypid, a.atttypmod),"
        "  a.attnotnull)), '[]') FROM rel JOIN pg_attribute a"
        "  ON a.attrelid = rel.oid AND a.attnum > 0 AND NOT a.attisdropped"
        f"  WHERE rel.name IN ({_sql_list(STORE_COUNTERS)})),"
        " 'singleton_rows', (SELECT coalesce(jsonb_agg(jsonb_build_array("
        "  g.singleton, g.epoch, g.activation_lock_guard)), '[]')"
        "  FROM activation.global_source_epoch g),"
        " 'rels', (SELECT coalesce(jsonb_object_agg(rel.name,"
        "  jsonb_build_object('oid', rel.oid::oid::bigint, 'cols', (SELECT"
        "  coalesce(jsonb_object_agg(a.attname::text, a.attnum), '{}')"
        "  FROM pg_attribute a WHERE a.attrelid = rel.oid AND a.attnum > 0"
        "  AND NOT a.attisdropped))), '{}') FROM rel WHERE rel.oid IS NOT NULL));"))
    # ponytail: functions only; table/sequence defaults are left to the native
    # witness (the proposal's D3 says they are "independently checked").
    facts["default_execute"] = json.loads(psql(
        "BEGIN; CREATE FUNCTION activation.q92_default_acl_probe()"
        " RETURNS integer LANGUAGE sql AS 'SELECT 1';"
        f" SELECT coalesce(jsonb_agg(u.r), '[]') FROM unnest({_STORE_ROLES}) AS u(r)"
        " WHERE has_function_privilege(u.r,"
        " 'activation.q92_default_acl_probe()', 'EXECUTE'); ROLLBACK;"))
    return facts


def _the(facts: dict, name: str) -> dict:
    return next(r for r in facts["functions"]
                if r["name"] == name and r["schema"] == "activation")


def check_d1_functions(facts: dict) -> list[str]:
    """D1, and the catalogue half of D6: the exact identity, signature,
    language, security mode, configuration and body of the hook and its
    four guards. Each must exist exactly once in `activation`, and no
    same-name SECURITY DEFINER may exist anywhere. D6's other properties are
    behaviour, the native witness's."""
    bad = []
    for name, (definer, body) in STORE_FUNCTIONS.items():
        label = f"activation.{name}()"
        rows = [r for r in facts["functions"] if r["name"] == name
                and (r["schema"] == "activation" or r["secdef"])]
        if len(rows) != 1 or rows[0]["schema"] != "activation":
            found = [f"{r['schema']}.{name}({r['args']})" for r in rows]
            bad.append(f"D1: {label} must exist exactly once in activation, "
                       "with no same-name SECURITY DEFINER anywhere; found "
                       f"{found or 'none'}")
            continue
        want = {"kind": "f", "nargs": 0, "args": "", "retset": False,
                "ret": "pg_catalog.trigger", "lang": "plpgsql",
                "secdef": definer, "config": STORE_CONFIG}
        got = {k: rows[0].get(k) for k in want}
        if got != want:
            bad.append(f"D1: {label} is {got}, expected {want}")
        installed = bytes.fromhex(rows[0]["src"])
        if installed != body.encode():
            bad.append(f"D1: {label} body is not the reviewed 0129 bytes "
                       f"(installed {len(installed)} B, sha256 "
                       f"{hashlib.sha256(installed).hexdigest()})")
    return bad


def _role_flags_bad(role: str, flags: dict) -> list[str]:
    """The six NO-flags 0129 creates both of its roles with."""
    raised = [k for k in ("login", "superuser", "bypassrls", "createdb",
                          "createrole", "replication") if flags.get(k) is not False]
    return [f"D2: {role} must be NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEDB "
            f"NOCREATEROLE NOREPLICATION; it carries {raised}"] if raised else []


def check_d2_custody(facts: dict) -> list[str]:
    """D2: the hook's isolated owner, and who may own or act as the owner of
    everything the admission rests on. Also the registrar's six role flags,
    live (door 4875 A1): 0129 creates it NOLOGIN NOSUPERUSER NOBYPASSRLS
    NOCREATEDB NOCREATEROLE NOREPLICATION, and an `ALTER ROLE` in a later
    migration is no L6 spelling, so this is the only place it is asked."""
    flags = facts["invalidator"]
    if flags is None:
        return [f"D2: role {STORE_INVALIDATOR} does not exist"]
    bad = _role_flags_bad(STORE_INVALIDATOR, flags)
    registrar = facts["registrar"]
    bad += ([f"D2: role {STORE_REGISTRAR} does not exist"] if registrar is None
            else _role_flags_bad(STORE_REGISTRAR, registrar))
    if facts["memberships"]:
        bad.append(f"D2: pg_auth_members rows involve {STORE_INVALIDATOR}: "
                   f"{facts['memberships']}")
    if facts["owned"] != [f"pg_proc:{_the(facts, STORE_HOOK)['oid']}"]:
        bad.append(f"D2: {STORE_INVALIDATOR} must own the hook and nothing "
                   f"else; it owns {facts['owned']}")
    hook = f"activation.{STORE_HOOK}()"
    # The applying principal owns the schema, the guards and the counters:
    # the hook's body admits that schema owner as a caller, so it is frozen.
    frozen = ["schema activation", *STORE_COUNTERS,
              *(f"activation.{n}()" for n in STORE_FUNCTIONS if n != STORE_HOOK)]
    owners = {hook: STORE_INVALIDATOR, **dict.fromkeys(frozen, facts["applier"])}
    for label in dict.fromkeys([*owners, *STORE_RELATIONS]):
        o = facts["owners"].get(label)
        if o is None:
            bad.append(f"D2: {label} is not in the catalogue")
            continue
        if label in owners and o["owner"] != owners[label]:
            bad.append(f"D2: {label} is owned by {o['owner']}, expected "
                       f"{owners[label]}")
        if o["reach"] != ([STORE_INVALIDATOR] if label == hook else []):
            bad.append(f"D2: runtime role(s) {o['reach']} can act as the owner "
                       f"of {label}")
    return bad


def check_d3_privileges(facts: dict) -> list[str]:
    """D3: the finite effective privilege closure."""
    bad = []
    if facts["hook_execute"] != [STORE_INVALIDATOR]:
        bad.append(f"D3: EXECUTE on the hook is held by {facts['hook_execute']}"
                   f"; only its owner {STORE_INVALIDATOR} may hold it")
    schemas = {tuple(s) for s in facts["schemas"]}
    for s in ("activation", "spine"):
        if (STORE_INVALIDATOR, "USAGE", s) not in schemas:
            bad.append(f"D3: {STORE_INVALIDATOR} lacks USAGE on schema {s}")
    creates = sorted(s for s in schemas if s[1] == "CREATE" and (
        s[0] == STORE_INVALIDATOR or s[2] == "activation"))
    if creates:
        bad.append(f"D3: schema CREATE is held: {creates}")
    if facts["current_tenant"] is not True:
        bad.append(f"D3: {STORE_INVALIDATOR} lacks EXECUTE on "
                   "spine.current_tenant()")
    got = {tuple(r) for r in facts["relations"]
           if r[0] != "spine_app" or r[2].startswith("activation.")}
    want = {(role, priv, rel, col)
            for (role, priv, rel), cols in STORE_RELATION_GRANTS.items()
            for col in (cols or (None,))}
    got_x = {tuple(r) for r in facts["execute"]}
    want_x = {(role, f) for role, fns in STORE_EXECUTE_GRANTS.items() for f in fns}
    for what, g, w in (("relation privileges", got, want),
                       ("activation EXECUTE", got_x, want_x)):
        if g - w:
            bad.append(f"D3: unexpected {what}: {sorted(g - w, key=str)}")
        if w - g:
            bad.append(f"D3: missing {what}: {sorted(w - g, key=str)}")
    if facts["default_execute"]:
        bad.append("D3: a new activation function would be executable by "
                   f"{facts['default_execute']}")
    return bad


def _tgtype(t: int) -> tuple:
    """pg_trigger.tgtype's bits (trigger.h) as (timing, level, events)."""
    events = tuple(e for bit, e in ((4, "INSERT"), (8, "DELETE"),
                                    (16, "UPDATE"), (32, "TRUNCATE")) if t & bit)
    if t & ~127:
        events += (f"unknown bits {t & ~127}",)
    return ("BEFORE" if t & 2 else "INSTEAD OF" if t & 64 else "AFTER",
            "ROW" if t & 1 else "STATEMENT", events)


def _attachments(facts: dict, cond: str, expected, actual) -> list[str]:
    """Expected attachments (by name) against pg_trigger rows. Both sides are
    compared by relation OID, function OID and attribute numbers, then by
    trigger name, timing, level, events, enabled state, nargs, WHEN, and
    constraint flag."""
    fn = {f"{r['schema']}.{r['name']}": r["oid"] for r in facts["functions"]}
    names = {v["oid"]: k for k, v in facts["rels"].items()}
    want, bad = set(), []
    for rel, trig, func, timing, level, events, cols in expected:
        r = facts["rels"].get(rel)
        if r is None or not set(cols) <= r["cols"].keys():
            bad.append(f"{cond}: {rel} or its columns {cols} are not in the "
                       "catalogue")
            continue
        want.add((r["oid"], trig, fn[f"activation.{func}"], timing, level, events,
                  tuple(sorted(r["cols"][c] for c in cols)), "A", 0, False,
                  False))
    got = {(t["rel"], t["name"], t["fn"], *_tgtype(t["type"]),
            tuple(sorted(t["cols"])), t["enabled"], t["nargs"], t["when"],
            t["constraint"]) for t in actual}
    for what, s in (("unexpected or altered", got - want), ("missing", want - got)):
        if s:
            bad.append(f"{cond}: {what} attachments: "
                       f"{sorted(((names.get(x[0], x[0]),) + x[1:] for x in s), key=str)}")
    return bad


def check_d4_shape(facts: dict) -> list[str]:
    """D4's first sentence: the two counters' columns, keys, foreign keys and
    CHECKs exactly, and the one provisioned singleton row. campus_control's
    RLS clause is steps 3 and 3b's (see the block comment above)."""
    rels, bad = facts["rels"], []
    got = {tuple(c) for c in facts["columns"]}
    want = {(rel, *c) for rel, cols in STORE_COUNTER_COLUMNS.items() for c in cols}
    for what, s in (("unexpected or altered", got - want), ("missing", want - got)):
        if s:
            bad.append(f"D4: {what} counter columns: {sorted(s, key=str)}")
    want = collections.Counter()
    for rel, kind, cols, target, tcols, deferred, text in STORE_COUNTER_CONSTRAINTS:
        r = rels.get(rel)
        t = rels.get(target) if target else {"oid": 0, "cols": {}}
        if (r is None or t is None or not set(cols) <= r["cols"].keys()
                or not set(tcols) <= t["cols"].keys()):
            bad.append(f"D4: {rel} {kind} {cols} cannot be resolved in the "
                       "catalogue")
            continue
        key = [r["cols"][c] for c in cols]
        want[(r["oid"], kind, tuple(sorted(key)), t["oid"],
              tuple(sorted(zip(key, (t["cols"][c] for c in tcols)))),
              deferred, deferred, True, True, "aas" if kind == "f" else "",
              text)] += 1
    got = collections.Counter(
        (c["rel"], c["type"], tuple(sorted(c["key"] or [])), c["frel"],
         tuple(sorted(zip(c["key"] or [], c["fkey"] or [])))
         if c["type"] == "f" else (),
         c["deferrable"], c["deferred"], c["validated"], c["enforced"],
         c["actions"] if c["type"] == "f" else "",
         c["def"] if c["type"] == "c" else None)
        for c in facts["constraints"])
    names = {v["oid"]: k for k, v in rels.items()}
    for what, s in (("unexpected or altered", got - want), ("missing", want - got)):
        if s:
            bad.append(f"D4: {what} counter constraints: "
                       f"{sorted(((names.get(x[0], x[0]),) + x[1:] for x in s.elements()), key=str)}")
    rows = facts["singleton_rows"]
    if not (len(rows) == 1 and rows[0][0] == 1 and rows[0][2] is True
            and isinstance(rows[0][1], int) and rows[0][1] >= 0):
        bad.append("D4: activation.global_source_epoch must hold exactly one "
                   "provisioned row (singleton 1, epoch >= 0, lock guard true); "
                   f"it holds {rows}")
    return bad


def check_d4_guards(facts: dict) -> list[str]:
    """D4: every attachment of the four guards anywhere, and every trigger on
    the two counters, exactly as 0129 makes them (the bodies are D1's)."""
    rels = facts["rels"]
    counters = {rels[c]["oid"] for c in STORE_COUNTERS if c in rels}
    guards = {_the(facts, n)["oid"] for n in STORE_FUNCTIONS if n != STORE_HOOK}
    actual = [t for t in facts["triggers"]
              if t["rel"] in counters or t["fn"] in guards]
    return _attachments(facts, "D4", STORE_GUARD_ATTACHMENTS, actual)


def check_d5_sources(facts: dict) -> list[str]:
    """D5: exactly the six source attachments of the hook, and no other."""
    hook = _the(facts, STORE_HOOK)["oid"]
    expected = [(rel, trig, STORE_HOOK, "AFTER", "ROW", events, cols)
                for rel, trig, events, cols in STORE_SOURCE_ATTACHMENTS]
    return _attachments(facts, "D5", expected,
                        [t for t in facts["triggers"] if t["fn"] == hook])


def store_hook_failures(facts: dict) -> list[str]:
    """Every failed condition of the checked basis the admission line names:
    D1, D2, D3 within its stated universe, D4 shape and attachments, D5, and
    D6's catalogue half. Empty means admitted. D1 is judged first because the
    rest is judged against the identities D1 establishes."""
    return check_d1_functions(facts) or (
        check_d2_custody(facts) + check_d3_privileges(facts)
        + check_d4_shape(facts) + check_d4_guards(facts)
        + check_d5_sources(facts))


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


def main() -> int:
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
        # this waits for THE PROPERTY IT ACTUALLY NEEDS: that the
        # `spine` database exists and answers a query. A readiness check
        # that can be true while the thing you need is absent is a
        # readiness check for something else.
        for _ in range(90):
            if run("docker", "exec", CONTAINER, "psql", "-U", "postgres",
                   "-d", "spine", "-qtAc", "SELECT 1",
                   check=False, timeout=30).returncode == 0:
                break
            time.sleep(1)
        else:
            print("db-apply: ✗ the scratch `spine` database never answered")
            return 1

        # Q92 R2 step 1, before apply: the definer exception exists only for
        # the frozen 0129, so a present-but-changed 0129 is refused outright.
        store_file = ROOT / "migrations" / STORE_MIGRATION
        store = store_file in MIGRATIONS
        if store and hashlib.sha256(
                store_file.read_bytes()).hexdigest() != STORE_MIGRATION_SHA256:
            print(f"db-apply: ✗ {STORE_MIGRATION} is not the frozen source the "
                  "Q92 R2 definer exception was reviewed against "
                  f"(sha256 {STORE_MIGRATION_SHA256}); a changed 0129 comes "
                  "back as a new policy candidate and never re-hashes its "
                  "own exception")
            return 1

        # 1 · apply in order + 2 · reconcile shas
        for m in MIGRATIONS:
            psql(m.read_text())
            sha = hashlib.sha256(m.read_bytes()).hexdigest()
            version = m.name.split("_")[0]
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
        # Q92 R2: with the frozen 0129 present, its one hook is REQUIRED
        # and must pass every checked condition before its exact OID, and
        # only that OID, leaves the refused set. Any error is a refusal, and
        # says it is one.
        try:
            definers, admitted, failures = user_definers(), None, []
            if store:
                facts = store_hook_facts()
                failures = store_hook_failures(facts)
        except Exception as exc:
            print("db-apply: ✗ the definer census could not be evaluated. "
                  f"This is an error, not a condition result, and it is refused: {exc!r}")
            return 1
        if failures:
            print("db-apply: ✗ the STORE composition requires the exact "
                  f"activation.{STORE_HOOK}() hook, and it failed Q92 R2 "
                  "admission:", failures)
            return 1
        if store:
            admitted = _the(facts, STORE_HOOK)
        refused = [d for d in definers if not admitted or d["oid"] != admitted["oid"]]
        if refused:
            print("db-apply: ✗ SECURITY DEFINER function(s) in a "
                  "tenant-scoped schema — these run as their owner and "
                  "bypass every policy:",
                  [f"{d['schema']}.{d['name']}" for d in refused])
            return 1
        if admitted:
            body = bytes.fromhex(admitted["src"])
            print(f"• definer: admitted exactly one, activation.{STORE_HOOK}() "
                  f"RETURNS pg_catalog.trigger, oid {admitted['oid']}, owner "
                  f"{STORE_INVALIDATOR}, body sha256 "
                  f"{hashlib.sha256(body).hexdigest()} ({len(body)} B). Q92 R2: "
                  "D1, D2, D3 within its stated universe, D4 shape and "
                  "attachments, D5, and D6's catalogue half held at this "
                  "snapshot. D4's RLS clause is step 3's (ENABLE/FORCE RLS and "
                  "a policy, held above) and step 3b's policy check (the exact "
                  "tenant USING/WITH CHECK, next; it refuses the run if it "
                  "fails). D6 behaviour and the named ceilings are the native "
                  "witness's: spine_app outside activation; sequences and "
                  "MAINTAIN; table and sequence defaults; EXECUTE outside "
                  "activation; roles beyond the four principals. Every other "
                  "user definer stays refused")
            # The values that were predicted rather than observed, printed so
            # the first native run's capture shows them (they matched above).
            rel = {v["oid"]: k for k, v in facts["rels"].items()}
            reg = next(f for _r, f in facts["execute"]
                       if f.startswith("activation.bundle_bytes_v1("))
            checks = [c["def"] for c in facts["constraints"] if c["type"] == "c"]
            types = [f"{r}.{n} {t}" for r, n, t, _nn in facts["columns"]]
            fks = [(rel.get(c["frel"]), c["enforced"], c["validated"])
                   for c in facts["constraints"] if c["type"] == "f"]
            print(f"  native values to confirm: hook proconfig {admitted['config']}; "
                  f"regprocedure {reg}; CHECK texts {checks}; format_type "
                  f"{types}; FK target/enforced/validated {fks}")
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
        # Under a campus context, as a real writer of the send policy acts:
        # 0129's `activation_policy_source` hook requires a valid
        # spine.current_tenant() even for a global source change, and admits
        # only spine_app or the activation schema's owner as the effective
        # caller (the proposal's D6). So the named flip is thrown as
        # spine_app, which holds UPDATE on spine.send_policy and is the
        # caller D6 names, not as postgres, which the hook admits here only
        # because the harness applies migrations as postgres and so owns the
        # activation schema. `tenant=` sets app.tenant_id in this same psql
        # session, ahead of the throw and the lift. The unnamed flip above
        # stays postgres: 0083's BEFORE seat refuses it, so 0129's AFTER hook
        # never fires. The global episodes still carry tenant_id NULL (0083
        # writes them so), so the count below is unchanged.
        # …and the hook's own half of the bind (door 4875 A3): the global
        # epoch is read on both sides, because only 0129's global branch
        # moves it, once per admitted send_policy change.
        # ponytail: assumes 0129 is applied, as this tree carries it; guard on
        # to_regclass if the harness ever runs on a tree without the STORE.
        epoch_sql = ("SELECT epoch FROM activation.global_source_epoch"
                     " WHERE singleton = 1;")
        epoch_before = int(psql(epoch_sql, user="postgres"))
        psql("SET app.freeze_actor = 'harness';"
             "SET app.freeze_reason = 'probe: the bind is real';"
             "UPDATE spine.send_policy SET value = '{\"frozen\": true}'"
             " WHERE policy_key = 'global_send_freeze';"
             "UPDATE spine.send_policy SET value = '{\"frozen\": false}'"
             " WHERE policy_key = 'global_send_freeze';", user="spine_app",
             tenant=TENANT)
        assert psql("SELECT count(*) FROM spine.send_freeze_episodes WHERE"
                    " scope = 'global' AND actor_ref = 'harness';",
                    user="postgres") == "2", \
            "the freeze trigger did not write the episodes it claims to " \
            "— 'every freeze is an EPISODE' is back to being a claim"
        moved = int(psql(epoch_sql, user="postgres")) - epoch_before
        assert moved == 2, \
            f"activation.global_source_epoch moved by {moved} across the " \
            "named throw and lift, not 2: 0129's activation_policy_source " \
            "hook did not take its global branch once per admitted " \
            "send_policy change (D6), so the bind witnessed 0083 alone"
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
             user="postgres", expect_fail=True, tenant=TENANT,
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
             user="postgres", tenant=TENANT)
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
             f"tenant_id = '{TENANT}';", user="postgres", tenant=TENANT)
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

        probe_0127_governed_handoff()

        print("db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL")
        return 0
    finally:
        run("docker", "rm", "-f", "-v", CONTAINER, check=False, timeout=30)


if __name__ == "__main__":
    raise SystemExit(main())
