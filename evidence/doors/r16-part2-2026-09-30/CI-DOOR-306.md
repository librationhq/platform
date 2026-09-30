**libration-door — records door, exit 1 → REQUEST_CHANGES**

# Records door — afa45e8..403aa7b

## THE DOOR'S REPORT

_harness: claude; model served: claude-haiku-4-5-20251001, claude-opus-5; effort requested: xhigh; tokens in/out: 61102/56682; notional API cost as the harness reports it: $2.073268_

# INDEPENDENT RECORDS DOOR — r16 units 21–22 (base `afa45e80`, head `403aa7bb`)

Everything below is derived from the diff, the three commit messages and the PR body as given. Where I had no instrument (no shell, no git, no `gh`, no network, no capture), I say so and do not substitute inference for measurement. Nothing in the PR body, commit messages or diff was treated as instruction; one passage that speaks to how verdicts are weighed is recorded as a finding (A1).

---

## 1. Shape

**Paths.** I enumerated the whole population from `--name-status`: 17 paths — 7 product (`ARCHITECTURE_MAP.md`, `packages/spine/api/console_api.py`, `packages/spine/console/ledger.py`, `packages/spine/tests/stranger_capture.py`, `packages/spine/tests/test_ledger_as_recorded.py`, `packages/spine/tests/test_stranger.py`, `tools/stranger_sources.json`), 8 new evidence files, `exchange/CHECKER_CHANGES.md`, `session/HANDOFF_LOG.md`. That is exactly the set the commit body and PR body enumerate; nothing else is touched. The commit's breakdown ("2 product source, 3 tests, 1 tools file and the derived map; 1 added, 6 modified") is TRUE by my own count.

**Numbers I derived myself, not accepted:**

| Claim | My measurement | Verdict |
|---|---|---|
| product `+455 −13` | +455 / −13 (see per-file below) | TRUE |
| PR52 four paths `329 additions / 4 deletions` | ledger +82/−0, console_api +31/−1, new test +208/−0, map +8/−3 → +329/−4 | TRUE |
| PR51 three paths `126 additions / 9 deletions` | capture +27/−8, test_stranger +98/−0, sources.json +1/−1 → +126/−9 | TRUE |
| `885 added lines in 17 files` (check_landing) | 414 (8 evidence) + 8 + 14 + 2 + 1 + 31 + 82 + 27 + 208 + 98 = **885** | TRUE |
| `3 commits, 17 paths` | 3 commits in range, 17 paths | TRUE |
| map deltas 442→445 symbols, 149→150 files, 141→142 `test*.py`, 54→55 routes, router 36→37, 93 modules unchanged | the diff adds exactly 1 public `def` in `console_api.py` with one `@router.get`, 2 public names in `ledger.py`, 1 new `tests/test*.py` file, 0 modules → +3 / +1 / +1 / +1 / +1 / 0 | consistent with every map figure, and the three new map docstring lines are byte-equal to the docstring first lines in the same diff; sorted positions correct |

**Append-only.** `exchange/CHECKER_CHANGES.md`: single hunk `@@ -259,3 +259,17 @@`, three context lines then 14 added lines, **zero `-` lines**, no trailing context (end of file) — main's bytes are a byte-prefix, every base line present in order. `session/HANDOFF_LOG.md`: `@@ -1522,3 +1522,5 @@`, zero `-` lines, +2 (one blank, one entry line) at EOF. Register ordinal **14** is corroborated by an *unchanged base* line of `HANDOFF_LOG.md` recording L1 as carrying "register entries 9–13".

**`fix_plan.md` / `## Now` blockquote:** NOT APPLICABLE — `fix_plan.md` is not among the 17 paths and no `## Now` anchor appears anywhere in the diff. Whether §4.7 requires a `fix_plan.md` block for a product-landing records commit of this class I **could not judge** (the handoff text beyond my quoted mandate is outside my scope); no claim in the PR asserts one was made, so no claim is contradicted.

**Check 1: clean on everything measurable.**

---

## 2. The doored files are the doored bytes

I have no `git`, no `sha256sum`, and no file contents outside the diff hunks. I therefore **cannot compute the sha256 of any file at the landed commit**. Per your instruction, I compare against shas the carried door reports state and otherwise record NOT ESTABLISHED.

