-- THE OWNED COMMAND PATH'S PROOF TABLE (stream C, unit OC-1; maker 6648).
--
-- NUMBER PROVISIONAL: other unlanded units also carry this number, and the
-- engine re-keys at landing.
--
-- One row per operator command, keyed by (tenant_id, command_id), written
-- once by `packages/spine/triage/operator_commands.py::submit` in the same
-- transaction as the domain writer it calls, and read by `submit` (a replay)
-- and `outcome` (GET /api/console/commands/{command_id}). Legacy routes
-- serve unchanged until the cutover unit OC-3 (founder ruling A5); nothing
-- here retires or wraps one.
--
-- TENANCY. The console's connection bypasses row-level security
-- (`packages/spine/api/console_api.py:362-375` says so in its own words), so
-- on that connection the operative guard is `assert_session_tenant` plus the
-- explicit `tenant_id = %s` predicate in every statement `submit` and
-- `outcome` send. The policy below binds for `spine_app`; its WITH CHECK half
-- also refuses a `spine_app` insert for another tenant.
--
-- CONTENT. A row holds ids, a request digest (sha256 over the canonical
-- request, `operator_commands.request_digest`) and state words. It never
-- holds a reason: the reason lives where the domain writer stores it. A done
-- row's `result` holds the HTTP status and the operation's projection to ids
-- and state words; a refused row's holds its status and the refusal sentence
-- the legacy route answers for the same refusal.
--
-- APPEND-ONLY by the house refusal function `spine.forbid_release_mutation()`
-- (0005), one statement-level trigger, ENABLE ALWAYS, as 0005 does. No new
-- function: a command row is never updated, so it needs no admitted write
-- and no census class of its own.
--
-- VALUES THE SCHEMA ADMITS THAT NO CODE AT THIS HEAD WRITES, AND WHY. The
-- `operation` CHECK enumerates 31 operations and the dispatch table at this
-- head registers six (ratify, not-campus, handoff-confirm,
-- audience-discharge, notice-resolve, stale-resolve), so 25 are admitted
-- here and written by nothing yet. The `subject_kind` CHECK admits 13 kinds
-- and the six write four (card, escalation-task, audience, notice), so 9 are
-- admitted and unwritten. Both sets were enumerated now so that later act
-- units need no widening of a landed append-only table. An enumerated
-- operation with no dispatch entry is refused before any read of this
-- table with founder ruling F1's not-started answer, a 404; the witness
-- lives in `packages/spine/tests/test_owned_commands_http.py`.

BEGIN;

CREATE TABLE spine.operator_commands (
    tenant_id      uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    command_id     uuid NOT NULL,
    operator_id    uuid NOT NULL,
    operation      text NOT NULL CHECK (operation IN (
        'ratify', 'not-campus', 'handoff-confirm', 'audience-discharge',
        'notice-resolve', 'stale-resolve',
        'contact-attempt',
        'page-acknowledge',
        'handoff-claim', 'handoff-ratify', 'handoff-revoke',
        'notice-approve', 'notice-reject', 'notice-withdraw',
        'notice-instruction',
        'card-correction', 'card-reopen',
        'card-confession',
        'appeal-answer',
        'restore-reach-resolve',
        'quarantine-readmit',
        'card-assign', 'assignment-acknowledge', 'assignment-reassign',
        'assignment-acknowledge-on-behalf',
        'send-posture-freeze', 'send-posture-lift',
        'card-route', 'card-attest-verification', 'card-ride-back',
        'work-order-close')),
    subject_kind   text NOT NULL CHECK (subject_kind IN (
        'card', 'notice', 'audience', 'escalation-task', 'page',
        'quarantine', 'restore-reach-task', 'appeal', 'assignment',
        'work-order', 'handoff-artifact', 'handoff-episode', 'campus')),
    card_id        uuid,
    target         text CHECK (target ~ '^[!-~]{1,64}$'),
    request_sha256 text NOT NULL CHECK (request_sha256 ~ '^[0-9a-f]{64}$'),
    state          text NOT NULL CHECK (state IN ('done', 'refused')),
    result         jsonb NOT NULL,
    decided_at     timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (tenant_id, command_id),
    FOREIGN KEY (tenant_id, operator_id)
        REFERENCES spine.operators (tenant_id, operator_id),
    FOREIGN KEY (tenant_id, card_id)
        REFERENCES spine.cards (tenant_id, card_id),
    CHECK ((subject_kind = 'campus') = (card_id IS NULL AND target IS NULL)),
    CHECK (subject_kind <> 'card' OR card_id IS NOT NULL)
);

CREATE TRIGGER operator_commands_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.operator_commands
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.operator_commands
    ENABLE ALWAYS TRIGGER operator_commands_insert_only;

ALTER TABLE spine.operator_commands ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.operator_commands FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.operator_commands
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0133', '(computed by the apply harness at apply time)');

COMMIT;
