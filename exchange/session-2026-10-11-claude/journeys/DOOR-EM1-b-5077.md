*Saved verbatim by the orchestrating hand from worker 5077's SubagentHandback message (DOOR-EM1-b, the fresh ruling-64(b) and ruling-123 door over EM-1's re-cut claude/em1-recut-5072 at 50385f18f; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:17 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5077: the ruling-64(b) and ruling-123 door over EM-1's re-cut onto main (`claude/em1-recut-5072` at `50385f18f`)

## Opening (measured)
- **Who I am:** door 5077, Claude Opus 5.5, worker id 5077, `SPINE_TEST_WORKER=5077` on every test run. I built no part of EM-1, its re-cut, its entries or its carry, and I took no part in any earlier door on it. I spawned no agents. I wrote nothing in W, H or C. Scratch went only under `<scratchpad>/5077/`.
- **Clock** (`date`, IST): started Mon Oct 12 01:57:07 2026 (20:27:07 UTC), closed Mon Oct 12 02:15:00 2026.
- **W at start:** `git -C W rev-parse HEAD` gave `50385f18f6930cf3aa675e4ef4fc2fb2d9a2522a`. `status --porcelain --ignored` gave one line, `!! web/node_modules/`. `log --oneline a2eed0dfb..50385f18f` lists ten commits, the ten the brief names.
- **The export:** made with `git -C W archive -o <S>/5077/tip.tar 50385f18f -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` and extracted twice, as `tip/` and `idx/`. A grep of `tar -tf` for walled names (the three walls, `DOSSIER`, `crucible/ANSWERS`, `.env`) printed `0`. The export holds 1768 files, which equals `ls-tree -r 50385f18f` after removing walled paths (1768). `idx/` was given an index with `git init` and `git -c core.hooksPath=/dev/null add -A` (1768 files, nothing committed).
- **Interpreter and Docker:** Python 3.14.3. `docker info` gave server 29.8.2. Containers named 5077 at start: 0.

## 1. The cherry-picks are what they claim — reproduced
- **Each `(cherry picked from commit …)` line names the old sha:** 34d02bc51←b86fa69cc, a2e69f464←d91918ece, cd6212c58←bb9a99dfe, 9f2c936d0←cbc4e6f4d, 7948eeae4←727674bb8, 8f286dad4←78bda7d2d, e0dd37b80←df4ffa791. Each line carries the full 40-hex sha.
- **For each pair, on the new commit's own files:**
  - The file sets are equal in all seven.
  - `git diff --quiet <old> <new> -- <files>` exits 0 for six of them. The exception is the map pair, 78bda7d2d→8f286dad4, which exits 1 because main's map differs from r17's.
  - `git patch-id --stable` is equal in all seven (for example c062b1564895 both sides for A, 0dbac6216660 both sides for the map). So the map's hunk is the same patch.
- **The twelve files:**
  - `git diff --quiet df4ffa791 50385f18f -- <the 11 non-map files>` gives rc=0.
  - The map gives rc=1.
  - `git diff --quiet d3c31be4c a2eed0dfb -- <the 11>` gives rc=0: main equals r17 in those eleven.
  - The map's `+`/`-` lines over `d3c31be4c..df4ffa791` and over `a2eed0dfb..50385f18f` are identical (`diff` rc=0). The changes are 495→498 symbols, 63→64 routes, router 44→45, three symbol rows, and the one `contact-attempted` route row.
  - `--shortstat`: `12 files changed, 818 insertions(+), 38 deletions(-)` both for `a2eed0dfb..e0dd37b80` and for `d3c31be4c..df4ffa791`. The whole branch is `27 files changed, 3968 insertions(+), 39 deletions(-)`.

## 2. Every pre-existing checker touched
`git diff --name-status a2eed0dfb..50385f18f -- packages/spine/tests evals tools scripts .github db web/src` lists six files, all `M`: test_human_act_actor.py, test_journey_1_member_reports.py, test_overlay_release.py, tools/stranger_sources.json, web/src/console/Holds.test.tsx and web/src/console/Holds.tsx (product).