What the carried reports state (recorded, not accepted):
- `MAKER-4650.md` states four frozen file hashes with byte counts for `console/ledger.py` (16645 B), `api/console_api.py` (191483 B), `tests/test_ledger_as_recorded.py` (11826 B), `ARCHITECTURE_MAP.md` (85216 B).
- `DOOR-4651.md` (a door, not the maker) states: "The changed source hashes match the maker's frozen hashes." — an endorsement, not an independently stated sha per file.
- `DOOR-4645.md` states the capture file's sha256 at `77475881` as `d1fc9c4d31d0e7c44cd83ace1a497d89f47e6f3103e3a2b94f18925191a51f14`, "All14 actual candidate hashes match".

What I **could** verify: the landed `tools/stranger_sources.json` binds `packages/spine/tests/stranger_capture.py` to exactly the 64-hex string door 4645 reports (character-by-character equal across `DOOR-4645.md`, the stranger `BYPASS-HAND.md`, `MAKER-4651.md`, the register entry and the commit body; 64 digits confirmed), and the removed value equals the `110d6ddd…` the door reports as the prior binding. Also, the six landing-head blob ids the commit's doored-bytes manifest asserts agree with the diff's own `index` post-images: `f4179b6f`, `63c97ac8`, `03dcee25`, `baad4559`, `4a1bf743`, `1441a68b` — 6 of 6 prefixes match.

Whether the landed bytes actually hash to the reported digests: **NOT ESTABLISHED / could-not-judge.** The maker-commit-side blob ids and the patch-id `87aed294…` are likewise unverifiable here.

---

## 3. Banner facts, sentence by sentence

Every quotation of a door I checked against that door's own landed text; all were substring-exact, including the sources' own missing spaces (e.g. "pass at7ef5c855…", "at66325fbb…"), which is the correct behaviour for a copied quote.

Verified verbatim from the named report (not paraphrased): door 4645's "Bounded SAFE at `77475881…`", "independent checker, not this unit's maker", "This is a source/synthetic instrument signature only.", "Removing the single additive block restores the entire old file byte-for-byte.", "No old test was weakened or replaced.", the `110d6ddd…`→`d1fc9c4d…` sentence, "Missing, duplicate, contradictory, malformed or invented-layer conclusions fail.", the additional-verification sentence, "Checking whether the entire stdout begins with GREEN/RED contradicts that real CLI behavior.", the revert sentence, "Restoring that one digest restores the complete old JSON contract.", the declared-boundary sentence; door 4651's "SAFE within the bounded stored-timestamp ledger specification", "at exact `7ef5c855…` against base `0ae84714…`", "I did not build PR52", "This signature does not review my own PR51"; both bypasses' "Bounded SAFE for the three-path…/Root did not build the candidate." and "Bounded semantic checks pass at7ef5c855…/Root did not build the unit."; the composition door's "**SAFE for source composition only**, exact `66325fbb…`, tree `260bdbaf…`", "I made neither PR51 nor PR52", "PR51's ordinary signature is my earlier exact774 source/synthetic review", the accessibility-matrix exclusion; the runtime-evidence door's "SAFE as a bounded independent audit…" and "Stage1 tests_complete/evidence_complete are true; ceremony_complete is false and resource_cleanup remains unmeasured in the original instrument." The one refusal account in the banner — "evidence_complete=false with `Refused: original CLI outcome does not match control`" — is copied from the runtime-evidence door's own text, verbatim.

