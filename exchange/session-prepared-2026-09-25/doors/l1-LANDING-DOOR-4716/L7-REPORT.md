*Saved by the orchestrator from door 4716 (L7, pull request 313)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 9 of 10 in that transcript.*

# DOOR 4716 — landing door on pull request #313 (L7: r16 unit 34, the web-deflection callback constrained to a compatible report source)

## Basis
- **What was judged.** Head `d5a066934739a7519a02920b41e64e980b1a19af` on `claude/land-l7-r16-unit-34-2026-09-30`, over `main` at `76453f0d3d3800f9ebb782682e5162c4a59039e6`.
- **Remote state.** `git ls-remote` at 14:20 IST and again at 14:32 IST: `main` is `76453f0d`, `refs/pull/313/head` is `d5a06693`, and the stack ref `codex/governed-handoff-root-r3` is `5d5a58eb`. `gh pr view 313`: OPEN, MERGEABLE, not a draft, base `main`.
- **Records read.** The records branch C is at `31712a36`. I read `60b3d4fc` (an ancestor of it) and `4f71ecb5`. I read the maker brief `briefs/l7-LANDING-MAKER-4715.md` whole, and `REPORT-L7.md` and the disposition proposal whole.
- **Where I worked.** A detached scratch worktree made from W2's object store at `d5a06693`. It was removed at the end with `git worktree remove --force`, because my own imports had written ignored `__pycache__/` there.
- **Clock.** 14:20–14:32 IST, read from `date`.
- **What I ran.** My own read-only scripts under `S/4716/scripts/`: `carry_l7.py`, `manifest_l7.py`, `copies_l7.py`, `quotes_l7.py` and `msgdiff.py`. Also `tools/archmap.py --check`, `tools/stranger.py` `check_source()`, `evals/check_landing.py` and `git patch-id --stable`.
- **What I did not do.** I ran no test suite and no container. I opened no walled path, and every search excluded them. The harness refused none of my commands.

