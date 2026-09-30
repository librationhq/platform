*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay in this copy; nothing else differs from the report the agent wrote.*

*Landed copy: 4 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the maker's hand-back message: the harness refused the maker's own `Write` of this file, and the maker did not route around that. The scratch files beside this file are the maker's own.*

MAKER 4668. The harness refused writing a report file (the refusal read: "Subagents should return findings as text, not write report files"), so as the brief says, this is the whole report as text. I did not route around the refusal. The scratch builder `build_report.py` was never run.

# REPORT: MAKER 4668, PR-120 human-act census extension

**Effort.** I am Claude Opus 5.5. My definition pins xhigh effort; the founder asked for high. I ran as defined. I spawned no agents.

## Summary
- **Result:** both failures reproduced at `f5c4a84d`, both teeth are cured, and the module is green: `Ran 10 tests in 18.349s` / `OK`.
- **Where:** one path only, `packages/spine/tests/test_human_act_actor.py`, committed locally as `2373b9a6`. **Not pushed, and no pull request opened.**
- **σ(b) came out the other way.** The brief predicted the fold would still quarantine a copy that declares a `system_job` actor. It **sealed** it instead: `{'sealed': 1, 'quarantined': 0}`, for both literals. That is ruling P-5's line in `fold.py`: a declared machine actor folds, and only a missing actor is refused. So the committed no-human leg witnesses an **absent** actor, and a declared machine actor turns it red.
- **A fixture change the brief did not name.** 0127's staging guard refuses to DELETE the two artifact facts (`eh_proof_immutable`). With the old `setUp`, all 9 tests after tooth one errored. `setUp` now leaves those two literals in place; they are already folded, so no later fold reads them.

## 1. Tip, worktree, branch, commit
- **Pin check:** `git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" rev-parse HEAD` printed `f5c4a84db8a5d7e285c543225e583c67eb68f730`, matching the pin.
- **Worktree (WT):** `~/Work/.libration-platform-worktrees/gh-human-act-census-4668`, created with the brief's exact `worktree add` command, which printed `HEAD is now at f5c4a84d …`. W2 was never edited.
- **Branch:** `claude/gh-human-act-census-4668`.
- **Commit:** `2373b9a606499b9c39d125bd1d32fedfad815eb3`, tree `87bcdf5d0f859ac62ab02684bbaa02c187b67f3f`, parent `f5c4a84d`.
- **Not pushed:** `git -C <WT> ls-remote --heads origin claude/gh-human-act-census-4668 | wc -l` printed `0`.
- **Trailers:** `git log -1 --format=%B | git interpret-trailers --parse` prints:
  ```
  Landing-Basis: founder 2026-09-29 · PR120 human-act census extension under live continuation
  Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
  Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>
  Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>
  ```

## 2. The file changed

| path | numstat | `wc -l` before → after | sha256 before (16) | sha256 after (16) |
|---|---|---|---|---|
| `packages/spine/tests/test_human_act_actor.py` | `180 3` | 852 → 1029 | `2e30efd7fd4955a9` | `bf949250b5791ab7` |

- The before hash comes from `git show f5c4a84d:<path> | shasum -a 256`; the after hash from `git show HEAD:<path> | shasum -a 256`.
- `git status --porcelain` printed nothing after the commit.
- `store/fold.py` was never written; its WT sha256 is `3985c1f1ffc0c2d0`.

## 3. Pre-state (step 1)
- `docker info` returned `29.8.1`, exit 0.
- The container filter `docker ps -a --filter name=spine-intake-test-pg-4668` printed nothing (exit 0).
- My container is `spine-intake-test-pg-4668` on port 5501+4668 = 6169.
- Volumes by id prefix, with their owners:
  ```
  2c8255397d4b1bd7 owners=[spine-intake-test-pg-4663,]
  7e6cf19d90f2e3bc owners=[]
  9cd26430b60120b6 owners=[]
  892c55f819e6b083 owners=[spine-intake-test-pg-1019,]
  b68ff35d9c18858a owners=[]
  d8b0b02e6ac8af99 owners=[spine-intake-test-pg-732,]
  d79c49f514f0f0e9 owners=[]
  ```