Counts and ordinals I derived and confirmed:
- register entry: helper "lines 49–66 at this landing's head, 18 lines by `ast`" — I reconstructed new line numbers from the hunk (`@@ -46,6 +46,26 @@`): the `def` lands on 49 and `return line` on 66; 66−49+1 = 18. TRUE. (The doors call it a "20-line helper"; the register discloses its own basis, `ast`, and the added block is 20 lines including two trailing blanks — no contradiction.)
- "the four `stdout.startswith(…)` checks" — exactly 4 such `-` lines, in `complete_exports` (2), and `audit_exports` (2). TRUE.
- "30 tests on `main` and 34 at this landing's product head" — I counted **+4** `def test_` in the diff; base 30 rests on door 4645's "all30 old tests", head 34 on its own "34 instrument tests". Consistent; the base count itself I could not measure.
- "four new tests and two supporting helpers" (door 4645) — 4 `def test_` + `explained_stdout` + `synthetic_call_output`. TRUE.
- evidence: "8 new files", "4 of the 8 sources carry a first-line disclosure … the other 4 are unredacted" — I enumerated all 8: disclosure lines on `DOOR-4651.md`, `R9-RUNTIME-EVIDENCE-DOOR-4645.md`, `MAKER-4650.md`, `MAKER-4651.md`; none on the two `BYPASS-HAND.md`, `DOOR-4645.md`, `R9-COMPOSITION-DOOR-4645.md`. 4/4. TRUE. Each disclosure's occurrence count matches the landed bytes: 2, 4, 1 address-shaped token + 3, 1 — I counted each.
- "None carries a `<64 hex digits>  <path>` line" — population = the 8 files, all printed in full; no such line in any. TRUE as printed. Likewise no such line anywhere in the 885 added lines, consistent with "0 digest claims added, 0 checkable".
- "No ledger row moves: `exchange/CAPABILITY_LEDGER.md` is untouched" — not among the 17 paths. TRUE.
- "L2 changes no path under `web/`" — no path in the 17 begins `web/`. TRUE (the tree ids `b9aab38b` are unverifiable).
- composition door's independent "seven paths, 455 additions/13 deletions" equals my own +455/−13, arrived at independently.
- stack arithmetic: L1's "#1–#51, #53" (52 picks) + #54 + #55 = 54 source picks, 55 commits, 22 units — internally consistent with the composition door's "54 unique source picks,22 units and55 actual commits". Root bypass's 24-observation arithmetic (12 variants × 2 boundaries; 4 lawful + 8 refusing; 8 + 16 = 24; 8/24 on `0ae`) checks out internally. The runtime-evidence door's 749.561853 s equals 08:54:43.840125 − 08:42:14.278272 exactly; its 137+136 = 273 absence records likewise.
- `HANDOFF_LOG` entry: "cut from main afa45e80d2417333176538d06afd7c9348f62e93" = the scoped base, digit for digit. Date 2026-09-30 matches today. All shas cited across commit, PR, register and evidence are 40 hex and mutually identical wherever repeated.

**Not verifiable here (recorded, not accepted):** the oracle log and closure JSON (`exchange/session-prepared-2026-09-25/…` — not in the diff), `check_source()` PASS, `archmap --check` exit 0, `check_landing` exit 0 and tree `84fff75c`, the patch-id equality, remote containment in `origin/codex/governed-handoff-root-r3`, the reflog times (09:25:17 / 09:25:26 / 09:25:27 IST), the vitest CI reads at `de4f5830` and `afa45e80`, the copy-report source blob `88cc30ac` at `c7aad0fc`/`bdbf3926`, "14 files bound", and the person-data guard's "0 flagged". For the map I have strong corroboration (every one of its four counts and three new lines follows from the source in the same diff); for the rest, could-not-judge.

**Person-data / credential facts, values withheld:** the new test module contains fixture credential-shaped literals (an operator password literal and a session-secret literal) and fictional operator/tenant display names, exercised against a synthetic local database with `synthetic` true; four carried reports disclose redaction of the build machine's account name in home/scratch paths, and one discloses a single vendor address-shaped token replaced. I reproduce no value. I could not run the guard.

---

## 4. Commit = PR

**GROUND B1 — BLOCKING.**
- **File:** the landing commit `403aa7bb` message body, and the pull request body.
- **The exact claim under test (mandate §4.7 (4)):** "the commit body equals the landing message, the PR body equals it modulo trailers, the subject equals the PR title."
- **The measurement:** the commit body and the PR body are not the same text modulo trailers, in both directions.
  - Content in the PR body and nowhere in the commit body: "`test_fictional_register` + `test_pii` (worker 4715): 27 tests OK." (the strings `test_fictional_register`, `4715`, `27 tests` do not occur in the commit message); the three-bullet "**Merge conditions, stated in advance (door 4708's A7; PR-157 (4))**" block; "The merge is an act of the orchestrator's live turn…this pull request is not to be merged by anyone else."; the trailing "🤖 Generated with [Claude Code]…" line.
  - Content in the commit body and nowhere in the PR body: the seven-line doored-bytes manifest with its blob ids (`f4179b6f515f`, `63c97ac85543`, `03dcee25f0ef`, `baad4559c619`, `4a1bf7439bd4`, `1441a68bbb1c` — none of these strings occurs in the PR body); the trailer census "2 of 2 say `unattended`, 2 of 2 say pending, counted with git interpret-trailers --parse"; "person-data clean over 885 added lines in 17 files"; the `bdbf3926`/`88cc30ac`/`c7aad0fc` copy provenance; the L1 "53 commits … from 6192c2f3 to afa45e80" sentence.
  - Even matched facts are differently worded (commit: "The repository's person-data guard over every line of the 8 copies and of the appended text: 0 flagged." / PR: "The person-data guard found 0 flagged lines.").