**1. The carry is exact.**
- **Two commits.**
  - `76453f0d..81af246a` is 2 commits, and `76453f0d..d5a06693` is 3. There are no merges, and `d5a06693^` is `81af246a`.
  - `git rev-list --reverse 173274fc..76ba356a` gives `[4523d409, 76ba356a]`, which is `stack[86:88]` (#87 and #88) of the 152-commit enumeration `ac26388c..8e9a12da`.
  - `git rev-list --count ac26388c..76ba356a` = 88, as the message says.
- **The `-x` lines.** `7cb0113e` has one `-x` line, naming `4523d409`; `81af246a` has one, naming `76ba356a`. The two originals carry no `-x` line of their own, so they were made on the stack, and both are ancestors of the remote stack ref. The carried copies are not on the stack.
- **Patch-ids equal.** `f0135c8cc449` = `f0135c8cc449`; `fbba200bc635` = `fbba200bc635`.
- **The invariant, both forms, re-derived:**
  - the plain form `git diff --quiet 76ba356a d5a06693 -- . ':(exclude)exchange' ':(exclude)evidence' ':(exclude)session/HANDOFF_LOG.md'` exits **1**, and the only names it differs on are `web/src/console/Ledger.test.tsx` and `web/src/console/Ledger.tsx`;
  - with those two files also excluded it exits **0**;
  - `git diff --quiet 274d9f34 d5a06693 -- web/` exits **0**;
  - the `web` trees: HEAD `089811ec`, the cut `2515eb0d`, `274d9f34` `089811ec`, base `089811ec`;
  - `git diff --numstat 76ba356a d5a06693 -- web/` is +17/0 and +9/0 on the two Ledger files, the same as `173274fc..274d9f34`;
  - `274d9f34^^` = `173274fc`, so the mark branched off L6's cut and is not on this cut's line.
- **Nothing of #89 onward.** None of the 71 commits from `stack[88:]` onward plus `8e9a12da..5d5a58eb` is named in a `-x` line, is an ancestor of HEAD, or is patch-equal to a carried commit.
- **No mark carried twice.**
  - The mark `f3456576` has patch-id `93b18b40fe94`, which is also `8e736a1b`'s and `d18d023a`'s (on `main`).
  - The mark `274d9f34` has `ee83463bb2cd`, which is also `5d5a58eb`'s and `e935b0d0`'s (on `main`).
  - Neither patch-id occurs in L7's range. The only `-x` names in L7 are `4523d409` and `76ba356a`.

**2. The manifest and the 10 copies.**
- **The unit.** Inventory unit 34 (`local-integration-inventory-r16.json` `units[33]`, from C) is `requested-report-channel-compatibility-pr79`, tip `76ba356a`, picks `[4523d409, 76ba356a]`. The pairs are `(4523d409, 7cb0113e)` and `(76ba356a, 81af246a)`. The picked hunk lines are identical per pick (0 mismatches).
- **Three product files: 2 identical and 1 generated.**
  - `packages/spine/api/app.py`: `8cee2801dc26` at `76ba356a` and at the landing head; +10 −3; sha256 `8eea063618e7bf36`.
  - `packages/spine/tests/test_deflection_channel.py`: `04066e7f9067` at `4523d409` and at the head; +296; sha256 `94123a721ea22162`; 12 `def test_`.
  - `ARCHITECTURE_MAP.md`: +2 −1, classed as generated. Its blob `615524381df1` is in fact also equal. `archmap --check` exits 0.
  - The message's three manifest rows match these bytes.
- **The 10 copies.** Each landed evidence blob equals a source blob under `exchange/session-prepared-2026-09-25/{doors,makers}/` at `60b3d4fc921cf011de45e66747ef72e206c13576`, an ancestor of the remote C head `31712a36`:

  | Landed copy | Source |
  |---|---|
  | `MAKER-HAND.md` | `makers/deflection-channel-ROOT.md` |
  | `MAKER-HAND-final-validation.md` | `makers/deflection-channel-ROOT-final-validation.md` |
  | `INSTRUMENT-DISPOSITION-PROPOSAL.md` | `makers/deflection-channel-INSTRUMENT-DISPOSITION-PROPOSAL.md` |
  | `DOOR-4645.md` | `doors/deflection-channel-ORDINARY-DOOR-4645.md` |
  | `DESIGN-DOOR-4645.md` | `doors/deflection-channel-DESIGN-DOOR-4645.md` |
  | `BYPASS-4651.md` | `doors/deflection-channel-BYPASS-DOOR-4651.md` |
  | `BYPASS-4651-c1-source-supplement.md` | `doors/deflection-channel-BYPASS-DOOR-4651.c1-source-supplement.md` |
  | `BYPASS-4651-c1-r2-supplement.md` | `doors/deflection-channel-BYPASS-DOOR-4651.c1-r2-supplement.md` |
  | `BYPASS-4651-source-phase.md` | `doors/deflection-channel-BYPASS-DOOR-4651.source-phase.md` |
  | `R16-INTEGRATION-ROOT.md` | `makers/reviewed-local-integration-r16-ROOT.md` |

  - In every copy: 0 account-name occurrences, 0 unregistered emails, and 0 lines that the repository's `pii.non_fictional_pii` flags. None has a `<64 hex>  <path>` line.
- **Other facts in the message, checked:**
  - `copy-report.py` at `60b3d4fc` is blob `88cc30ac`;
  - `MAKER-HAND.md` has sha256 `82223035d774…`, recorded in `DOOR-4645.md` and `BYPASS-4651.md`;
  - `DOOR-4645.md` has sha256 `91fa2710259e…`, recorded in `MAKER-HAND-final-validation.md`.

**3. The quotations and the review chain.**
- **Quotations.** Of the message's 28 double-quoted strings, 26 are verbatim in a carried report, in `app.py`, in the R16 oracle log at `60b3d4fc`, or in `exchange/STANDING_AUTHORITY.md`. The other two are the CI job name "console witnesses (vitest)" and the message quoting its own words ("Merged by --rebase"). The backtick quotation `` void fetch(`/api/reports/${reportId}/deflection-rendered`, { `` is verbatim at `web/src/ReportPage.tsx:205`. Rule 28's sentence is at `STANDING_AUTHORITY.md` lines 69–71, which L7 does not change.
- **Bypass 4651, four phases in time order, by their own words:**
  1. The source phase: "Final bypass signature PENDING."
  2. The first account, `BYPASS-4651.md`: "INCOMPLETE — final bypass signature withheld.", with "I make no SAFE final signature and no new source-cure request on this evidence."
  3. The C1 source supplement: "runtime verification and final bypass signature remain pending".
  4. The C1-r2 supplement, which **is the signature**: "SAFE within the bounded independent product/instrument bypass scope at exact76ba356a." and "I am the nonbuilder of the product and committed witness. Root built them; I authored this scratch review harness."

  The message names that signature correctly. The maker's brief attributed "SAFE final signature" to the first account; that account's actual text is "I make no SAFE final signature". The maker's report found that error, and the message does not repeat it.
- **The other reviews.** The ordinary door 4645 writes "Root made the product and witnesses; I made neither." The design door 4645, before implementation, writes "Verdict: SAFE for the bounded design only." So there are two non-builders, 4645 and 4651, each saying so in their own words, which is what ruling 89 and rule 28's two-checker floor need.
- **The R16 root record** is carried under `evidence/makers/r16-part7-2026-09-30/` and described as "the integrating root's own record of the oracle at the cut, not a door". Its own line reads "Full oracle GREEN on exact 76ba356a…, tree d33a53ad…". This is correct: it is a maker record.

**4. The instrument question under ruling 64: decided. It is a behaviour witness; no entry is owed; the note stands.** I read `test_deflection_channel.py` whole (296 lines):
- **What it does.** It starts its own database through `db_util` (lines 35–36). It drives the real `/webhooks/sms/inbound` and `/api/reports` producers and the `/api/reports/{id}/deflection-rendered` callback through FastAPI's `TestClient` (lines 76–119). It reads the committed `spine.reports`, `spine.cards` and `spine.event_staging` rows before and after each call (104–115). It asserts the status, the body and whether state was conserved (121–148). It patches only `_conn`'s role in one test (288–292).
- **What it does not do.** It parses, scans, imports or counts no other source, and it judges no landing, commit or tree.
- **Ruling 64's scope.** The ruling covers "instruments (checkers, gates, guards, workflows, tools/)" (`exchange/RULINGS_2026-09-24.md:80`), and the register's own head says "Every change to a checker, gate, guard, workflow or `tools/` instrument". The module is none of these; it is the witness of one product unit's behaviour.
- **The register's own precedent** is the same:
  - entry 1's test module is a scanner over the tree;
  - entries 11–16 are observers, replays, validators and supervisors that judge other artifacts;
  - behaviour witnesses and fixture changes are notes, not entries: the note after entry 2 (T-1), the one after entry 13, and the one after entry 16 (the delivery-receipt witness, which I judged the same way at L3).
- **The bypass question, answered.** No existing check is touched. The L7 path set is 15 paths: 3 product paths, 10 evidence files, the register and the log, with nothing under `tools/`, `evals/`, `scripts/` or `.github/`, and no existing test module. So before and after, every other check is byte-identical. The only effect on the gate is one more module collected by the `spine-statespec` glob. Nothing is weakened, skipped or given a bypass.
- **The other readings.** The design door's "The new test is an instrument." is a design-time sentence in the testing doctrine's sense; the same report says a design signature "does not confer … register membership". The proposal limits itself: "not an entry in that register … or permission to retry rejected walked-reach metadata". What it names as owed is present anyway: the ordinary door, a distinct bypass SAFE, and a revert path.
- **Result.** No entry is owed, and nothing blocks on it.

**5. The SQL keeps its tenant predicate.**
- **The diff** (`app.py` around lines 432–446):
  - it adds `r.source_channel` to the select list;
  - the lines `"WHERE r.tenant_id = %s AND r.report_id = %s "`, the tenant-and-card join and `FOR UPDATE OF c` are unchanged context;
  - the new 409 is raised after the 404 and before any read of staging or any write, inside `conn.transaction()`;
  - `MEMBER_WEB_CHANNEL = "member_web"` is at `app.py:116`.
- **The door's words.** Door 4645: "The tenant/report WHERE, tenant-and-card join, card `FOR UPDATE`, transaction, staging payloads, overlay CAS and response model remain intact."
- **The tenancy guard.**
  - The maker's own record says its pure guards covered "ONLY the tenancy census class". So the whole `test_tenancy_guard` module was not run by the maker, which is the coordinator's point.
  - The R16 oracle at the exact source `76ba356a` passed `spine-statespec` ("gate: spine-statespec … ✓ pass", "== RESULT: GREEN ✅ ==", invocation `exit 0`, finished `2026-09-28T21:29:52.056858+00:00`).
  - That gate sweeps `GLOB = "test*.py"` (`evals/statespec_shards.py:140`), which takes in `test_tenancy_guard.py`.
  - The tree outside `web/` is L7's product tree.
  - All six shards of this PR's CI also passed (finding 9).
- **No new cross-tenant oracle.** A foreign-tenant id still returns 404 before the source check, and the witness asserts that it equals the unknown-id answer (lines 236–245).

**6. Ruling 147, ruling 123, the holds, the walls and the checkers.**
- **Ruling 147 is not reached**, re-derived from the caller:
  - no `web/` or `design/` path changes;
  - `git grep deflection-rendered` over `web/src` finds one caller, `ReportPage.tsx:205`, which is `void fetch(...)` with its answer ignored;
  - the `reportId` it sends comes only from `POST /api/reports` (lines 66–97), which stores `source_channel=MEMBER_WEB_CHANNEL` (`app.py:632`);
  - so no legitimate web caller is refused, and the new sentence renders on no screen.
- **Ruling 123 does not apply.** The intersection of L7's 15 paths, and of `git diff --name-only 173274fc 76ba356a` (3 paths), with the 14 files `tools/stranger_sources.json` binds, plus that file itself, is empty.
- **Holds.** The four held names occur 0 times in the whole L7 diff. The added product lines contain no verifier, token, walked-reach, ledger or export logic. `exchange/CAPABILITY_LEDGER.md` is unchanged.
- **Sealed and walled paths.** The 15-name sealed set does not intersect L7's paths, and no walled path is in the diff.
- **The checkers.**
  - `tools/archmap.py --check`: "ARCHITECTURE_MAP.md is byte-equal to regeneration", exit 0.
  - `check_source()` returned the contract without raising `Refused` (14 files, 6 required ids, reviewed base `ac26388c`): PASS.

**7. `check_landing` and the basis.**
- **`check_landing`.** `evals/check_landing.py --base 76453f0d… --head d5a06693…` gives "✓ all five checks clean", exit 0:
  - 3 commits, 15 files, 799 added lines;
  - append-only checked on 2 paths;
  - 0 digest claims.
- **The records commit.**
  - `CHECKER_CHANGES.md` and `HANDOFF_LOG.md` at `main` are each a byte-prefix of the head's copy, each gaining 2 lines.
  - The maker's reflog: created at 14:13:53, picks at 14:13:54 and 14:13:55, then `9df134ba` at 14:16:08 was amended to `d5a06693` at 14:16:59. Both have tree `c9f878b8`.
  - The sentence diff between them is one inserted paragraph, the `check_landing` sentence. No backup ref for L7 is on the remote.
- **The basis is lawful, in the form L1–L6 used.** The last paragraph carries `Landing-Basis: founder 2026-09-30 · ruling 122 …, ruling 124 …, rulings 89 64 … · the review: landing door 4716`, contiguous with the session and attribution trailers.
  - Ruling 122 ("each unit lands on main under your ruling 89 … in dependency order") is in `exchange/RULINGS_2026-09-30.md`, added by `6192c2f3`, an ancestor of `main`.
  - Both carried commits keep `unattended under the door` trailers, as disclosed ("2 of 2").
- **§4.7 (4).**
  - The title equals the subject.
  - The body equals the message minus the subject and the trailer paragraph, plus one trailing newline (12,580 bytes against 12,579). The merged #310 and #312 bodies end the same way.

**8. The red intermediate #87 is disclosed.** The message's "Intermediate tree" paragraph says #87 commits the witnesses before the product change. It quotes the maker ("One committed selector then received200 instead of expected409.") and door 4645 ("1 expected FAIL:200 instead of409"), both verbatim. It says "No oracle was recorded at #87", and that the merge by `--rebase` puts #87 on `main` as a commit (door 4708's A2). That the merge must be `--rebase` for this to hold is disclosed next to the `--squash` divergence.

**9. CI on `d5a06693` and the CI door.**
- **The PR run** `36691910495` (pull_request, head `d5a06693`):
  - shards 1–6: all completed success (the last, shard 2, finished at 09:02:12Z);
  - "console witnesses (vitest)": success.
- **The door run** `36691910367`:
  - "the deterministic checker": success;
  - "the door (libration-door)": log shows `-- verdict: SAFE`, review `5363913369` by `libration-door[bot]` is APPROVED on commit `d5a06693`, and "RECORDS SAFE".
- **What the CI door raised.**
  - Advisories: the register note's "no … census reads it" is over-broad; the directive sentence addressed to a door; stale companion paths inside the carried proposal; one quotation left as an un-elided prefix.
  - Could-not-judge on the matters outside the diff.
  - No blocking ground.
- **`main`'s push run** `36689776766` at `76453f0d`: "console witnesses (vitest)" completed success, as the message claims.

**10. Anything new.** Two advisories (A1 and A2 below). Nothing blocks.

## BLOCKING
**None.**

## Advisory
- **A1. The register note overstates who reads the module.** The note says "no gate, guard or census reads it except as one more `test*.py` module the `spine-statespec` shards sweep". Two more things read it:
  - the generated census lists it by name (`ARCHITECTURE_MAP.md:986`; the count moves from 159 to 160);
  - `packages/spine/tests/test_suite_integrity.py` parses every `test*.py` (lines 62, 153, 191, 263, 321–322).

  Both read it as a test module, not as a check of other code, so the decision in finding 4 stands. The universal should have named them. I agree with the CI door's advisory. A later dated note can correct it; this one is never edited.
- **A2. A test docstring still describes the shortcut L7 closes.** `packages/spine/tests/test_journey_1_member_reports.py:96–99` still says, in the present tense, that the render route "is session-less and keyed by `report_id` alone, which the open queue serves, so anyone could advance an SMS card by it and seal a false `surface: member_web` deflection". After L7, an SMS report's id gets the fixed 409 (`app.py:443–446`; witnessed at `test_deflection_channel.py:170–174`).
  - The maker disclosed this in `MAKER-HAND.md` ("The old Journey1 header describes the pre-cure SMS-ID shortcut. It is retained as historical text"), but the landing message does not.
  - The sentence errs by claiming less than exists, not more.
  - The ledger row `exchange/CAPABILITY_LEDGER.md:227` states the same point as what door 4550 "read, and did not drive", which remains true as an attribution.
  - A later landing can add a dated correction beside the docstring.
- **A3. One reflog time is rounded.** The message says the branch was "carried at 14:13:54 IST". The reflog shows the first pick at 14:13:54 and the second at 14:13:55. This is immaterial and noted only for exactness.

## Could not verify
- **Which modules ran.** The R16 oracle log has no per-module lines, so I cannot show from that log that `test_tenancy_guard.py` and `test_deflection_channel.py` ran. Their inclusion rests on the gate's `test*.py` glob together with the green result, and on this PR's six green shards, whose logs also name no modules. I ran no test suite myself.
- **Other agents' runtime results.** I did not re-run the maker's, door 4645's or bypass 4651's runs: the 1 FAIL predecessor, 12 PASS, 71 PASS, the six deliberate faults and the C1-r2 repair. I read their reports and checked their bytes and quotations only.
- **The copying itself.** I did not observe the `copy-report.py` invocation. What I checked is that the tool's blob at `60b3d4fc` is `88cc30ac` and that all 10 outputs are byte-equal to their sources.
- **The disposition proposal's revert path.** I did not simulate it. No register entry depends on it.

## Closure
- **Carry and manifest.** The carry is exact: 2 commits, patch-ids equal, the invariant holding in both stated forms, nothing of #89 onward, and the mark carried once (by L6). The manifest is 2 identical plus 1 generated, and all 10 copies are byte-equal at `60b3d4fc`.
- **Quotations and reviews.** Every quotation is verbatim. The review chain is stated in the reports' own words, and the signature is correctly placed on bypass 4651's C1-r2 supplement.
- **The instrument question.** Decided: `test_deflection_channel.py` is a behaviour witness of `app.py`'s callback, not an instrument under ruling 64. No register entry is owed, and the note stands.
- **Everything else is clean:**
  - the tenant predicate is intact;
  - rulings 147 and 123 are not reached, and the holds and walls are untouched;
  - `archmap --check`, `check_source()` and `check_landing` are clean, and the basis is lawful;
  - the #87 red intermediate is disclosed;
  - CI is fully green on `d5a06693`, and the CI door judged SAFE and APPROVED.
- **Merge conditions.** Nothing I found blocks this landing, and I made none of it. The merge must be `--rebase` for the message's disclosed statements to hold. The three advisories are for a later records part.

SAFE
