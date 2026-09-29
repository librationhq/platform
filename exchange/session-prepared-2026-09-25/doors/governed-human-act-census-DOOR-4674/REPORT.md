*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the door's hand-back message: the harness's standing instruction to sub-agents refused the door's own report file, and the door did not route around that. The scratch files beside this file are the door's own.*

# DOOR 4674: review of maker 4668's `2373b9a6` (PR-120 human-act census meets 0127's two card-free artifact literals)

I am DOOR 4674 (Claude Opus 5.5). My definition pins xhigh effort; the founder asked for high. I ran as defined. I built none of this and spawned no agents.

**Where this report is.** It is returned as text and was not written to `…/scratchpad/4674/REPORT.md`. The harness's standing instruction to this sub-agent forbids writing report `.md` files, which is the same refusal the maker met. I did not route around it. My scratch files are under `…/scratchpad/4674/` and hold only scripts and captures: `ast_walk.py`, `loop_cmp.py`, `fn_cmp.py`, `dict_cmp.py`, `attack.py`/`attack.txt`, `sigma.py`/`sigma.txt`, `green_head.txt`, `red_w2.txt`, `integrity.txt`, `volumes_pre.txt`/`volumes_post.txt`, `commit_msg.txt`, `numstat.txt`.

## Evidence, item by item

**Pin.** WT is `~/Work/.libration-platform-worktrees/gh-human-act-census-4668`.
- `git -C <WT> rev-parse HEAD` printed `2373b9a606499b9c39d125bd1d32fedfad815eb3`, and `status --porcelain` printed nothing.
- Parent is `f5c4a84db8a5d7e285c543225e583c67eb68f730`; branch is `claude/gh-human-act-census-4668`.
- `ls-remote --heads origin <branch> | wc -l` printed `0`, so the branch is unpushed.
- WT porcelain was still empty after my last run. I wrote nothing in WT or W2.

**1. The disclosures, re-derived.**
- **AST count.** I ran the test's own walk (`test_human_act_actor.py:767–776`), with line numbers added, over WT. It printed `triage/handoff.py 2 [355, 381]`.
  - Both hits are inside `_proof_status` (`handoff.py:346–394`): `:354–355` is `expected.get("_actor") != {"type": "human", "ref": row["ratified_by"]}`, and `:381` is `(typ, ref) != ("human", row["ratified_by"])`.
  - This matches the root's count of 2 at :355 and :381.
  - The whole census is 17 modules. The same walk over W2's tip gives identical module/count pairs (`diff` exit 0).
- **How the rows are built: the production path.**
  - `ratify_artifact` (`handoff.py:249`, INSERT at :270) fires 0127's `eh_artifact_prepare`. That trigger derives the ids, the sha256, the clock and `ratification_proof`, including `'_actor',jsonb_build_object('type','human','ref',actor.handle)` (0127:579–587). Then `eh_artifact_record` stages it card-free (0127:653–654).
  - `revoke_artifact` (:287, INSERT at :312) fires `eh_revocation_record` (0127:676–681).
  - **Why not a fixture:** `eh_staging_guard`'s ELSE arm (0127:1674–1675) admits an artifact fact only if its payload minus `_actor` equals what `eh_artifact_shape` derives from a real artifact or revocation row (0127:1613–1623). In addition, `eh_artifact_complete` requires exactly one matching human-actored staging row per act (0127:1807–1809, 1820–1821). Nobody can type such a payload.
  - The no-human leg is staged by the test (`self._stage(None, …)`, :607–608) from the producer's own staged payload with `_actor` removed.
- **Leg order.** For both literals the human leg runs first and the no-human leg second (:599–620). The generic loop runs the other way (:710–734).
  - Measured: of the 23 members of `HUMAN_ACT_LITERALS`, 8 sort before the arm (`assign.*` ×4, `card.reopened`, `claim.ratified`, `claim.reratified`, `correction.issued`), then the arm's 2 (ratified before revoked), then 13 after.
- **`self.fail` legs.** There is exactly one, at :574–579: the revoke branch fails by name when no head exists. It is not reached when green and is reached under σ (item 6).