**How I counted** (my `astcmp.py`, over git objects, base `a2eed0dfb` against tip `50385f18f`):
- A test is any `def test*` found by `ast.walk`.
- Calls are `assert*`/`fail*` calls, as `ast.unparse` text, found by `ast.walk` inside each def.
- Markers are skip/expectedFailure decorators and `skipTest`.

| file | tests | calls in tests | helper defs / helper calls | markers | base-only → tip-only |
|---|---|---|---|---|---|
| test_human_act_actor | 10→10 | 37→37 | 9→9 / 7→7 | 0→0 | none → none. The only differing top-level nodes are `HUMAN_ACTOR_SITES` and `_HUMAN_ACT_PAYLOADS`. |
| journey 1 | 1→1 | 91→91 | 11→11 / 6→6 | 0→0 | none → none. AST-equal with docstrings neutralised: `True`. |
| test_overlay_release | 11→14 | 69→137 | 10→14 by walk (13 direct, as 32c counts; the extra one is the nested `refuses`) / 2→5 | 0→0 | **1 → 69**. The single base-only call is leg 12's `self.assertEqual(gh.cutc_store(path, other), ([], {}))`. No main method is removed. |
| Holds.test.tsx (text) | `it(` 27→29 | `expect(` 73→80 | — | `.skip/.only/.todo/xit`: 0→0 | base-only expect lines: none; tip-only: 7. The diff removes 0 lines. |
| stranger_sources.json | — | — | — | — | one digest, journey 1's, 65c7ab56… → c3284e34… (item 3). |

- **The test_overlay_release diff removes eight lines.** One is the assertion; seven are comments or docstring lines. This matches 32c.

**The leg-12 replacement, quoted from the bytes.**
- **Main** (`main:packages/spine/tests/test_overlay_release.py:459`): `self.assertEqual(gh.cutc_store(path, other), ([], {}))`.
- **The tip** (`:474-480`), after the fixture `_, web_there = gh.cutc_card(self)`:
  1. `self.assertEqual([(a["status"], a["outcome"]) for a in control], [("observed", "accepted")], "the positive control did not send")`
  2. `self.assertEqual([r["request"]["attempt_id"] for r in receipts], [a["attempt_id"] for a in control])`
  3. `self.assertEqual(calls, {"accepted": 1})`
- **The original is kept struck** at `:476`, and `self.assertEqual(gh.cutc_attempts(self, other_sms), [])` is kept. Entry 32c quotes all of this verbatim (CHECKER_CHANGES `:788-797`).

**Does it assert at least as much about the no-send property? Yes, for the texted card.**
- `cutc_store` (`test_governed_handoff.py:3293-3301`) returns every receipt for the campus, plus `calls` as `observation → count` over **all** calls for that tenant.
- `calls == {"accepted": 1}`, together with receipts equal to the single control attempt id, therefore admits exactly one call in the campus, and that call is the web card's.
- Any send for the text, whatever its observation, changes `calls` or the receipt list and reds the test.
- The texted card's episode assertion in the same leg (`manual_required / no_compatible_predecessor`) shows it was discovered in that beat, so it was processed and not merely skipped.
- This answers door 4695's A4 (`main:evidence/doors/sms-distress-2026-09-30/DOOR-4695.md:290-293`).

