*Saved verbatim by the orchestrating hand from the GitHub review the CI door identity libration-door[bot] posted on PR #333 (the one review on the PR, state APPROVED, at 2026-10-14T05:28:54Z = 10:58:54 IST, on commit 2bf521dfe; body fetched by `gh api repos/librationhq/platform/pulls/333/reviews`), at 11:00 IST, 2026-10-14. Disclosure: the text below is the door's own; nothing added or removed; one trailing blank line after the door's closing line, if any, is dropped so the last line is the door's.*

**libration-door — records door, exit 0 → APPROVE**

# Records door — 4de20a1..2bf521d

## THE DOOR'S REPORT

_harness: claude; model served: claude-opus-5-5; effort requested: xhigh; tokens in/out: 136899/84198; notional API cost as the harness reports it: $2.7791439999999996_

# Records door: STAGING-1 landing `4de20a160…2bf521dfe`

**How I read it.** I had only the text in this turn. I had no repository, no `git`, no `gh` and no shell output. Every count below comes from reading hunk headers and lines. I computed no digest, ran no trailer parser and ran no test. Where a check needs one of those, I record it as could-not-judge, not as refused.

---

## 1. Shape: PASS

**The paths.**
- There are 27 paths in name-status and 27 diff sections, one per path.
- They split into:
  - 14 branch-side files;
  - 6 files under `evidence/doors/staging-1-2026-10-13/`;
  - 5 files under `evidence/makers/staging-1-2026-10-13/`;
  - `fix_plan.md`;
  - `session/HANDOFF_LOG.md`.
- That equals "the 14 branch-side paths, these eleven, fix_plan.md and session/HANDOFF_LOG.md".
- No path falls under `evidence/captures/`, and there are no others.

**Removed lines.** I enumerated all 22 removed lines:

| file | removed |
|---|---:|
| map | 3 |
| test_migrations | 1 |
| test_console | 7 |
| test_console_quarantine | 2 |
| test_damper | 2 |
| test_drain_worker | 2 |
| test_human_act_actor | 3 |
| test_api | 2 |

`fix_plan.md`, `HANDOFF_LOG.md`, `CHECKER_CHANGES.md` and all 11 records remove nothing.

**The appended files.**
- **`fix_plan.md`:** one hunk, `@@ -16,6 +16,61 @@`, +55 −0.
  - That is 54 lines, each opening `> `, plus one blank line.
  - The block sits after `## Now (top unchecked item = next pass's work)` and its blank line, and before AC-10's banner.
  - It is one blockquote, and every base line is present in order.
  - This equals the banner door's "54 banner lines + 1 blank (+55 -0)".
- **`HANDOFF_LOG.md`:** +6 −0, at the end.
- **`CHECKER_CHANGES.md`:** +162 −0, at the end. Main's last line is kept, then one blank line, then `## 32 (provisional) …`.

**Per-file figures, which I derived from the hunks.** Their sum is +948 −22, and every figure equals the message's.

| file | + | − |
|---|---:|---:|
| 0131 | 181 | 0 |
| test_staging_kept | 325 | 0 |
| apply_harness | 71 (70 + 1) | 0 |
| test_schema_immutability | 68 (1 + 9 + 2 + 56) | 0 |
| test_migrations | 68 (34 + 10 + 18 + 6) | 1 |
| test_console | 19 | 7 |
| test_damper | 11 | 2 |
| test_criteria_expand | 10 (all `#`) | 0 |
| test_console_quarantine | 8 | 2 |
| test_human_act_actor | 8 | 3 |
| test_api | 7 | 2 |
| test_drain_worker | 5 | 2 |
| register | 162 | 0 |
| map | 5 | 3 |

- The message's figures describe the branch over `a2eed0dfb`. I measured the landing over main.
- For the ten files main did not change, those two must coincide.
- For the register, `test_migrations`, the map and `apply_harness`, the branch-side figure itself is not something I can measure.