**2. Shape.**
- `git diff --numstat f5c4a84d HEAD` printed `180	3	packages/spine/tests/test_human_act_actor.py` and nothing else.
- `git diff --quiet f5c4a84d HEAD -- <p>` exited 0 for each of `db/`, `packages/spine/store`, `packages/spine/triage` and `packages/spine/tests/test_governed_handoff.py`.
  - It also exited 0 for each of the 12 `SEALED` paths (`tools/session.py:108–121`) and for `1_Vision.md`, `CAMPAIGN_CONTRACT.md` and `CLAUDE.md`: 15 paths, all 0.
- **Key-level AST diff** (`dict_cmp.py`):
  - `HUMAN_ACTOR_SITES`: `added: ['triage/handoff.py'] removed: [] changed: []`.
  - `_HUMAN_ACT_PAYLOADS`: `added: ['emergency_handoff.artifact_ratified', 'emergency_handoff.artifact_revoked'] removed: [] changed: []`.
- **Definition-level diff** (`fn_cmp.py`, docstrings ignored):
  - Changed: the two dicts, `setUp`, `setUpClass` and tooth one.
  - Added: `_CARD_FREE_HUMAN_ACTS`, `_card_free_legs` and two imports.
  - Every other test method is unchanged.
- **Generic loop** (`loop_cmp.py`): the base body has 3 statements and HEAD has 4.
  - HEAD's first statement is `if literal in _CARD_FREE_HUMAN_ACTS: self._card_free_legs(literal); continue`.
  - The script printed `incumbent statements identical: True`, and the loop target and iterator are equal. No incumbent literal's leg changed.
- **Weakening grep** (`skip|expectedFailure|except|try:|assertIn|assertLessEqual|assertGreaterEqual`). At HEAD it finds only three lines:
  - :147, the word "skips" in a comment;
  - :794, an `assertIn`;
  - :803, an `assertLessEqual`.
  - Both assertions exist at base (:617, :626). There is no skip, no `expectedFailure` and no try/except.
- **The card-free set.** `_CARD_FREE_HUMAN_ACTS` (:152–154) holds exactly the two literals of `card_scope`'s third arm. That arm is quoted accurately at :139–148 against 0127:1849–1850, and 0127 is the last migration and the last redefinition of `card_scope`.
  - It sends both members into an arm that drives both legs, so it is not an exclusion.
  - It is a documented hand copy, not a runtime derivation (A2).

**3. Red then green, re-run by me.**
- **HEAD.** `SPINE_TEST_WORKER=4674 python3 -B -m unittest -v packages.spine.tests.test_human_act_actor` exited 0. These 10 lines each printed `... ok`:
  - `test_EVERY_member_REFUSES_without_its_human_and_SEALS_with_one`
  - `test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED`
  - `test_a_BLANK_human_ref_is_REFUSED_like_a_MISSING_one`
  - `test_a_MACHINE_literal_with_NO_actor_still_SEALS_as_SYSTEM_JOB`
  - `test_a_WHITESPACE_reporter_ref_lands_as_ANONYMOUS_and_SEALS`
  - `test_a_WIDER_actor_is_REFUSED_rather_than_SEALED_UNVERIFIABLE`
  - `test_an_EXPLICIT_MACHINE_actor_FOLDS_and_is_LEFT_FOR_THE_BOUNDARY`
  - `test_the_F5_DRIVE_QUARANTINES_instead_of_INHERITING_the_HUMANS_ACT`
  - `test_the_QUARANTINE_SURFACE_shows_the_REFUSAL_in_the_MACHINES_VOICE`
  - `test_the_VERIFICATION_words_are_REFUSED_without_their_human_BY_NAME`
  - Summary: `Ran 10 tests in 18.008s` / `OK`.
- **W2, read-only.** `rev-parse` printed `e547c83a63109f4faf221214153d2063cb6890f2`, porcelain was empty, and the test file, `fold.py`, 0127 and `handoff.py` are byte-identical to f5c4a84d there (committed and working tree, all exit 0). The same command exited 1:
  ```
  ERROR: test_EVERY_member_REFUSES_without_its_human_and_SEALS_with_one
    File ".../test_human_act_actor.py", line 532, in test_EVERY_member_REFUSES_without_its_human_and_SEALS_with_one
      payload = _HUMAN_ACT_PAYLOADS[literal]
  KeyError: 'emergency_handoff.artifact_ratified'
  FAIL: test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED
    File ".../test_human_act_actor.py", line 601, ...
  AssertionError: Lists differ: ['ass[239 chars]iage/handoff.py', 'triage/ratify.py', 'triage/[48 chars].py'] != ['ass[239 chars]iage/ratify.py', 'triage/release.py', 'verific[27 chars].py']
  First differing element 12:
  'triage/handoff.py'
  'triage/ratify.py'
  ...
  -  'triage/handoff.py',
  Ran 10 tests in 17.644s
  FAILED (failures=1, errors=1)
  ```
  The other 8 tests printed `ok`.