## 4. Red (untouched WT at f5c4a84d)
`env -C "<WT>" SPINE_TEST_WORKER=4668 python3 -B -m unittest -v packages.spine.tests.test_human_act_actor` exited 1:
```
ERROR: test_EVERY_member_REFUSES_without_its_human_and_SEALS_with_one (packages.spine.tests.test_human_act_actor.HumanActActor.test_EVERY_member_REFUSES_without_its_human_and_SEALS_with_one)
  File ".../test_human_act_actor.py", line 532, in test_EVERY_member_REFUSES_without_its_human_and_SEALS_with_one
    payload = _HUMAN_ACT_PAYLOADS[literal]
KeyError: 'emergency_handoff.artifact_ratified'

FAIL: test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED (...)
  File ".../test_human_act_actor.py", line 601, in test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED
    self.assertEqual(
        sorted(found), sorted(HUMAN_ACTOR_SITES),
AssertionError: Lists differ: ['ass[239 chars]iage/handoff.py', 'triage/ratify.py', 'triage/[48 chars].py'] != ['ass[239 chars]iage/ratify.py', 'triage/release.py', 'verific[27 chars].py']
First differing element 12:
'triage/handoff.py'
'triage/ratify.py'
...
-  'triage/handoff.py',
...
Ran 10 tests in 15.841s
FAILED (failures=1, errors=1)
```
The full capture is in scratch at `4668/red.txt`.

## 5. The AST count
`env -C "<WT>" python3 -B -c 'import ast,pathlib; p=pathlib.Path("packages/spine/triage/handoff.py"); t=ast.parse(p.read_text(encoding="utf-8")); hits=[n.lineno for n in ast.walk(t) if isinstance(n,ast.Constant) and n.value=="human"]; print(len(hits), sorted(hits))'` printed `2 [355, 381]`.

Both hits are inside `_proof_status`, which reads the sealed proof; neither produces anything. This matches the root's count of 2.

## 6. The setUp obstacle, driven before the fix
I added the card-free arm first and ran the module with the original `setUp`:
- Tooth one went `ok`.
- The other 9 tests errored in `setUp` with `psycopg.errors.CheckViolation: eh_proof_immutable`, raised by `PL/pgSQL function spine.eh_staging_guard() line 16 at PERFORM` on the `DELETE FROM spine.event_staging WHERE tenant_id=%s`.
- Summary: `Ran 10 tests in 16.350s` / `FAILED (errors=9)`, exit 1.

The fix is `DELETE … AND literal <> ALL(%s)` over `sorted(_CARD_FREE_HUMAN_ACTS)`. The rows it leaves are folded, and the fold only selects `folded = false`.