**The reverse direction** (main's assertion restored beside the web control):
- No hand on record measured it. 32c says so (`:806`), and I did not either.
- On the bytes it cannot pass whenever assertion 3 passes, because the same `calls` cannot equal both `{}` and `{"accepted": 1}`. A measurement of it would add nothing.
- The direction that would add information is a sabotage that makes the texted card send at leg 12. No hand on record ran it. It is not run here (see A2).

## 3. Entries 32a, 32b and 32c
- **The register commit is append-only.** 50385f18f touches only `exchange/CHECKER_CHANGES.md` (+82 −0, one hunk `@@ -725,0 +726,82 @@`). Main's 725 lines are byte-equal to the tip's first 725 (`cmp` rc=0).
- **The preamble (`:3`) asks for:** what changed, why, the doors (one ordinary, one bypass), the revert command and the digest. All three entries carry each of these. Each entry's Digest is "the next digest after the landing", as the precedent entries do.

**32a:** `## 32a (provisional) · 2026-10-12 — the human-act census answers EM-1's seating: \`triage/release.py\` seals two human acts, \`_HUMAN_ACT_PAYLOADS\` 24 → 25 (EM-1's commit C; rulings 64, 89 and 235; the founder's ruling 126)`
- **The census line against the bytes:**
  - main has `"triage/release.py": (1, ("redirect.handoff_confirmed",)),`
  - the tip has `"triage/release.py": (2, ("redirect.handoff_confirmed",` / `"redirect.contact_attempted")),`
- **My `census.py`** (AST over git objects) gives:
  - payloads 24→25, sites 18→18;
  - `release.py` `(1, ('redirect.handoff_confirmed',))` → `(2, ('redirect.handoff_confirmed', 'redirect.contact_attempted'))`;
  - MIXED 5→5 with the same five members;
  - `fold.HUMAN_ACT_LITERALS` 24→25.
- **Calls:** 44→44 by 32a's definition (37 + 7 in my split). Blobs `c12853b57`→`a87c8105c`, as cited.
- **Against door 4802's list** (`BYPASS-4802.md:142-148`): it has the doors by id, quote and path (4802 `:77`, `:53`, `:37`, `:161-162`; 4801 `:228`, `:262-263`), the basis, old→new, "MIXED unchanged", both revert directions (`:56`, `:57`, `:58`) and the three A1 ceilings (`:165-168`). I checked every cited line against the carried file, and each says what 32a quotes. 4788's `:225` also checks.

**32b:** `## 32b (provisional) · 2026-10-12 — the named replay re-binds journey 1 to EM-1's corrected words, on \`main\`'s bytes (EM-1's commit E and its re-binding; rulings 64, 89, 123 and 235)`
- **Digests by `shasum -a 256`:** main's journey 1 is `65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d`, and the tip's is `c3284e34e4405d06e98701c2e05bb7c777dca72264ff696a9fa5b25bf2e25105`.
- **`check_source`** (my `cs.py` imports `tools.stranger` from the export, `-P`, and prints the module path):
  - On a planted root of the tip's 14 bound files with **main's** contract: `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`, rc=1.
  - On the tip's own root and contract: `PASS: 14 files, required_ids 6 reviewed_base ac26388c`, rc=0.
- **The contract, field by field:**
  - keys `['reviewed_base','required_ids','files']`, equal;
  - `reviewed_base` and `required_ids` equal;
  - file order equal (14);
  - differing digests: only journey 1's.
- **The surrounding files:**
  - `git diff --stat a2eed0dfb 50385f18f -- <contract> <14 bound>` lists only journey 1 and the contract.
  - Main's contract plus the 14 bound files are byte-equal to `d3c31be4c`'s (rc=0).
  - `tools/stranger.py` is unchanged r17→main (rc=0), and `tools/stranger.py` plus `stranger_capture.py` are unchanged main→tip (rc=0).
  - `git diff a2eed0dfb 50385f18f -- journey1` is identical to `git diff d3c31be4c df4ffa791 -- journey1` and to `git diff cbc4e6f4d 727674bb8 -- journey1`, index line included (`diff` rc=0 both).
- **Ruling 123** (`exchange/RULINGS_2026-09-30.md:15-19`, read whole). Its five conditions:
  1. **An ordinary door signs the changed file.** Door 4801 signed these exact bytes by sha256 (`DOOR-4801.md:152`, "I sign the bytes … `c3284e34…`"). The file at the tip has that digest, and its diff from main is E's hunk exactly. 32b states plainly that on this base the condition is still **owed** to an ordinary door over this head. I agree: the bytes are reviewed bytes, but the signature on this base is the ordinary door's to give.
  2. **A second door answers NO.** **I am that second door on this re-cut.** I was charged with "does this bind unreviewed bytes or weaken the instrument?", and I answer NO below. 32b's admission (`:773`, "met on the old base, on a planted root; owed on this commit") is accurate as of its writing. This report is the answer it says is owed.
  3. **One digest per changed bound file:** satisfied, one digest.
  4. **The refusal is recorded first:** satisfied by the maker's 01:28:30 REFUSED before 01:28:48 PASS, in `cb3d32905`'s body. I re-ran the refusal at this head with main's contract (above).
  5. **A register entry, a revert path and a digest:** 32b carries all three.
- **Against door 4802's re-binding list** (`:149-153`): 32b says the digest is valid on this base only, states the unchanged fields as a check, carries door 4704's ceilings, and states that conditions 1, 2 and 4 must be re-established. All four are present.

**32c:** `## 32c (provisional) · 2026-10-12 — the SMS distress witness's leg 12 trades its no-send assertion for a positive control on the same campus (EM-1's commit A; door 4695's A4; rulings 64, 89 and 235; TESTING_DOCTRINE §6; on the precedent of entries 24, 29 and 32)`
- It quotes main's struck assertion and the three replacements verbatim, the same as item 2.
- Its counts reproduce: by direct defs, 11→14 tests, 10→13 helpers and 69→137 calls; 8 removed lines, 7 of them words.
- Its citations check: DOOR-4695 `:290/:291/:293`, MAKER-4765 `:189`, PLAN-INV-4728 `:579`, PLAN-INV-4728-v2 `:355`.
- `grep -n -i -E 'leg 12|cutc'` over DOOR-4801.md gives rc=1, as 32c says.

## 4. The evidence carry (`5b50b66f7`)
- **The commit touches only 13 added files**, all under the two new directories, with no line removed (`show --numstat`).
- **C** is at `e884b36e9`, branch `claude/checkpoint-continuation-20260923`. Each of the eleven files was compared with `cmp` against C's disk file and against C's `HEAD:` blob, at the source paths the READMEs' tables name under `exchange/session-prepared-2026-09-25/`. Every comparison gave `disk=0 headblob=0`, and each sha256 prefix equals the maker's table (for example DOOR-4801 `c7bfa0465486c4fa`, BYPASS-4802 `15bb3d01c5f81a34`, MAKER-4788 `dbe4bb6abb859e5a`).
- **The last lines match the doors README's column:** 4741 REFUSED, REFUSED, SAFE; 4801 SAFE; 4802 `SAFE`/`NO`.
- **What the READMEs say:**
  - the doors' README: "Each is a **check** made by an agent that built none of what it judged" … "These are checks of **the old base** … None was made on `main` or on this re-cut".
  - the makers' README: "Each is a **claim** by the agent that did the work, never a check of it" … "A maker's measurement is a claim until a door re-runs it".
- **The person-data guard:** `packages.spine.pii.non_fictional_pii`, imported from the export (main's PII-1 `pii.py`), returned `[]` for all 13 carried files and for the 82 added register lines.
- **Walls:** a grep for the walled names and the hold-close directory names finds four lines: DOOR-4801 `:227` and `:305`, PLAN-DOOR-4741 `:207`, PLAN-INV-4728 `:738`. All four are path citations saying the path is walled or was not opened. There is no hold-close content.

## 5. Ruling 64(b) over the product, from main's base
- **What main gained over r17's product** (`git diff --stat d3c31be4c a2eed0dfb -- packages web db tools evals verifier scripts .github ARCHITECTURE_MAP.md`): `pii.py` (PII-1), plus test-side modules only: `delivery_receipt_model.py`, `test_delivery_receipt_matrix.py`, `test_fictional_register.py`, `test_lifecycle.py`, `test_pii.py`, `test_send_worker.py`, `test_your_number_never_reaches_the_mind.py`, and the map.
- **EM-1's twelve files overlap that set only in the map,** and EM-1 changes no line of any of those checks. None of the new DL1 or PII-1 modules mentions `contact_attempted` (`grep -c` gives 0 in each). So seating the literal in `fold.HUMAN_ACT_LITERALS` cannot quarantine anything they stage.
- **`console_api.py` (+92 −10):**
  - One route is added, `POST /cards/{card_id}/contact-attempted`, behind `Depends(require_operator)`.
  - The belts run before any connection: `has_visible_character`, then `non_fictional_pii(body.reason)` → 422 naming only the kinds.
  - The other hunks are docstring and refusal-sentence words.
  - The rule at `:1166-1175` ("EM-1 lands only after PII-1", `:1171`) is satisfied on this base. Main's `pii.py` equals PII-1's build `954e5804` (rc=0), and the tip's equals main's (rc=0).
  - Its ceiling sentences are true on main's guard. My value-free probe, assembled at run time, gave: dashed form `['phone']`; `+1` and ten digits written together `['phone']`; an eleven-digit run starting 1 with no `+` `[]`; the `00` prefix with digits together `[]`.
- **`triage/release.py` (+106 −4):** `confirm_handoff` changes only its refusal words. The new `record_contact_attempt` refuses blank names and reasons, takes a tenant-scoped `FOR UPDATE` lock, checks `sms_only` and the live states, does a CAS `UPDATE … AND overlay='engaged'`, and seals with its own `"human"` actor. It weakens no existing check.
- **`store/fold.py` (+23):** the set grows by one, so the fold refuses strictly more.
- **`triage/handoff.py` (+20):** comments only.
- **Is I4b the whole of what PII-1 asks of this unit?** For the route's belt, yes: I4b green on main's `pii.py` is what the unit's own rule names. The run is in item 6, and W-I1 reads `ok`.
  - The other PII-1 demand is the widened register scan over the unit's added files. `test_fictional_register` is green over the tip's tracked tree (item 6).
  - The ceiling is A4.

## 6. Modules, one per call
Every call was `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5077 PYTHONPATH=<copy> python3 -P -m unittest packages.spine.tests.<module>`, with output written to a log file and the exit status read unpiped. Every one exited rc=0.

| module | copy | result |
|---|---|---|
| test_overlay_release (`-v`) | export | `Ran 14 tests in 136.496s` / `OK`; W-I1 `… ok`, W-E1 `… ok`, W1 `… ok` |
| test_human_act_actor | export | `Ran 10 tests in 32.097s` / `OK` |
| test_journey_1_member_reports | export | `Ran 1 test in 42.883s` / `OK` |
| test_stranger | export | `Ran 34 tests in 8.169s` / `OK`, with 0 ERROR/FAIL lines. On the old base without the re-binding it was `FAILED (errors=44)`. |
| test_migrations | export | `Ran 10 tests in 0.578s` / `OK` |
| test_suite_integrity | export | `Ran 6 tests in 49.945s` / `OK` |
| test_tenancy_guard | export | `Ran 11 tests in 38.475s` / `OK` |
| test_fictional_register | **indexed copy** (departure; see Could not verify) | `Ran 13 tests in 16.303s` / `OK`. The index holds the 13 carried files and the register (`ls-files` count 14). |
| test_capability_ledger | indexed copy | `Ran 3 tests in 0.805s` / `OK` |
| `tools/archmap.py --check` | export | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, rc=0 |

EM-1 adds no file under `packages`, `web/src`, `tools` or `evals` (`--diff-filter=A` count 0), so the shard partition gains no module.

## 7. Close
- **W at close:** HEAD `50385f18f6930cf3aa675e4ef4fc2fb2d9a2522a`. `status --porcelain --ignored` gives `!! web/node_modules/` only, the same as at start. I created nothing in W.
- **Docker:** `docker ps -a --format '{{.Names}}' | grep -c 5077` gives `0`, and volumes named 5077 give `0`.
- **Exports:** `tip/`, `idx/`, the planted root and `tip.tar` were deleted with `rm -rf`. Scripts, logs and diffs remain under `<S>/5077/`.
- **H:** I ran no git command against H. I read only the two exchange reports and THE_HANDOFF.

## BLOCKING
**None.**

## Advisory
- **A1. The re-cut lands EM-1 on a main without EM-2, which departs from door 4801's A1** ("EM-1 lands only on a `main` that carries PII-1 and EM-2", `DOOR-4801.md:267`).
  - From my vantage the EM-2 half was an ordering condition, not a check. Its stated reason is that EM-2 "owns journey 1's other bullet and re-binds the same file first" (`:57`). On main, the bound file is exactly E's hunk, and its digest is the one 4801 signed.
  - Consequence: EM-2, the appeals unit and any later change to journey 1 must re-cut over `c3284e34…` and re-bind under ruling 123 with their own doors.
  - The landing should name the departure and its reason. Sequencing is the hand's.
- **A2. Leg 12 no longer runs a texted card alone on a ratified campus with a live fake.**
  - A defect that sends a texted card only when no other eligible card shares its beat would pass the new leg 12. The old leg could not tell "SMS never sends" from "nothing sends" (A4), so this is a trade, not a loss of the A4 property.
  - The informative unmeasured direction is the sabotage, which no hand on record ran: make the texted card send at leg 12 and see assertions 2 and 3 red.
  - Cure, if wanted: name this ceiling in 32c, or run a lone-text beat with `([], {})` before the control is added.
- **A3. The maker's three commits** (`cb3d32905`, `5b50b66f7`, `50385f18f`) carry no `Landing-Basis` trailer. This is the maker's own departure 2. `evals/check_landing.py` reads every commit in the range, so the landing must supply the basis. I did not run it.
- **A4. I4b runs last, after I7, on a hold that is no longer live.**
  - Its biting assertion there is the status: 422 from the belt against 409 from the act. Its "staged unchanged" leg cannot fail at that point.
  - The `+1`-and-ten form on a **live** hold, which is the path where a missed number would be sealed, is not driven. The live-hold no-seal is witnessed for the dashed form (I4) through the same single `non_fictional_pii` call.
  - `record_contact_attempt` carries no person-data belt of its own. The route is its only caller.
  - This is adequate for PII-1's demand today. It is named so that a second caller of the act knows it must carry the belt itself.
- **A5. Still owed before landing, per 32b's own text and the note at CHECKER_CHANGES `:727`:**
  - an ordinary door over this head (ruling 123 condition 1 on this base, and the owner of leg 12);
  - the ruling-147 design door over `Holds.tsx`'s texted branch (W-1 to W-8).
  - Door 4801's open advisories A2 (the `FOR UPDATE` lock is witnessed by nothing), A3, A4, A6 and A7 remain open.

## Could not verify
- **`test_fictional_register` was run in the indexed copy, not the export.** `test_fictional_register.py:400` calls `git ls-files` with `check=True`, so an archive export cannot run it. This departs from the brief, for the same reason the brief gave for `test_capability_ledger`. Both indexed runs also exclude the three walled directories, so they did not scan those tracked paths. The maker's run in W did.
- **Whether E's corrected journey-1 sentences are true on main's product.** That is the ordinary door's question. I note only that main's product delta over r17 is `pii.py` alone, which none of E's sentences concerns.
- **`Holds.tsx`'s claim that the texted sentences are "NOT on that sheet".** `sheets/` is walled and I did not open it. Ruling 147's design questions are not mine.
- **Not run by me:** vitest, `npm run build`, `evals/check_landing.py`, a partition re-derivation (beyond the zero added modules), and any CI. Every figure here is local, Python 3.14.3 (CI uses 3.12).
- **The leg-12 sabotage direction (A2).** Not run, because the brief did not name it.

NO
SAFE