**Completeness spot-checks.** I line-counted four sections and each equals its hunk header:
- the makers README: 27;
- the doors README: 33;
- `DOOR-STAGING1-b-r5-5102.md`: 113;
- `apply_harness` hunk 1: +70.

`test_migrations`' landed line numbers (block :1414–1446, `"0131": [],` at :1447) equal door 5101's round-5 probe measurement.

## 2. The doored bytes: NOT ESTABLISHED (could not judge)

**The one door-stated sha for a landed file.**
- Door 5101 (round 5) states `c429cad1bbebb4e9c8a5e296d60307b7a4ac3caeca0cc846a2359333fe04527f` for 0131.
- Door 5102 (round 5) states `c429cad1bbebb4e9`.
- I could not compute sha256 of the landed bytes, so equality is NOT ESTABLISHED.
- What I can say is only consistency, not a digest:
  - the landed header carries every round-6 "after" text;
  - it is 181 lines, as the round-6 report says;
  - the SQL from `BEGIN;` matches the doors' description.

**Every other landed file.** No code door states a sha256 for any of the other 13 branch-side files at the landed commit: NOT ESTABLISHED.

**The carried records.**
- The READMEs' 16-hex values match the banner door's stated values as strings:
  - `7de934a8bea0dc25`, `73d4bbe4fa85dceb`, `861e6b3c995f8e73`, `15d43d572264e779`;
  - `9ecbe0f0514b1501`, `9f8fd36ee23f9b3b`, `115e28311bd3d237`, `bf61286957b85bcf`.
- The banner report's `644a0b62f1a8357a` is stated by no door, and cannot be, since it would be that door's own report.
- I computed none of these digests: NOT ESTABLISHED.

## 3. Banner facts, sentence by sentence: none driven false

**Verified against the diff.**
- **The witness's opening** is verbatim (docstring line 1).
- **The migration's quoted words** are verbatim from lines 1–4, after `0131_a_staged_event_is_kept.sql —`.
- **"One function … two ENABLE ALWAYS triggers":**
  - the SQL holds 1 `CREATE FUNCTION`, 2 `CREATE TRIGGER` and 2 `ENABLE ALWAYS TRIGGER`;
  - the only path to `RETURN NEW` is `NOT OLD.folded AND NEW.folded` with whole-row text equality, so folded rows, DELETE and TRUNCATE all raise;
  - `CONSTRAINT = TG_NAME`.
- **42501 for `spine_app`** is asserted as `state="42501"` in the witness.
- **"six tests"**: I counted 6 `test_` methods.
- **"eighty-two refusals"**, derived from `_refused(` calls and the 8 `REWRITES` keys:
  - rewrite test: 2 roles × 2 folded × 8 = 32 (16 per role);
  - flip test: (5 + 8) × 2 = 26 (13 per role);
  - DELETE: 2 + 1;
  - TRUNCATE: 2 + 1;
  - 0127 test: 8 + 10.
  - Total 82, matching door 5102.
- **"every column … alone and beside the flip"**: `REWRITES` covers all 7 non-`folded` columns of the 8 that investigator 5099 lists.
- **The four ceilings** match the header's four `ponytail:` lines. "A superuser stays outside any schema guard" is the header's own sentence.
- **112 = 110 + 2.**
  - Main's `stripped), 110,` is removed and `112,` is added.
  - 0131's stripped code holds 2 `ENABLE ALWAYS TRIGGER`; its comments and quoted literals are stripped.
  - The map moves from 130 to 131 migrations, and its last base row is 0130.
- **The paths**: the round-5 reports, the round-4 reports, the banner report, the maker round 5–7 reports and `INV-STAGING-1-5099.md` are all present.
- **The verdicts**: all four carried code-door reports end `SAFE` under `**None.**`.
- **"WHAT DOES NOT CHANGE"** holds over the 27 paths: none is under `sheets/`, a lane, a ledger, an activation or an adapter.