**4. The card-free arm's honesty (the load-bearing item).**

I read the bytes and then measured with `attack.py` on my own container, `spine-intake-test-pg-4674` on port 10175. The script reused the module's own `setUpClass` fixture and the production seams. The container was started and migrated by that fixture's `db_util.start_db()`; see "Could not verify" for why this differs from the brief's wording.

**(a) The human leg.** Both the arm (:586–591) and my run confirm it:
- **One row pending, and nothing else.** The arm asserts before the fold that the only row with `folded=false` for T is `(None, literal, {"type":"human","ref":handle})`. That is what makes the fold's counts exact.
  - `setUp` deletes every unguarded staging row. Each of the 8 incumbent literals before the arm folds what it staged. Nothing else is pending, and the arm asserts this rather than assuming it.
  - Measured: `S1 pending before fold: [(None, 'emergency_handoff.artifact_ratified', {'ref': 'dean-rivera', 'type': 'human'})]`.
- **The fold seals exactly one.** Measured: `S1 fold (human leg): {'sealed': 1, 'quarantined': 0}`. For the revoked literal: `S3 fold (human leg): {'sealed': 1, 'quarantined': 0}`.
- **The sealed row.** The arm reads `card_id IS NULL AND literal=%s` (:594–597) and asserts `[(literal, "human", handle)]` (:605).
  - Measured: `S1 events for a1: [(None, 'human', 'dean-rivera')]`.
  - `handle` is `made["ratified_by"]` / `["revoked_by"]`. I measured both equal to `operator.handle`, `dean-rivera` (A3).
- **The proof.** `eh_artifact_proof` and `_proof_status` read `('pending','pending')` before the fold and `('sealed','sealed')` after it.

**(b) The no-human leg.**
- **Why staging admits the stripped copy.** 0127:1672–1675 reads:
  ```
    -- An explicit machine counterexample or missing actor remains fold-visible;
    -- it is never usable authority. All semantic body fields remain closed.
    IF NOT spine.eh_artifact_shape(NEW.tenant_id,NEW.card_id,NEW.literal,NEW.payload-'_actor')
     THEN PERFORM spine.eh_refuse('eh_artifact_event_shape'); END IF;
  ```
- **The copy equals the proof.** Measured: `S1 stripped == ratification_proof - '_actor': [(True,)]` and `S1 stage stripped copy: 1` (admitted).
  - For the revoked literal, `S3 stage stripped copy (revoked): 1` shows it is admitted. The guard admits only when the stripped copy equals `eh_artifact_shape`'s `expected` object (0127:1620–1623), so the admission itself proves the equality.
- **The fold quarantines it.** Measured: `{'sealed': 0, 'quarantined': 1}` for both literals.
  - The reasons read `human-act literal without its human: emergency_handoff.artifact_ratified` and `…: emergency_handoff.artifact_revoked`.
  - The arm's assertion (:613–617):
    ```
    self.assertEqual(
        self._q("SELECT reason FROM spine.staging_quarantine "
                "WHERE tenant_id=%s ORDER BY created_at DESC "
                "LIMIT 1", T)[0][0],
        f"human-act literal without its human: {literal}")
    ```
    The assertion at :618–620 then shows that no second seal reached the chain.

**(c) What the arm does not touch.** A grep of HEAD for `trigger|replication_role|clock|timestamp|now()|set_config|ALTER|DISABLE|mock|patch` finds only prose and the pre-existing `set_config('app.tenant_id')` (:477, :509). `HUMAN_ACT_LITERALS` is only read (:131, :705, :791, :801). The arm touches no trigger, no clock and no set.