## 7. The hunks (`git diff f5c4a84d 2373b9a6`)
```diff
@@ -124,15 +124,35 @@ import psycopg  # noqa: E402
 from packages.spine.api.app import ReportIn  # noqa: E402
+from packages.spine.api.session import WitnessedOperator  # noqa: E402
 from packages.spine.intake.damper import submit_report  # noqa: E402
@@
 from packages.spine.tests import db_util  # noqa: E402
+from packages.spine.triage.handoff import (  # noqa: E402
+    ratify_artifact, revoke_artifact)
 
 T = "00000000-0000-4000-8000-0000000000f5"
 
+#: **THE HUMAN-ACT LITERALS THAT CARRY NO CARD — 0127's `card_scope` arm,
+#: copied, not chosen.** 0127 re-cuts `spine.events.card_scope` with one arm
+#: of its own: `card_id IS NULL AND payload ? 'scope' AND literal IN
+#: ('emergency_handoff.artifact_ratified','emergency_handoff.artifact_revoked')`
+#: — exactly these two — and its `eh_artifact_shape` refuses either one ON a
+#: card, at staging and at the seal. They are the tenant's standing authority
+#: and its reversal, not an act on any report. The generic `_stage(card, …)`
+#: therefore cannot drive them, and tooth one gives them their own arm (see
+#: `_card_free_legs`): an ARM that drives them, never an exclusion that skips
+#: them.
+# ponytail: copied from 0127's SQL, not read from the database; derive it
+# from `pg_get_constraintdef` of `card_scope` if a later migration adds a
+# third card-free human act.
+_CARD_FREE_HUMAN_ACTS = frozenset({
+    "emergency_handoff.artifact_ratified",
+    "emergency_handoff.artifact_revoked"})
+
@@ -285,6 +305,7 @@ HUMAN_ACTOR_SITES = {
     # ── NOT staging writers: the ENFORCER and a READ ──
+    # (and, since PR-120, a SECOND read — `triage/handoff.py`, last below)
@@ -301,6 +322,27 @@ HUMAN_ACTOR_SITES = {
     "notify/confession.py": (1, ()),
+    # PR-120 (0127, the governed emergency handoff): THE PIN'S SECOND TOOTH
+    # FIRED on `triage/handoff.py`, and this is its answer. TWO mentions and
+    # NEITHER is a producer: both sit in `_proof_status`, comparing the
+    # artifact's `ratification_proof` `_actor` with `{"type": "human", …}`
+    # and the sealed row's actor with `("human", ratified_by)` — a READER of
+    # the sealed proof. The PRODUCER is 0127's own SQL: `eh_artifact_record`
+    # and `eh_revocation_record` stage both facts card-free, the ratifying
+    # human's `_actor` carried in `ratification_proof` and the revoking
+    # human's in the revocation's payload — a writer this sweep of `*.py`
+    # cannot see (the docstring's class D: a human-act literal no scan of a
+    # module can find), so the two literals are listed HERE BY HAND, unlike
+    # the reads above that list none: nothing else names them to the
+    # classification check. Their human is held at the fold by `fold.py`'s
+    # `HUMAN_ACT_LITERALS` (tooth one drives both, card-free), and the
+    # ratification's once more by `eh_artifact_proof`, which refuses as
+    # authority a proof whose actor is not the ratifying human.
+    # ponytail: SQL producers are hand-listed; a later migration staging a
+    # human act from SQL is invisible here until a sweep of `db/migrations`
+    # for `INSERT INTO spine.event_staging` literals joins this one.
+    "triage/handoff.py": (2, ("emergency_handoff.artifact_ratified",
+                              "emergency_handoff.artifact_revoked")),
@@ -401,6 +443,24 @@ _HUMAN_ACT_PAYLOADS = {
+    # PR-120 (0127): the two card-free artifact facts. **Not staged payloads
+    # — REQUEST BODIES**, because nobody can type theirs: 0127 derives it
+    # (ids, sha256, clock) from the artifact and revocation rows, and its
+    # staging guard refuses any other. These are what the production path
+    # takes (`ratify_artifact`'s `artifact_body`, `revoke_artifact`'s
+    # `reason_body`); tooth one's card-free arm drives them through it, and
+    # the payload each leg stages is the one 0127 staged.
+    "emergency_handoff.artifact_ratified": {
+        "request_id": "00000000-0000-4000-8000-0000000000e1",
+        "replaces_artifact_id": None,
+        "reason": "Fictional campus approves its simulated safety ladder.",
+        "owner_handle": "dean-rivera",
+        "contacts": [{"contact_ref": "fictional-safety-desk",
+                      "endpoint": "555-0142"}],
+        "template_id": "fictional_referral_v1", "mode": "fake_auto"},
+    "emergency_handoff.artifact_revoked": {
+        "request_id": "00000000-0000-4000-8000-0000000000e2",
+        "reason": "Fictional exercise over; the ladder is withdrawn."},
@@ -415,6 +475,29 @@ class HumanActActor(unittest.TestCase):
             cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
+            # PR-120: 0127's standing-authority producer reads three things ON
+            # THIS campus — `synthetic` (above; `handoff._start` refuses all
+            # but the fictional enclosure), an active seat to ratify as, and
+            # a graph release to pin. The last two are COPIED from the 0001
+            # seed campus, the rows `test_governed_handoff`'s isolated fixture
+            # copies, so no seat and no release is invented here.
+            cur.execute(
+                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
+                "ontology_release, compiled_from) SELECT %s, release_id, "
+                "ontology_release, compiled_from FROM spine.graph_releases "
+                "WHERE tenant_id = %s", (T, db_util.TENANT))
+            cur.execute(
+                "INSERT INTO spine.operators (tenant_id, handle, "
+                "display_name, password_hash) SELECT %s, handle, "
+                "display_name, password_hash FROM spine.operators WHERE "
+                "tenant_id = %s AND handle = 'dean-rivera' RETURNING "
+                "operator_id, handle, display_name", (T, db_util.TENANT))
+            seat = cur.fetchone()
+        # The witnessed seat the console would hand the producer (`_start`
+        # and `_request` read its tenant, id and handle).
+        cls.operator = WitnessedOperator(
+            operator_id=str(seat[0]), handle=seat[1], display_name=seat[2],
+            tenant_id=T, campus="human-act")
@@ -424,8 +507,14 @@ class HumanActActor(unittest.TestCase):
             cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
-            cur.execute("DELETE FROM spine.event_staging WHERE tenant_id=%s",
-                        (T,))
+            # PR-120: 0127's staging guard REFUSES deleting its two artifact
+            # facts (`eh_proof_immutable` — they are the standing
+            # authority's proof). Driven: with the unnarrowed DELETE, every
+            # test after tooth one's card-free arm ERRORED here. They are
+            # left, FOLDED — and a folded row is inert to every later fold.
+            cur.execute("DELETE FROM spine.event_staging WHERE tenant_id=%s "
+                        "AND literal <> ALL(%s)",
+                        (T, sorted(_CARD_FREE_HUMAN_ACTS)))
@@ -451,6 +540,85 @@ class HumanActActor(unittest.TestCase):
+    def _card_free_legs(self, literal):
+        """**TOOTH ONE'S CARD-FREE ARM** — 0127's two artifact facts, both
+        legs, through the production path (`_CARD_FREE_HUMAN_ACTS` says why
+        the generic `_stage(card, …)` cannot carry them).
+
+        **THE LEGS RUN IN THE OTHER ORDER HERE, AND THAT IS THE PRODUCER'S.**
+        The generic loop stages the no-human leg first; here 0127's own
+        trigger stages the fact WITH its human the moment the artifact (or
+        its revocation) is written, so the human leg is first and the
+        no-human leg strips `_actor` from the very payload 0127 staged —
+        which the staging guard admits (its shape check reads the payload
+        without `_actor`), leaving the refusal to the fold.
+
+        **THE COUNTS ARE EXACT BY CONSTRUCTION, AND ASSERTED.** `setUp`
+        leaves nothing unfolded for T and every leg before this one folds
+        what it stages, so the producer's row must be the ONLY row pending;
+        that is asserted before the fold, not assumed.
+
+        The revocation needs a ratified artifact: the ratified literal sorts
+        first and makes it. If that leg did not run, this one says so."""
+        body = _HUMAN_ACT_PAYLOADS[literal]
+        if literal == "emergency_handoff.artifact_ratified":
+            _status, made = ratify_artifact(
+                self.conn, tenant_id=T, operator=self.operator, body=body)
+            handle = made["ratified_by"]
+        else:
+            # ponytail: two producers, two branches; a third card-free
+            # literal gets its own branch here, not this one.
+            head = self._q("SELECT artifact_id FROM "
+                           "spine.emergency_handoff_heads WHERE tenant_id=%s",
+                           T)
+            if not head:
+                self.fail(
+                    f"{literal}: no ratified artifact on this campus to "
+                    "revoke — the artifact_ratified leg makes it, and it "
+                    "did not run (is that literal still in "
+                    "HUMAN_ACT_LITERALS?)")
+            handle = revoke_artifact(
+                self.conn, tenant_id=T, operator=self.operator,
+                artifact_id=str(head[0][0]), body=body)["revoked_by"]
+        pending = self._q("SELECT card_id, literal, payload FROM "
+                          "spine.event_staging WHERE tenant_id=%s "
+                          "AND folded=false", T)
+        self.assertEqual(
+            [(c, lit, p.get("_actor")) for c, lit, p in pending],
+            [(None, literal, {"type": "human", "ref": handle})],
+            f"0127 did not stage {literal} as ONE card-free row carrying "
+            f"its human — or something else is pending for this campus, "
+            f"and the fold's counts below would not be this fact's alone")
+        staged = pending[0][2]
+
+        def card_free_seals():
+            return self._q("SELECT literal, actor_type, actor_ref FROM "
+                           "spine.events WHERE tenant_id=%s AND card_id "
+                           "IS NULL AND literal=%s ORDER BY seq", T, literal)
+
+        with self.subTest(literal=literal, human=True):
+            self.assertEqual(
+                fold_staging(self.conn, tenant_id=T),
+                {"sealed": 1, "quarantined": 0},
+                f"{literal} was refused WITH its human — the cure has "
+                f"become a wall in front of the act it exists to record")
+            self.assertEqual(card_free_seals(), [(literal, "human", handle)])
+        with self.subTest(literal=literal, human=False):
+            self._stage(None, literal,
+                        {k: v for k, v in staged.items() if k != "_actor"})
+            self.assertEqual(
+                fold_staging(self.conn, tenant_id=T),
+                {"sealed": 0, "quarantined": 1},
+                f"{literal} folded with no human behind it")
+            self.assertEqual(
+                self._q("SELECT reason FROM spine.staging_quarantine "
+                        "WHERE tenant_id=%s ORDER BY created_at DESC "
+                        "LIMIT 1", T)[0][0],
+                f"human-act literal without its human: {literal}")
+            self.assertEqual(
+                card_free_seals(), [(literal, "human", handle)],
+                f"a second {literal} reached the chain beside the human's")
+
@@ -527,8 +695,17 @@ class HumanActActor(unittest.TestCase):
-        tooth, and that is what the source sweep below is for."""
+        tooth, and that is what the source sweep below is for.
+
+        **"On its own card" is not true of two members (PR-120).** 0127's
+        two artifact facts carry NO card by their own shape, so they take
+        `_card_free_legs` — the same two legs, driven card-free through the
+        production path, human leg first because the producer stages it.
+        Every other member runs the loop below unchanged."""
         for literal in sorted(HUMAN_ACT_LITERALS):
+            if literal in _CARD_FREE_HUMAN_ACTS:
+                self._card_free_legs(literal)
+                continue
             payload = _HUMAN_ACT_PAYLOADS[literal]
```
Context lines are trimmed with `@@`; every `+` and `-` line is shown in full. The complete diff is in scratch at `4668/hunks.diff`.

Tooth one's generic loop body is byte-identical for every incumbent literal; the only addition is the dispatch placed before it. The test count stays 10, because the arm adds subtests, not methods.

## 8. Every run: summary line and exit code
All runs used `SPINE_TEST_WORKER=4668` from WT's root. Runs 4 to 8 used intermediate bytes (sha256 `5601e3c00fb22482`), which differ from the committed bytes only in comments and one line wrap. Runs 9 to 15 used the committed bytes (`bf949250…`).

| # | run | result | exit |
|---|---|---|---|
| 1 | module, untouched worktree (red) | `Ran 10 tests in 15.841s` / `FAILED (failures=1, errors=1)` | 1 |
| 2 | module, card-free arm added but old `setUp` | `Ran 10 tests in 16.350s` / `FAILED (errors=9)` | 1 |
| 3 | module, with the `setUp` fix | `Ran 10 tests in 16.534s` / `OK` | 0 |
| 4 | σ(a) | `Ran 10 tests in 17.387s` / `FAILED (failures=2)` | 1 |
| 5 | σ(b), tooth one only | `Ran 1 test in 16.833s` / `FAILED (failures=2)` | 1 |
| 6 | `test_suite_integrity` | `Ran 6 tests in 35.236s` / `OK`; archmap `byte-equal to regeneration` | 0 / 0 |
| 7 | `test_tenancy_guard` | `Ran 11 tests in 17.380s` / `OK` | 0 |
| 8 | module, green after σ | `Ran 10 tests in 17.070s` / `OK` | 0 |
| 9 | module, committed bytes | `Ran 10 tests in 17.215s` / `OK` | 0 |
| 10 | σ(a), committed bytes | `Ran 10 tests in 19.868s` / `FAILED (failures=2)` | 1 |
| 11 | σ(b), committed bytes | `Ran 1 test in 17.457s` / `FAILED (failures=2)` | 1 |
| 12 | module, green after σ | `Ran 10 tests in 18.349s` / `OK` | 0 |
| 13 | `test_suite_integrity` | `Ran 6 tests in 35.895s` / `OK` | 0 |
| 14 | `test_tenancy_guard` | `Ran 11 tests in 19.027s` / `OK` | 0 |
| 15 | `python3 -B tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` | 0 |

## 9. σ results (scratch only)
No file in WT was changed for either mutation. `git status` showed only the one intended file before the commit.

**σ(a): `artifact_ratified` removed from the set.** The runner `4668/sigma_a.py` removes `emergency_handoff.artifact_ratified` in memory from `fold.HUMAN_ACT_LITERALS` and from the test module's imported name. It printed `SIGMA_A members: 22 artifact_ratified in set: False`.
- **Tooth two went red at its classification `assertIn`:**
  `AssertionError: 'emergency_handoff.artifact_ratified' not found in frozenset({...}) : triage/handoff.py seals 'emergency_handoff.artifact_ratified' with a human actor and the literal is in neither set — the exact hole the F5 docket named, one literal over`
- **Tooth one also went red, on the arm's named fail:**
  `AssertionError: emergency_handoff.artifact_revoked: no ratified artifact on this campus to revoke — the artifact_ratified leg makes it, and it did not run (is that literal still in HUMAN_ACT_LITERALS?)`
- Summary: `Ran 10 tests in 19.868s` / `FAILED (failures=2)`.

**σ(b): the no-human copy staged with `_actor = {"type":"system_job","ref":"x"}`.** This used a scratch copy, `4668/sigma_b/test_sigma_b.py`, with a one-hunk diff at line 608 and nothing else changed. Output:
```
FAIL: ... (literal='emergency_handoff.artifact_ratified', human=False)
AssertionError: {'sealed': 1, 'quarantined': 0} != {'sealed': 0, 'quarantined': 1}
 : emergency_handoff.artifact_ratified folded with no human behind it
FAIL: ... (literal='emergency_handoff.artifact_revoked', human=False)
AssertionError: {'sealed': 1, 'quarantined': 0} != {'sealed': 0, 'quarantined': 1}
 : emergency_handoff.artifact_revoked folded with no human behind it
Ran 1 test in 17.457s
FAILED (failures=2)
```
- **The prediction "the fold must still quarantine" is refuted.** The fold sealed the declared machine actor.
- This is the line ratified as P-5 in `store/fold.py`: a missing actor is refused, and an explicit machine declaration folds faithfully.
- The governed module asserts the same line. `test_z_loader_refuses_an_explicit_machine_counterexample_after_folding` counts one sealed `system_job` artifact event. 0127's own ELSE-arm comment reads "An explicit machine counterexample or missing actor remains fold-visible".
- So the committed leg pins the absent-actor refusal, and a declared machine actor turns it red. Whether the founder wants a declared machine refused on these two literals is his ruling to make. I did not change the test or the fold for it.

## 10. What the brief asked that I did not do, or did differently
1. **The `setUp` change was not named in the brief.** It is required and was driven (§6).
2. **I ran `test_tenancy_guard`**, which the brief's step 4 does not list. The standing wall requires it for any change that adds SQL, and this change adds two statements. Its sweeps skip `/tests/`, so its green result says nothing about my two statements.
3. **σ(a) was done in memory, not on a scratch copy of `fold.py`.** I argue it is equivalent: `fold_staging` reads the module global at call time, and the AST count of `fold.py` does not depend on the set's contents. I did not separately drive it with a file copy.
4. **I did not import the governed module's fixtures, because doing so is not clean.**
   - `handoff_isolated_store_fixture` mints a random tenant, patches `db_util.TENANT`, and builds a TestClient.
   - `handoff_ratify` goes through an HTTP login on the seed tenant.
   - Instead, I copied the seed's `graph_releases` rows and the `dean-rivera` seat onto T in this module's `setUpClass`. I did not copy `graph_nodes` or `graph_edges`, because the producer reads only the release id.
5. **Registry placement.** The `triage/handoff.py` entry sits in the "NOT staging writers" section. The section heading is byte-identical, with one added line under it.
6. **Trailer.** The brief's three lines are exact. I added `Co-Authored-By: Claude Opus 5.5` inside the same unbroken paragraph, because the harness's attribution rule asks for it.
7. **I did not assert `ratify_artifact`'s status code (201).** The arm asserts the staged row and the fold instead.
8. **I did not re-drive or edit the module docstring's historical sabotage counts** (for example "12 failures" and "3's eight no-human legs"). They predate the set's growth.
9. **No push, no pull request.** The report file was refused by the harness, so this text is the report.

## 11. What I could not verify
- **The full oracle and CI were not run** (forbidden), so the shard behaviour of this module under `statespec_shards` is not measured.
- **Tooth two's incumbent message is not accurate for this entry.** It says "{module} seals {literal}", but `handoff.py` only reads. I left that wording unchanged.
- **The brief's line citations** (0127 :292–316, :653–654, :676–677, :1609–1624, :1671–1675, :1849–1850; `handoff.py` :189–201, :249, :287, :355, :381) were read and matched in WT at `f5c4a84d`. I cannot say whether they still match on any other tree.

## 12. Revert command
`git -C "~/Work/.libration-platform-worktrees/gh-human-act-census-4668" revert --no-edit 2373b9a606499b9c39d125bd1d32fedfad815eb3`

The branch is unpushed, so not landing it also leaves `main` untouched.

## 13. Closure
- `docker ps -a --filter name=spine-intake-test-pg-4668` printed nothing (exit 0). `db_util.stop_db` ran `docker rm -f -v` after every run.
- Volumes afterwards:
  ```
  7e6cf19d90f2e3bc owners=[]
  9cd26430b60120b6 owners=[]
  892c55f819e6b083 owners=[spine-intake-test-pg-1019,]
  b68ff35d9c18858a owners=[]
  d8b0b02e6ac8af99 owners=[spine-intake-test-pg-732,]
  d79c49f514f0f0e9 owners=[]
  e2bbd1372215edf5 owners=[spine-intake-test-pg-4670,]
  ```
- None of these volumes belongs to 4668. The four ownerless ids were all in the pre-state list. `2c8255397d4b1bd7` (4663's) is gone and `e2bbd1372215edf5` (4670's) is new; both belong to other workers.

Scratch files are all under `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4668/`: the run captures, `sigma_a.py`, `sigma_b/test_sigma_b.py`, `hunks.diff`, `commit-msg.txt`, and `build_report.py` (never run).
