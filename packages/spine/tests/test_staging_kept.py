"""STAGING-1 — EVERY STAGED EVENT IS KEPT, BY THE SCHEMA, FOR EVERY WRITER.

`spine.event_staging` is where every event waits for the fold, and after
the fold it is still the product's read model (investigator 5099's F2:
seventeen production read lines and six migrations' views read it, most
not filtering on `folded` — `worker.py`'s `_LIVE_RATIFICATION` (its closing
`NOT s.folded` clause), `notify/correction.py`'s `correction_holds` (`AND
NOT folded`) and `triage/ratify.py`'s `ratify` (its staged count, `AND
folded = false`) do, and `triage/handoff.py` reads `folded` and branches on
it (`_proof_status`; `_source_read`, whose rows `_source_stage` branches
on); outside that population, 0127's SQL functions also branch on
`s.folded` (`0127`:308-309, :349-350); corrected 2026-10-13, door 5101's A1
in its four rounds, cited by symbol so that no line number can rot).
Measured on `main` at `a2eed0dfb`
(`exchange/session-2026-10-11-claude/INV-STAGING-1-5099.md`, item 1), the
app role and the owner could rewrite a staged event in every column but
`tenant_id`, and the owner could delete or truncate it; only 0127's
`eh_staging_guard` kept its own literals.

The failure modes, written before migration 0131 and each one a probe here:
  1. a writer REWRITES a staged event — its literal, its payload (the body
     or the `_actor`), its card, its clock, its sequence or its id — and the
     fold seals the rewrite (5099's rows 1-8, 34, 35);
  2. the same rewrite of a row ALREADY FOLDED, so the read model and the
     chain diverge (5099's probe3, F2);
  3. a writer UN-FLIPS `folded`, and the fold seals one fact twice (row 36);
  4. the fold's flip smuggles a rewrite beside it — a payload respelled
     (`1.0` → `1.00`) that jsonb's own `=` calls equal;
  5. the owner DELETES or TRUNCATES staged events (rows 22, 23), with rows
     staged and with none;
  6. the guard over-reaches: it refuses a lawful INSERT or either of the
     fold's two writes (`store/fold.py`'s seal and quarantine flips), or it
     fires ahead of 0127's guard and takes 0127's refusals' names (row
     triggers fire in name order).

`spine_app`'s DELETE and TRUNCATE are refused by privilege (0116 grants it
neither), SQLSTATE 42501, before any trigger: asserted as what it is.

Every probe runs in its own transaction, rolled back, each refusal inside
a savepoint, so the database the class built is the one the migrations
built.

ponytail: the hide — a writer's own `folded` flip before the fold — is the
fold's own write and this guard admits it. 0143 gives that flip only to
`spine_fold`; the app producer can construct four staging columns but
cannot pre-mark or flip `folded`. The named keeper guards still run under
the privileged rollback-only fixture, while direct app/fold grants and an
actual ordinary-owner trigger-disable refusal are checked in
`test_fold_role_boundary`. A forged or backdated producer INSERT remains a
separate provenance question.
"""
import contextlib
import json
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
KEPT = "staging_rows_are_kept"           # 0131's row trigger
NEVER_TRUNCATED = "staging_never_truncated"  # 0131's statement trigger
EH = "eh_proof_immutable"                # 0127's, which fires first
# 0143 makes a producer's arbitrary UPDATE fail at the privilege boundary.
# The keeper's own named refusal is therefore driven as the privileged
# fixture; the deployed fold is separately driven on its one-column grant.
ROLES = ("owner",)
ACTOR = {"type": "system_job", "ref": "staging-kept-witness"}

#: Every column but `folded`, each with one rewrite (5099's rows 1-8). Each
#: rewrite always CHANGES the value: 5099's `staging_seq = 1` is a no-op on
#: the first row a fresh database stages, and 0127 admits a no-op (found by
#: this module's own red run on `main`).
REWRITES = {
    "literal": "literal = 'notice.approved'",
    "payload body": "payload = jsonb_set(payload, '{notice_id}', "
                    "'\"n-forged\"')",
    "payload _actor": "payload = jsonb_set(payload, '{_actor,ref}', "
                      "'\"someone-else\"')",
    "card_id": "card_id = gen_random_uuid()",
    "created_at": "created_at = '2020-01-01T00:00:00Z'",
    "staging_seq": "staging_seq = staging_seq + 1",
    "staging_id": "staging_id = gen_random_uuid()",
    # (round 3, 2026-10-13) the relabel: refused by 0131 BEFORE row security
    # sees it (a BEFORE trigger fires ahead of the policy's check); the
    # foreign key is checked after both, so the id need not exist.
    "tenant_id": "tenant_id = '00000000-0000-4000-8000-0000000000b2'",
}