**Grounds.**
- **G3.1 (ADVISORY; could not verify).**
  - *Claim:* `fix_plan.md`, "door 5102's door-round-one sabotage, the whole-row comparison narrowed by one column, stayed green under the first witness, its B1".
  - *Measurement:* this is a paraphrase, not a copy. B1's heading, as both the message and the register copy it, reads "a sabotage that narrows the whole-row comparison stays green in every witness".
  - *Why I cannot drive it:* the door's own text (`DOOR-STAGING1-b-5102.md`) is neither carried nor on main, so I cannot check whether B1's body carries these words. Its substance agrees with the register's D1 measurement.
  - *What would cure it:* §4.7(3) asks that such an account be copied. Quoting the heading would satisfy that.
- **G3.2 (ADVISORY; could not verify).**
  - *Claim:* the banner's "2026-10-13", and `HANDOFF_LOG`'s "## 2026-10-13 — product landing".
  - *Measurement:* the carried banner-door report was "extracted … at 02:50 IST, 2026-10-14", and the window carried it at run time. So in IST this commit cannot predate 2026-10-14.
  - *Open question:* the commit date and the log's clock are not before me. In UTC (21:20 UTC on the 13th) the date can hold. AC-10's banner shows the same pattern.

**Could not verify.**
- That `c429cad1bbebb4e9` is the landed digest (see check 2).
- That FOLD-ROLE-1 exists at `STATE-2026-10-11.md:1332` in the hand's checkout.
- That ruling 262 carries "The record's reading stands; STAGING-1 lands". The rulings file is not in the diff; only the register, the maker's round-7 report and the banner door read it.
- Entries 32 and 33 rest on the hand's assignment, recorded in the register's round-5 note and in AC-10's log entry. I cannot see the register's headings.
- The 12 SEALED entries and the 14 bound stranger sources. I cannot enumerate either population.

## 4. Commit = PR

- **PR body vs commit body.** Compared paragraph by paragraph, the PR body equals the commit body, trailers included. Whitespace can only be compared as rendered.
- **Commit body vs the pinned landing message:** NOT ESTABLISHED. The pinned file is not before me.
- **Subject vs PR title:** NOT ESTABLISHED. No PR title was supplied.

## 5. Nothing of his: PASS

- None of the 22 `-` lines carries ⌁ or ⚑.
- No `sheets/`, `exchange/founder-lane/` or `exchange/sealed-lane/` path is touched.
- No line pair replaces a ⌁ or ⚑ line, and no added line carries either; the banner's glyph is ⟢. So no blank is filled.

## 6. The capture: NOT AVAILABLE

There is no capture in CI for me, and nothing under `evidence/captures/`. This is not a failure.

## 7. The model that judged: NOT ESTABLISHED

- **The carried reports.** The five door reports carry 0 `model served:` meta lines. Each self-declares "Claude Opus 5.5", which is a self-report and not the harness's answer. None states an effort.
- **The code door's own review** on this PR is not before me.
- **`DOOR_MODEL` / `DOOR_EFFORT`:** I could not read them, because I had no `gh variable list`.
- **This door.** My own context names me Opus 5.5 (`claude-opus-5-5`) and gave no effort value.
- I do not assert that any of these is the most capable model available.

## 8. The declared basis

- **The trailers, by reading** (I did not run `git interpret-trailers`).
  - The last paragraph is exactly three `Key: value` lines: `Landing-Basis`, `Claude-Session` and `Co-Authored-By`.
  - They sit below a blank line after the "Revert: …" paragraph, which is not a trailer.
  - So `Landing-Basis` is a trailer. The banner door's parse found the same three keys, but on the template with its own fills, not on this commit.