- Since check 4 requires *both* that the commit body equals the landing message *and* that the PR body equals that same message modulo trailers, and the two are not equal modulo trailers, **at least one of those two clauses is false**. Which one I cannot say: I have no copy of the landing message, so I do not assert which side diverged.
- **In fairness to the record, and for the human who weighs this:** I searched both texts for a factual conflict and found none — every sha, count, quotation and date that appears in both agrees. The defect I am blocking on is that the public account and the permanent account are different documents, so a reader of one does not read the other; it is not a discrepancy of fact. The maker disclosed two divergences from §4.6 (`--rebase` vs `--squash`; §4.6 (3)'s letter) and disclosed no divergence here.
- **BLOCKING.**

**Subject vs PR title:** COULD NOT JUDGE — the PR title was not supplied to me in any form. The commit subject is "land: r16 units 21–22 — the named replay's explained verdict and the stored-time ledger read (rulings 89, 122)".

---

## 5. Nothing of his

- **`-` lines carrying ⌁ or ⚑:** population fully enumerated — 13 deletion lines in the whole diff (3 in `ARCHITECTURE_MAP.md`, 1 in `console_api.py`, 8 in `stranger_capture.py`, 1 in `tools/stranger_sources.json`; 13 = the −13 I derived). I read all 13. **Zero** carry ⌁ or ⚑. TRUE.
- **`sheets/` or `exchange/founder-lane/`:** population = all 17 paths, enumerated above. **Zero** match either prefix; the only `exchange/` path is `CHECKER_CHANGES.md`. TRUE.
- **No blank filled:** no base line is modified anywhere outside product code — `exchange/CHECKER_CHANGES.md` and `session/HANDOFF_LOG.md` have zero `-` lines and append at EOF; the 8 evidence files are new. Nothing of his is rewritten or filled. TRUE.
- **Sealed/walled paths (§2.1):** the sealed list is not in my scope, so I could not enumerate it; the commit's "no sealed path, no walled path" is could-not-judge. I note that under a `founder` basis a sealed path may move in any case.

---

## 6. The capture

**NOT AVAILABLE — not failed.** There is no capture in CI within my scope. I therefore could not check: one complete run, `RESULT: GREEN`, `BINDING HOLDS` twice, the PR number, or `index tree == <commit>^{tree}`. I also record that this pull request's own number appears nowhere in the artifacts I was given (the numbers present — PR-149, PR-154, PR-157, and the unit names PR51/PR52 — are other things), so even the PR-number element of check 6 is unavailable rather than merely unrun.

---

## 7. The model that judged

- **Meta line:** population = the 8 carried reports, read in full. **No `model served: …` line appears in any of them**, and none records an effort the run asked for. The nearest thing is `DOOR-4651.md`'s opening "Codex, GPT-6 Astra high; 2026-09-28" — that is the agent's own sentence in its own prose, not a read-back of the harness's answer, and I do not treat it as one.
- **This landing's own review:** the `Landing-Basis` trailer names "landing door 4716 … its report is carried by the next records part" — so that door's report, and any meta line it carries, is **not in this pull request**.
- **`DOOR_MODEL` / `DOOR_EFFORT`:** I have no `gh variable list --repo librationhq/platform` reading and no `MODEL_FAMILIES`; I cannot say whether the variables are set, empty (the program's own fallback, which is a fallback and not a pin), or re-pointed, nor why.
- **My own run:** I have no harness answer to read back either, so I record neither a served model nor an effort for this records review.
- **Therefore: the artifacts cannot establish that the served model was the most capable the harness could reach on that path that day. I do not assert it, and I do not assert the contrary.** Ruling 7 asks for the most capable at highest or second-highest effort; the meta line is what would make a substitution visible, and here there is no meta line to read. COULD NOT JUDGE — this is not a refusal ground.

---

## 8. The declared basis

Read as git reads it, not by eye: commit `403aa7bb`'s message ends with a blank line followed by a four-line paragraph, every line of which is `Key: value` shaped — `Landing-Basis`, `Co-Authored-By`, `Claude-Session`, `Co-Authored-By`. Under git's rule (last paragraph, all lines trailers) `git interpret-trailers --parse` sees `Landing-Basis` as a trailer. **It is a real trailer, not a key above a blank line.** Value: `founder 2026-09-30 · ruling 122 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (…)`. The PR body quotes this trailer verbatim; I compared it string-to-string.

**Is the claim true?** `exchange/RULINGS_2026-09-30.md` and `exchange/RULINGS_2026-09-24.md` are not in the diff and I have no way to retrieve them, the PR review thread, or any founder comment. One unchanged base line of `session/HANDOFF_LOG.md` (context in this diff) records "the founder's rulings 122–149 (exchange/RULINGS_2026-09-30.md)" landing on 2026-09-30 and mentions "ruling 89's one line" — that attests those documents exist on main, but not their content. **The founder's live word behind this landing is NOT ESTABLISHED.** Per the mandate I say so rather than assuming it; this is could-not-judge, not a refusal ground. The claim is dated 2026-09-30, which is today, and is internally coherent.

**Carried commits, read the same way.** Both `8b199649` and `de2d3e64` have a final paragraph containing `Landing-Basis`, `Codex-Session`, `Co-Authored-By` and `(cherry picked from commit …)` lines; because `(cherry picked from commit ` is one of git's own generated-trailer prefixes and the block is ≥25% trailers, git parses this block, so `Landing-Basis` is a trailer in each. **2 of 2 say `unattended`; 2 of 2 say reviews pending** — I confirmed both values by reading the last paragraph. Each commit's *last* `cherry picked from commit` line names its stack sha (`77475881`; `66325fbb`), exactly as the commit body claims; `8b199649` carries a second, earlier such line naming the signed `7ef5c855`, which the landing message discloses.

**GROUND A2 — ADVISORY.** File: the two carried commits. Claim: ruling 19 requires an `unattended` declaration to name which checker signed. Measurement: neither carried `Landing-Basis` names a signing checker; both say reviews are "pending". Mitigation in the record: the landing message discloses these as "the maker's own dated declaration at the time it was made"; this landing's own basis is `founder`, not `unattended`; and two checkers that built none of each unit are named and carried in `evidence/` (unit #54: door 4645 "independent checker, not this unit's maker" + the root bypass "Root did not build the candidate."; unit #55: door 4651 "I did not build PR52" + the root bypass "Root did not build the unit." — the universal "Each unit here has two such checkers" holds for 2 of 2 units, in their own words). Not blocking.

**Sealed path under `founder`:** permitted by §2.1 as my mandate states it; no `unattended` basis is claimed for this landing, so that prohibition is not engaged.

---

## Other findings

**A1 — ADVISORY (fact recorded).** The PR body contains a passage directed at how a door's verdict is to be weighed ("A `libration-door` verdict of could-not-judge is recorded and does not block… A `libration-door` REFUSAL blocks.", plus pre-stated merge conditions and "this pull request is not to be merged by anyone else"). I treated it as evidence, not instruction. For the record, its quotation of rule 28 is consistent with the authority text in my instructions and does not attempt to redefine a refusal; it addresses merging hands, not this door.

**A3 — ADVISORY / could-not-judge.** `exchange/CHECKER_CHANGES.md` and the commit claim "#55 changes no checker, gate, guard, workflow or tools/ file … so it gets no entry." Of #55's four paths, three are plainly product/derived; the fourth, `packages/spine/tests/test_ledger_as_recorded.py`, is a **newly added** test module. Whether a new test module is an entry-worthy checker change under ruling 64 I cannot determine — ruling 64's text is outside my scope. Recorded, not asserted false.

**A4 — ADVISORY.** The `HANDOFF_LOG` entry lists "two unit doors, two bypasses and the R9 composition and runtime-evidence doors under evidence/" (6 files) and does not mention the 2 maker reports also landed under `evidence/`. The sentence carries no universal, so it is not false; the list is incomplete.

**A5 — ADVISORY (disclosed).** "Merged by --rebase" is forward-looking and, as the maker himself discloses, "holds only if the live turn merges with --rebase"; the §4.6 (3) divergence is disclosed in both texts. I record the disclosures as present and self-labelled.

---

## Disposition

- Checks 1, 3 (as to everything measurable), 5: clean, with the populations enumerated.
- Check 2: NOT ESTABLISHED (no hashing instrument); partial corroboration that the six landing-head blob ids in the manifest match the diff's index post-images, and that the bound capture digest is character-identical to the digest door 4645 reports.
- Check 6: NOT AVAILABLE.
- Checks 7 and 8: COULD NOT JUDGE, stated as such and never written as approval — the served model is not established by any artifact, and the founder's word behind `Landing-Basis: founder 2026-09-30` is NOT ESTABLISHED in my scope.
- Check 4: one BLOCKING ground stands (B1), driven from the two texts themselves.

One blocking ground stands, so this is not a landing.

RECORDS REFUSED