class StagingKept(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    # ── fixtures ─────────────────────────────────────────────────────────
    @contextlib.contextmanager
    def _txn(self, role):
        """Privileged fixture assumes `role`; every transaction rolls back.

        `SET ROLE` here asks row guards and column grants. It is not a
        separate authenticated fold or ordinary-owner session; those are
        witnessed by the boundary/runtime modules.
        """
        with psycopg.connect(db_util.DSN) as c:
            try:
                with c.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                                (T1,))
                    if role in ("spine_app", "spine_fold"):
                        cur.execute(f"SET LOCAL ROLE {role}")
                    yield cur
            finally:
                c.rollback()

    def _stage(self, cur, literal="notice.drafted", payload=None):
        # A fold principal cannot construct the producer's staged fact.
        # In this rollback-only superuser fixture, switch to the app for
        # the lawful four-column constructor, then back to the fold for
        # the operation under test. Direct-login separation is witnessed
        # in test_fold_role_boundary and worker integration.
        as_fold = cur.execute("SELECT current_user").fetchone()[0] == "spine_fold"
        if as_fold:
            cur.execute("SET LOCAL ROLE spine_app")
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, gen_random_uuid(), %s, %s) "
            "RETURNING staging_id",
            (T1, literal, json.dumps(payload if payload is not None else {
                "notice_id": "n-kept", "audience_idx": 1.0,
                "_actor": ACTOR})))
        self.assertEqual(cur.rowcount, 1, "a lawful INSERT was not admitted")
        sid = cur.fetchone()[0]
        if as_fold:
            cur.execute("SET LOCAL ROLE spine_fold")
        return sid

    def _flip(self, cur, sid):
        """The fold's own write, byte for byte (`store/fold.py`)."""
        cur.execute("UPDATE spine.event_staging SET folded = true "
                    "WHERE tenant_id = %s AND staging_id = %s", (T1, sid))
        return cur.rowcount

    def _refused(self, cur, sql, params=(), *, name=KEPT, state="23514"):
        with self.assertRaises(psycopg.Error,
                               msg=f"ADMITTED: {sql}") as got:
            with cur.connection.transaction():
                cur.execute(sql, params)
        self.assertEqual(got.exception.sqlstate, state, str(got.exception))
        if name is not None:
            self.assertEqual(got.exception.diag.constraint_name, name,
                             f"refused by something other than {name}: "
                             f"{got.exception}")

    def _seat_0127(self, cur):
        """A 0127-guarded row, staged the lawful way: 0127's own trigger on
        an artifact INSERT as `spine_app` (`db/apply_harness.py`'s
        `probe_0127_governed_handoff`). Returns its staging_id."""
        cur.execute("SELECT operator_id FROM spine.operators WHERE "
                    "tenant_id = %s AND handle = 'dean-rivera' AND active",
                    (T1,))
        actor = str(cur.fetchone()[0])
        cur.execute(
            "SELECT g.release_id FROM spine.graph_releases g JOIN "
            "spine.releases r USING (release_id) WHERE g.tenant_id = %s "
            "AND r.kind = 'graph' ORDER BY r.ratified_at DESC, "
            "r.release_id DESC LIMIT 1", (T1,))
        graph = str(cur.fetchone()[0])
        body = {"request_id": str(uuid.uuid4()), "replaces_artifact_id": None,
                "reason": "Fictional staging witness authority.",
                "owner_handle": "dean-rivera",
                "contacts": [{"contact_ref": "fictional-staging-desk",
                              "endpoint": "555-0142"}],
                "template_id": "fictional_referral_v1", "mode": "fake_auto"}
        cur.execute("SET LOCAL ROLE spine_app")
        cur.execute("SELECT set_config('app.handoff_actor_id', %s, true)",
                    (actor,))
        cur.execute(
            "INSERT INTO spine.emergency_handoff_artifacts (tenant_id, "
            "request_id, request_snapshot) VALUES (%s, %s, %s)",
            (T1, body["request_id"], json.dumps({
                "action": "ratify", "tenant_id": T1, "actor_id": actor,
                "body": body, "graph_release_ref": graph})))
        cur.execute("SELECT staging_id FROM spine.event_staging WHERE "
                    "tenant_id = %s AND literal = "
                    "'emergency_handoff.artifact_ratified' AND "
                    "payload->>'request_id' = %s", (T1, body["request_id"]))
        rows = cur.fetchall()
        self.assertEqual(len(rows), 1, "0127 staged no artifact fact")
        return rows[0][0]

    def _update(self, clause):
        return (f"UPDATE spine.event_staging SET {clause} "
                "WHERE tenant_id = %s AND staging_id = %s")

    # ── 1, 2 · every rewrite, unfolded and folded ────────────────────────
    def test_every_REWRITE_of_a_staged_event_is_REFUSED_BY_NAME(self):
        for role in ROLES:
            for folded in (False, True):
                with self._txn(role) as cur:
                    sid = self._stage(cur)
                    if folded:
                        self.assertEqual(self._flip(cur, sid), 1)
                    for column, clause in REWRITES.items():
                        with self.subTest(role=role, folded=folded,
                                          column=column):
                            self._refused(cur, self._update(clause),
                                          (T1, sid))

    # ── 3, 4 · the one write a staged event admits ───────────────────────
    def test_the_FOLDS_FLIP_is_the_ONE_write_and_it_carries_nothing(self):
        """Drive the fold grant under a privileged role-switching fixture.

        Actual authenticated app/fold separation is tested in the worker
        journey; actual ordinary-owner DDL refusal is in the boundary module.
        """
        for role in ("spine_fold", "owner"):
            with self.subTest(role=role), self._txn(role) as cur:
                sid = self._stage(cur)
                self.assertEqual(self._flip(cur, sid), 1,
                                 "the fold's own flip was refused")
                cur.execute("SELECT folded FROM spine.event_staging WHERE "
                            "tenant_id = %s AND staging_id = %s", (T1, sid))
                self.assertIs(cur.fetchone()[0], True)
                # the un-flip: one staged fact sealed twice (5099's row 36)
                self._refused(cur, self._update("folded = false"), (T1, sid))
                # the re-flip, true -> true, and a no-op on an unfolded row:
                # nothing lawful writes either (the fold flips each row once,
                # under its tenant's chain_state lock), so 0131 refuses both
                self._refused(cur, self._update("folded = true"), (T1, sid))
                noop = self._stage(cur)
                self._refused(cur, self._update("folded = folded"),
                              (T1, noop))
                # the flip with a respelled number beside it: jsonb's `=`
                # calls 1.0 and 1.00 equal; the staged bytes are not.
                other = self._stage(cur)
                self._refused(cur, self._update(
                    "folded = true, payload = jsonb_set(payload, "
                    "'{audience_idx}', '1.00')"), (T1, other),
                    name=None if role == "spine_fold" else KEPT,
                    state="42501" if role == "spine_fold" else "23514")
                # …and a CASE-ONLY rewrite beside it ("n-kept" -> "N-KEPT"),
                # a true change under jsonb's own `=` (round 4; door 5102's
                # round-2 A1: a case-folded comparison, D11, passed before)
                cased = self._stage(cur)
                self._refused(cur, self._update(
                    "folded = true, payload = jsonb_set(payload, "
                    "'{notice_id}', '\"N-KEPT\"')"), (T1, cased),
                    name=None if role == "spine_fold" else KEPT,
                    state="42501" if role == "spine_fold" else "23514")
            # THE FLIP CARRYING A REWRITE, every column, each on a FRESH
            # unfolded row (round 3; door 5102's B1). Driven alone, a
            # rewrite is refused by `NOT OLD.folded AND NEW.folded` whatever
            # the whole-row comparison says; beside the flip, only that
            # comparison can refuse it. Door 5102's sabotage D1 dropped
            # `literal` from the comparison and every witness stayed green.
            with self._txn(role) as cur:
                for column, clause in REWRITES.items():
                    with self.subTest(role=role, flip_with=column):
                        fresh = self._stage(cur)
                        self._refused(cur, self._update(
                            "folded = true, " + clause), (T1, fresh),
                            name=None if role == "spine_fold" else KEPT,
                            state="42501" if role == "spine_fold" else "23514")

    def test_the_APP_PRODUCER_cannot_flip_a_staged_fact(self):
        with self._txn("spine_app") as cur:
            sid = self._stage(cur)
            self._refused(cur, self._update("folded = true"), (T1, sid),
                          name=None, state="42501")

    # ── 5 · delete and truncate ──────────────────────────────────────────
    def test_DELETE_is_REFUSED_for_the_owner_BY_NAME_and_by_PRIVILEGE_for_the_app(
            self):
        with self._txn("owner") as cur:
            for folded in (False, True):
                with self.subTest(role="owner", folded=folded):
                    sid = self._stage(cur)
                    if folded:
                        self.assertEqual(self._flip(cur, sid), 1)
                    self._refused(cur, "DELETE FROM spine.event_staging "
                                       "WHERE tenant_id = %s AND "
                                       "staging_id = %s", (T1, sid))
        with self.subTest(role="spine_app"), self._txn("spine_app") as cur:
            sid = self._stage(cur)
            self._refused(cur, "DELETE FROM spine.event_staging WHERE "
                               "tenant_id = %s AND staging_id = %s",
                          (T1, sid), name=None, state="42501")

    def test_TRUNCATE_is_REFUSED_BY_NAME_with_rows_staged_and_with_none(self):
        with self.subTest(staged=0), self._txn("owner") as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging")
            self.assertEqual(cur.fetchone()[0], 0,
                             "the class database already stages rows, so "
                             "this leg is not the empty table it claims")
            self._refused(cur, "TRUNCATE spine.event_staging",
                          name=NEVER_TRUNCATED)
        with self.subTest(staged=1), self._txn("owner") as cur:
            self._stage(cur)
            self._refused(cur, "TRUNCATE spine.event_staging",
                          name=NEVER_TRUNCATED)
        with self.subTest(role="spine_app"), self._txn("spine_app") as cur:
            self._stage(cur)
            self._refused(cur, "TRUNCATE spine.event_staging",
                          name=None, state="42501")

    # ── 6 · no over-reach: 0127's names, the INSERT, the fold ────────────
    def test_0127s_GUARD_FIRES_FIRST_and_KEEPS_ITS_NAMES(self):
        for role in ROLES:
            with self.subTest(role=role), self._txn("owner") as cur:
                sid = self._seat_0127(cur)
                if role == "owner":
                    cur.execute("RESET ROLE")
                for column, clause in REWRITES.items():
                    with self.subTest(role=role, column=column):
                        self._refused(cur, self._update(clause), (T1, sid),
                                      name=EH)
                if role == "owner":
                    self._refused(cur, "DELETE FROM spine.event_staging "
                                       "WHERE tenant_id = %s AND "
                                       "staging_id = %s", (T1, sid), name=EH)
                    self._refused(cur, "TRUNCATE spine.event_staging",
                                  name=EH)
                self.assertEqual(self._flip(cur, sid), 1,
                                 "0127's row lost the fold's flip")

    def test_a_lawful_INSERT_is_admitted_and_BOTH_of_the_folds_flips_run(self):
        """The fixture assumes fold's database role for its two writes.

        One row seals (`fold.py`'s seal flip), one human-act row without a
        human is quarantined, and both end folded. This is a grant/keeper
        test, not an authenticated-connection separation test.
        """
        with self._txn("spine_fold") as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s AND NOT folded", (T1,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "rows were already waiting, so the fold's "
                             "counts below are not these two rows'")
            good = self._stage(cur)
            poison = self._stage(cur, "quarantine.readmitted",
                                 {"quarantine_id": "q-kept"})
            self.assertEqual(fold_staging(cur.connection, tenant_id=T1),
                             {"sealed": 1, "quarantined": 1})
            cur.execute("SELECT staging_id FROM spine.event_staging WHERE "
                        "tenant_id = %s AND folded ORDER BY staging_seq",
                        (T1,))
            self.assertEqual([r[0] for r in cur.fetchall()], [good, poison])
            cur.execute("SELECT literal, actor_ref FROM spine.events WHERE "
                        "tenant_id = %s", (T1,))
            self.assertEqual(cur.fetchall(),
                             [("notice.drafted", ACTOR["ref"])])


if __name__ == "__main__":
    unittest.main()