- **Basis:** `founder 2026-10-13`, ruling 262, under rulings 265 and 276.
- **His word: NOT ESTABLISHED.** I could retrieve no review, comment or dated ruling of his. The rulings file is not in the diff. The banner door's hedge, verbatim: "Rulings 262, 265 and 276 exist in the hand's rulings file, now on main at `89416c7b7`. I read no GitHub artifact of his account, so under §4.7(8) his word is NOT ESTABLISHED beyond that record."
- **The checkers.** The basis names doors 5101 and 5102 at `fcffe8192`. Both are carried, and both read BLOCKING "**None.**" and end SAFE. Their verdicts cover the tip and probe `86aa496fb`, not this commit; the doors README says so.
- **Ruling 13's first condition**, the oracle in the capture and in CI: NOT AVAILABLE to me.

## Further records grounds (all ADVISORY)

- **R1. A false cross-reference in the register.**
  - *Claim:* `exchange/CHECKER_CHANGES.md`, after "`staging_quarantine`'s rewritable copy (5099's F5, not this unit)": "Each of these is a `ponytail:` line in 0131's header."
  - *Measurement:* the landed header has 4 `ponytail:` lines, and none names `staging_quarantine`. So the sentence is false at this tree.
  - *Why not blocking:* it does not misstate what the unit closes. A dated note would cure it.
- **R2. An immutable header cites the wrong entry.**
  - *Claim:* 0131's header cites "(`exchange/CHECKER_CHANGES.md`, entry 32)".
  - *Measurement:* under the landing's own numbering, entry 32 is HARDENER-1's.
  - Door 5101 (round 4) measured three `## 32 (provisional)` headings on its probe; I cannot see the headings here.
  - The header becomes immutable at landing.
- **R3. A stale "provisional".** `test_criteria_expand.py` reads "since migration 0131 (number provisional)". This is the same defect as door 5101's round-4 A2, missed in one more place.
- **R4. A mislabelled column.**
  - *Claim:* the register's round-5 note, "Total ALWAYS 95 → 97".
  - *Measurement:* that is the map's `CREATE TRIGGER` column. The ALWAYS count is 112.
  - The same label appears in the carried door 5101 round-4 report and the maker round-5 report.
- **R5. A comment names an unbound variable.** The `test_console.py` comment says "`ahead` is the tripwire card", but the code never binds `ahead`.
- **R6. A universal over-reaches.**
  - *Claim:* the message says the register "carries every checker move with its refusal first".
  - *Measurement:* of the six moves, "test_criteria_expand.py, comments only" has no refusal.
  - The empty allowance has no refusal of its own; it shares the anchor commit's.
- **R7. Quoted reports not retrievable (rule 38).** The message quotes door 5102's round-1 refusal and the round-2 and round-3 verdicts. Those reports are not carried and not on main. AC-10 carried its refusals "as history".
- **R8. The message omits the banner door's round-3 advisories.** It does not account for A1 and A2. The hand's decision on them sits only in the carried report's saved header.

## Facts, never values

- **Person-data.**
  - `INV-STAGING-1-5099.md` carries 6 email-shaped addresses at the reserved `example.edu` domain.
  - Four carried files (INV, maker rounds 5, 6 and 7) carry 15 lines of absolute local paths that embed one OS account name. This is the banner door's round-2 A5, which the message records as "the hand's".
- **Credentials.**
  - The trailer carries the exempted noreply address and a session URL. As far as I can judge, neither is a credential.
  - I saw no key, token, password or DSN secret.
- **Instruction found.** The banner report's saved header says "the records door reads the carried set at the PR". That is an assignment placed in evidence.
  - I made that read on my own mandate.
  - The carried `M-STAGING-1-5100-round7-report.md` is, by its content, maker round 7: "maker 5100's round-7 SubagentHandback", "MAKER 5100 — STAGING-1 round 7".
  - Its digest is not computed.

## Verdict

**Blocking grounds driven: none.**

**Could-not-judge:**
- check 2: the digests;
- check 4: equality with the landing message, and the subject against the PR title;
- check 6: the capture is NOT AVAILABLE;
- check 7: the model;
- check 8: his word, and the oracle.

None of these may be read as an approval.

RECORDS SAFE