**Attack: a copy declaring `_actor={"type":"system_job","ref":"x"}`.**
- It **SEALS**, as the root's note predicted. I tested a fresh replacement artifact `a2`, so the proof was read before and after on an artifact the arm had not touched:
  - Proof before the attack: `S2 proof(a2) before attack: ('sealed', 'sealed')`.
  - Ratified copy: `S2 fold system_job copy (ratified): {'sealed': 1, 'quarantined': 0}`, and `S2 events for a2: [(None, 'human', 'dean-rivera'), (None, 'system_job', 'x')]`.
  - Revoked copy: `S3 fold system_job copy (revoked): {'sealed': 1, 'quarantined': 0}`.
- This is P-5's line in `fold.py`, pasted:
  ```
  declared = payload.get("_actor")
  actor = declared or {
      "type": "system_job", "ref": "unattributed"}
  # Founder ruling **P-5**, `A40-PROMPT-RAT
  # 2026-08-15`, on whether a human-act literal may
  # EVER carry a machine actor: RATIFY TODAY'S LINE —
  # refuse invention, fold an explicit declaration.
  ...
  if literal in HUMAN_ACT_LITERALS and (
          not declared
          or (actor.get("type") == "human"
              and not has_visible_character(
                  str(actor.get("ref") or "")))):
  ```
  (fold.py:376–378, 383–386, 412–416; the reason is built at :425–427.)
- **Authority after the attack.** Measured: `S2 proof(a2) after attack: ('refused', 'refused')`.
  - `eh_artifact_proof` returns `refused` once a second staging row exists for the artifact (0127:297–299: `n<>1 → 'refused'`). `_proof_status` mirrors this (`len(stages) != 1`, handoff.py:361–362).

**What the test's own arm leaves behind.**
- The fixture artifact's authority is refused after the arm: `S1 proof after the arm: ('refused', 'refused')`. It is still refused after `setUp`'s quarantine DELETE: `S1 proof after quarantine rows deleted: ('refused', 'refused')`.
- No later assertion depends on it. I read all 8 later methods, and none reads an artifact, a head, a proof or an authority.

**5. Tooth two's entry: each claim checked against the bytes.**

| Claim in the entry | Evidence | Holds? |
|---|---|---|
| Two mentions, both in `_proof_status`, comparing the proof's `_actor` and the sealed row's actor | handoff.py:354–355, :381 | Yes |
| Neither mention is a producer | The two constants are comparisons. handoff.py never INSERTs into `spine.event_staging`: its three statements on it (:357, :629, :664) are SELECTs | Yes |
| The producers are `eh_artifact_record` and `eh_revocation_record` | 0127:650–654 and :670 (trigger); 0127:672–681 and :684 (trigger) | Yes |
| The ratifier's `_actor` is carried in `ratification_proof`; the revoker's in the revocation's payload | 0127:587; 0127:681 | Yes |
| A `*.py` sweep cannot see the SQL producer | The sweep is `SPINE.rglob("*.py")` under `packages/spine`, and the migrations live in `db/` | Yes |
| Their human is held at the fold by `HUMAN_ACT_LITERALS` | fold.py:84 and :412–427. P-5 scope: this holds against a missing or blank actor only | Yes |
| `eh_artifact_proof` refuses, as authority, a proof whose actor is not the ratifying human | 0127:295–296 and :312–313. It gates authority at 0127:460, :795 and :880, and `load_authority` gates on `_proof_status`: handoff.py lines 454–456, within `load_authority` at :417 | Yes |

- **The two classification checks pass.** The module is green, and I evaluated them directly:
  - `both classified: True`
  - `both in HUMAN_ACT_LITERALS: True`
  - `HUMAN & MIXED empty: True`
  - `classified <= CLOSED_LITERALS: True | missing: []`
- No claim is unsupported by the bytes. Placement and the incumbent message are A1.

**6. σ, re-run by me.** `sigma.py` removed `emergency_handoff.artifact_ratified` from the test module's imported `HUMAN_ACT_LITERALS` in memory only. `fold.py`'s set and every file were untouched. It printed `SIGMA members: 22 of 23 | artifact_ratified in test's set: False | fold's own set untouched: True`, and the run exited 1:
```
FAIL: test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED
  File ".../test_human_act_actor.py", line 794, in test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED
    self.assertIn(
AssertionError: 'emergency_handoff.artifact_ratified' not found in frozenset({...}) : triage/handoff.py seals 'emergency_handoff.artifact_ratified' with a human actor and the literal is in neither set — the exact hole the F5 docket named, one literal over
FAIL: test_EVERY_member_REFUSES_without_its_human_and_SEALS_with_one
  File ".../test_human_act_actor.py", line 575, in _card_free_legs
    self.fail(
AssertionError: emergency_handoff.artifact_revoked: no ratified artifact on this campus to revoke — the artifact_ratified leg makes it, and it did not run (is that literal still in HUMAN_ACT_LITERALS?)
Ran 10 tests in 19.569s
FAILED (failures=2)
RESTORED in-process: True
```
- Tooth two goes red at the third assertion (:794), as predicted.
- Tooth one also goes red, on the arm's named fail.
- WT porcelain was empty afterwards.

**7. Regression.**
- `SPINE_TEST_WORKER=4674 python3 -B -m unittest packages.spine.tests.test_suite_integrity` exited 0: `Ran 6 tests in 33.507s` / `OK`.
- `python3 -B tools/archmap.py --check` exited 0 and printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.

**8. The commit.**
- `git interpret-trailers --parse` printed:
  ```
  Landing-Basis: founder 2026-09-29 · PR120 human-act census extension under live continuation
  Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
  Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```
  These are message lines 79–82, one unbroken paragraph.
- The `Work manifest:` line compared byte-for-byte with numstat: `cmp` exited 0.
- The body's claims agree with what I measured: the leg order, the exact counts, the setUp refusal, and σ(b) sealing.

**9. Closure.**
- `docker ps -a --filter name=spine-intake-test-pg-4674` printed nothing (exit 0).
- The volumes by id before and after my runs are identical (`diff` exit 0): `7e6cf19d90f2e3bc`, `9cd26430b60120b6`, `b68ff35d9c18858a` and `d79c49f514f0f0e9` have no owner; `892c55f819e6b083` belongs to pg-1019 and `d8b0b02e6ac8af99` to pg-732. None is mine.
- W2 is still `e547c83a` with an empty porcelain.

**The maker's own disclosures, checked.**
- **σ(b) came out the other way.** That is the ruled line, not a hole. The committed leg (an absent actor is quarantined) is the right pin under P-5, pasted above.
  - For the ratified literal, the declared-machine consequence is already witnessed: `test_governed_handoff.py:406–421` (`test_z_loader_refuses_an_explicit_machine_counterexample_after_folding`) asserts that one `system_job` event seals and that `load_authority` raises `artifact_proof_refused`. My S2 reproduced the refusal at the proof level.
  - For the revoked literal, a declared machine seals and nothing refuses it (A4). Nothing reads the revoked *event* as authority: revocation state is read from `spine.emergency_handoff_revocations` (0127:787, :1180). Nothing further belongs in this module.
- **The setUp narrowing.**
  - The refusal is in 0127's bytes: `IF TG_OP='DELETE' THEN IF guarded_old THEN PERFORM spine.eh_refuse(... 'eh_proof_immutable')` (0127:1640–1641).
  - Measured: `S4 unnarrowed DELETE (the old setUp): RAISED CheckViolation: eh_proof_immutable`, and the narrowed DELETE returned `0`.
  - Every row left behind is folded: `[('emergency_handoff.artifact_ratified', True, 4), ('emergency_handoff.artifact_revoked', True, 4)]`.
  - Un-folding is refused: `S4 un-fold a leftover row: RAISED CheckViolation: eh_proof_immutable`, by 0127:1643, `OLD.folded AND NOT NEW.folded`.
  - A fold then finds nothing: `{'sealed': 0, 'quarantined': 0}`. The fold selects only `folded = false` (fold.py:335).
  - The one count-reader in the module (:660–664) counts only `folded=false`. The quarantine readers (:614–617, :1007–1008) read `staging_quarantine`, which `setUp` still clears.
- **The fixture's copies.**
  - T is `synthetic=true` (:473–476), which satisfies `_start`'s refusal (handoff.py:198–201) and `eh_artifact_prepare`'s `eh_synthetic` check. Ratify measured 201.
  - The copied seat `dean-rivera` is fictional seed data on the synthetic Meridian Ridge tenant (0001:53; 0092:90–92).
  - The copied `password_hash` is a bcrypt hash of the demo credential that 0092 documents as NON-PRODUCTION (0092:79). I have not reproduced its value. It lands only in an ephemeral test container.
  - The graph-release rows are the seed campus's. `test_governed_handoff`'s isolated fixture copies the same tables (:811, :821–822).
  - The imports (`ratify_artifact`, `revoke_artifact`, `WitnessedOperator`) are lawful production seams for a witness. `WitnessedOperator` is a plain pydantic model with no mint guard (`api/session.py:383–391`), and it is already constructed directly by `test_health_seam.py:459` and `test_model_routing.py:508`. The module already imported `packages.spine.api.app`. I see no unhealthy coupling.
- **Registry placement.** See A1.

## BLOCKING
**None.**

## Advisory
- **A1. `triage/handoff.py` is filed as "a SECOND read" under "NOT staging writers", and tooth two's incumbent message says it "seals".**
  - The schema claims all hold. The module never INSERTs into `spine.event_staging`, and its two constants are reads.
  - But the module hosts the write path whose INSERTs fire 0127's producers: `ratify_artifact` (:270) and `revoke_artifact` (:312). The entry names the SQL triggers, not the Python acts that fire them, so a reader could take the module to be read-only.
  - Under σ the message printed "triage/handoff.py seals 'emergency_handoff.artifact_ratified' with a human actor", which is inaccurate for this entry. Per the brief, no change is asked here.
  - The module docstring's historical sabotage counts ("12 failures", "3's eight no-human legs") predate the set's growth. The maker disclosed this.
- **A2. `_CARD_FREE_HUMAN_ACTS` is a quoted hand copy of `card_scope`'s third arm (0127:1849–1850), not a runtime derivation.**
  - The `ponytail:` comment names the ceiling (`pg_get_constraintdef`).
  - By the bytes, a stale copy goes red in either direction rather than hiding a member:
    - a card-free literal missing from the set would reach `_stage(card, …)` and be refused at staging by `eh_artifact_event_shape` (0127:1613, 1674–1675), so the test errors;
    - a card-bearing literal wrongly added to the set would hit the revoke branch's named fail or `artifact_already_revoked`.
  - I reasoned this from the bytes and did not drive it.
- **A3. The arm takes its expected human from the producer's own return rather than from the fixture's seat.**
  - It uses `made["ratified_by"]` / `["revoked_by"]`. Both measured equal to `self.operator.handle` (`dean-rivera`), and the owner is also `dean-rivera`.
  - For the census's question (does the fold hold the human) this is enough. Asserting `handle == self.operator.handle` would make the human leg independent of the producer's attribution. This is minor.
- **A4. P-5's machine side for these two literals is split.**
  - For the ratified literal, the declared-machine case is witnessed in the governed module (`test_governed_handoff.py:406–421`) and measured refused as authority (S2).
  - For the revoked literal, a declared-machine seal is refused by nothing. I measured `{'sealed': 1, 'quarantined': 0}`. It is inert because revocation authority comes from the revocations table, not the event.
  - Whether a human-act literal may carry a machine actor is the founder's P-5, not this unit's. The committed absent-actor pin is correct.
- **A5. After tooth one, the fixture artifact on T is proof-refused, and T's two artifact literals can never be deleted.**
  - No later method depends on either. A future test in this module that needs a live artifact on T must ratify a replacement.
  - A failure in the middle of the arm (after the producer stages, before the fold) would leave an unfolded guarded row that `setUp` cannot remove. The next fold would count it, so later tests would go red as noise. This cascade can only redden and never greens a failure.

## Could not verify
- **The unit on W2's tip.** I did not run it merged onto `e547c83a`. What I did establish: the four files it depends on are byte-identical to f5c4a84d there, and W2's AST census equals the unit's registry counts.
- **CI and the full oracle.** Not run, as forbidden. The module's behaviour under `evals/statespec_shards.py` is not measured.
- **The attack container.** The brief says to use "my container, migrated by the test run — keep it until done". That cannot be done without editing the test, because the module's `tearDownClass` runs `stop_db` (`docker rm -f -v`). My scratch runner instead started and migrated `spine-intake-test-pg-4674` through the module's own `setUpClass` (`db_util.start_db()`, the same migrations), then tore it down through `tearDownClass`.
- **A2's staleness directions.** Reasoned from the bytes, not driven.
- **Runs I did not repeat.** I did not re-drive the maker's run 2 (the old `setUp` giving `errors=9`); I measured the refusal directly (S4). I did not run `test_tenancy_guard` (not named in my brief).
- **Line citations.** They are exact on WT at `2373b9a6` / f5c4a84d; I cannot say whether they hold on any other tree.
SAFE
