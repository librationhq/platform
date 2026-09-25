# RECORDS DOOR 4473: the third records landing of 2026-09-24 (PR 197)

**Checker:** worker 4473, Claude Opus 5.5. I built none of this, spawned no agents and changed no tracked file. This report is the only output.

**Ruling 89:** only a BEHAVIOUR or SECURITY finding blocks. For a records-only landing, that means one of five things:
- a hold-close or person-data leak;
- a sealed or never-open path touched;
- a record rewritten rather than appended;
- a digest claim false against the tree;
- a founder's mark (⌁, ⚑) on a removed line.

Everything else is advisory.

## Range pinned

- After `git fetch origin`:
  - `origin/main` = `3f0d8c1ca07f4fe443ca968bfa40658b3d9f413c`
  - `origin/claude/land-records-3-2026-09-24` = `6e3f77248c2ec0261eda227b092187f2fbe9da01`
- `git rev-list --count origin/main..<tip>` returned `1`. The commit's single parent is `3f0d8c1c`, which is also the merge-base.
- `gh pr view 197`: OPEN, base `main`, headRefOid `6e3f7724…`, the same bytes I reviewed.
- **Worktrees.** I reviewed in a scratch worktree (`git worktree add --detach …/door4473/wt origin/claude/land-records-3-2026-09-24`) and used a second disposable overlay for the apply_drafts dry run. I removed both: `git worktree list | grep -c door4473` returned `0`. The launch worktree's `git status --porcelain` returned `0` lines.

## 1 · Shape: PASS

`git diff --name-status origin/main..HEAD` lists 7 paths, all `M`:

| Path | Lines |
|---|---|
| `evidence/NEXT_FREE.md` | +52/−0 |
| `exchange/DOCKET-2026-09-24.md` | +50/−0 |
| `exchange/PRESUMED_RULINGS.md` | +36/−0 |
| `exchange/RULINGS_2026-09-24.md` | +15/−0 |
| `exchange/digests/cost-ledger-2026-09-24.md` | +33/−0 |
| `exchange/enacting-2026-09-24/apply_drafts.py` | +25/−2 |
| `exchange/enacting-2026-09-24/vault-mirror.py` | +63/−67 |

- `git diff --summary` is empty: no mode change, create, delete or rename.
- I grepped the names against the walled patterns and the fifteen sealed paths. There was no match (rc 1).

## 2 · Append-only: PASS

**Byte-prefix proofs.** For each record file I ran `diff <(git show origin/main:<f>) <(head -c N <f>)` (rc 0) and `cmp -n N` (OK):

| Record | Main | Landed | Result |
|---|---|---|---|
| RULINGS_2026-09-24.md | 86881 B / 1382 L | 87783 B / 1397 L | PREFIX-OK |
| DOCKET-2026-09-24.md | 4423 B / 17 L | 37914 B / 67 L | PREFIX-OK |
| NEXT_FREE.md | 2988 B / 30 L | 7977 B / 82 L | PREFIX-OK |
| cost-ledger-2026-09-24.md | 3469 B / 28 L | 7986 B / 61 L | PREFIX-OK |
| PRESUMED_RULINGS.md | 18836 B / 304 L | 21359 B / 340 L | PREFIX-OK |

- Main's last byte is `0x0a` in all five.
- **Removed lines.** The five record files have 0 removed lines each. Across the whole range there are 69 removed lines, all in the two scripts (2 + 67).
- **Founder's marks.** No removed line carries ⌁ (`e2 8c 81`) or ⚑ (`e2 9a 91`), by both a glyph grep and a byte grep. The pattern is live: the same grep finds marks in 132 files on main.
- **Against the evidence branch.** The evidence branch's DOCKET and NEXT_FREE have grown since. The landed copies are byte-prefixes of them, so nothing diverges.

**apply_drafts.py hunks:**
- `@@ -177`: the header changes from "rulings 63–93" to "63–97".
- `@@ -194`: entry 64 gains "— read with 95 below, which narrows the pin constants `VISION_SHA256` and `CONTRACT_SHA256` to the hand's mechanical re-seat when his selection enacts a text he ratified by digest."
- `@@ -229`: 21 added lines, entries 94–97, inside the appended `R2_AND_RULINGS` text. No anchor is added.

**vault-mirror.py** has one hunk, `@@ -2,117 +2,113`:
- the docstring is rewritten (atomic; the auto-publish warning; no draft placement);
- `shutil` is dropped;
- `NEW_SEAL` is hoisted to a constant;
- files are read and written as bytes;
- every check and every new byte sequence comes before the three `write_bytes` calls;
- `--place-declaration` and unknown flags are refused;
- step 5 only prints.

## 3 · Nothing of his, nothing hold-close, no person-data: PASS

I swept all 274 added lines (from `git diff -U0`, keyed by new-file line number):

- **Zero hits for every shape:**
  - an email address;
  - a NANP or international phone number, `555-01xx` or E.164;
  - an AWS key id, a private-key block, or a GitHub, Slack, Stripe, OpenAI or Anthropic token shape;
  - a Twilio SID, a JWT, a credential assignment, a URL, an SSN shape or a card-number shape.
- **The one `@`** is at `DOCKET-2026-09-24.md:37`. It is a commit reference, not an address.
- **The one long hex/base64 hit** is `vault-mirror.py:41`, `NEW_SEAL`. It is the act-10 §22 seal constant. It was already inline in main's copy of the script and appears in main's `ACT-10-SECTION22.md` and `PREPARER-REPORT-4433.md`. It is not a credential.
- **Names:**
  - A Python scan of the added lines finds no pair of capitalised words.
  - The only person-like token is NADIA (`DOCKET:20`), a fictional fixture resident.
  - No founder name or handle appears.
- **Control characters:** zero NUL, CR, U+2028/2029, BOM, bidi or zero-width characters in the added lines, and zero NUL or CR bytes in any of the seven landed files.
- **Hold-close and the vault:**
  - The records cite paths only.
  - The walled-path mentions (`DOCKET:32`, `:51`, `:57`) record wall slips and a names-only check, with no content.
  - vault-mirror.py's two vault anchors (the §18 covenant pin row and the verify-pins.sh constant line) come over unchanged from main's copy; the only addition is `.encode("utf-8")`. The pin row's text also appears once in main's own `3_Engineering.md`.
  - `vault-mirror.py:9-11` gives the vault's possible auto-publish as the hand's memory, adding "it read no vault path to confirm".
  - This door read no vault path.

## 4 · Digest claims: PASS (0 claims)

- `grep -E '(^|[^0-9a-f])[0-9a-f]{64}  [^ ]'` over the added lines returns 0. A looser pattern allowing any whitespace also returns 0.
- The only 64-hex string in the range is `vault-mirror.py:41`. It is a constant, not a `<digest>  <path>` claim.
- `gh pr view 197 --json statusCheckRollup` shows "the deterministic checker" at `SUCCESS`.
- I checked the constants against main anyway. They agree:
  - main's `1_Vision.md` sha256 is `19c6fc0a82a0…`;
  - `OLD_VISION` (`vault-mirror.py:40`) is the same;
  - main's `evals/check_pins.py:14` `VISION_SHA256` is the same.

## 5 · The two scripts: PASS

### apply_drafts.py

**Entries against the rulings.** The rulings are in main's `RULINGS_2026-09-24.md` (94 at `:1252`, 95 at `:1282`, 96 at `:1319`, 97 at `:1352`).

- **94** (`:234`): "enacted verbatim, with 67's one substitution and dated READ WITH notes that change no approved word". This means the same as ruling 94's Amends line.
- **95** (`:238`):
  - The heading, "extends 66's second step, narrows 64", matches the ruling.
  - The body carries the ratified bytes verbatim, the session reference, one door, the four pin items by name and the five exclusions.
  - It drops "where later rulings bear on it". The note therefore becomes unconditional, which is narrower for the hand, never wider.
  - It drops the narrowing of the hand's reading of 72. That falls outside this file's scope by the section's own preamble ("what each changes in THIS file").
- **96** (`:246`):
  - It carries his amendment under law 7, by his hand, as act 11: the pinned small box for Phase 1, again on staging at Phase 2's exit, and no number changes. That matches the ruling.
  - It drops "before any real use" and the enumerated floors and conditions. The act-11 appended text carries those in full (`:323-336`).
- **97** (`:250`):
  - It carries the selected option's "One fictional send per rehearsal". This is the bound the ruling's own Amends line dropped, and door note 1 (`RULINGS:1388-1392`) records it.
  - It also carries the sandbox, the `.env` key read only by the application process, the disclosure, and his word (85).
  - It drops "and to no other" and "Twilio and every other wire stay closed".
- **Entry 64's note** (`:197`): it names the two constants `evals/check_pins.py` holds (`VISION_SHA_PREFIX` lives in `tools/session.py`), and it defers to 95.

**Judgement:** no entry widens a grant or narrows a reservation of his. There is no meaning-changing paraphrase. A5 asks for his words wherever they were dropped.

**Anchors are verified before the first write.** The diff does not touch this logic:
- `MAY_DIFFER` (`:33-35`) refuses any porcelain path beyond act 10's three files.
- `run()` (`:41-55`) counts every edit anchor before the first write.
- `approved()` (`:58-70`) binds each addendum to the sha256 that `public-selections-preview.md` records.
- Ruling 67's struck sentence and the floors anchors are counted at module level.
- The new entries sit in appended text and add no anchor.

**Driven in a disposable overlay at the landing tip** (`…/door4473/overlay`, since removed):
- **The run.** `python3 -B exchange/enacting-2026-09-24/apply_drafts.py` returned rc 0. The output ran from `appended: CAMPAIGN_CONTRACT.md` to `appended: exchange/MERGED_FLOORS_PROPOSAL.md`. The porcelain listed exactly the six files the script names. Entries 94–97 rendered byte-identical to the script's text.
- **Re-run on the dirty tree.** It printed `REFUSED: the tree differs from origin/main beyond act 10's three files; start from a fresh branch of origin/main`.
- **Anchor sabotage.** I sabotaged the 8th queued anchor, in `3_Engineering.md` (a MAY_DIFFER path). The script printed `REFUSED: 3_Engineering.md: expected the anchor exactly 1× and found 0×`. The porcelain showed only the file I sabotaged; `CAMPAIGN_CONTRACT.md`, the first queued write, was untouched. I restored it (porcelain 0).

### vault-mirror.py (read whole, NOT run)

- **Every check comes before any write.**
  - `:61-62`: all six files must exist.
  - `:65-67`: a non-empty `git -C <vault> status --porcelain -- 1_Truth` (untracked files included) means REFUSED.
  - `:69-75`: the platform pin is read from `check_pins.py`, must differ from `OLD_VISION`, and must be the hash of the platform's Vision.
  - `:77-78`: the master Vision must hash to `OLD_VISION`.
  - `:83`: the covenant row anchor must occur exactly once.
  - `:91`: the hook anchor must occur exactly once.
  - The three new byte sequences are computed at `:74`, `:87` and `:92`.
- **Exactly three writes**, at `:95-97`. They are `write_bytes` calls on `1_Truth/1_Vision.md`, `1_Truth/3_Engineering.md` and `1_Truth/hooks/verify-pins.sh`. There is no other write call.
- **It commits nothing.** The only git calls are `status --porcelain` (`:65`) and `diff --stat` (`:113`).
- **It places no draft.** `--place-declaration` is REFUSED (`:50`). Step 5 only prints the path (`:109`). Unknown flags are refused (`:55`).
- **The auto-publish warning** is in the docstring, `:9-14`.
- **Three improvements over main's copy:**
  - unknown flags were silently ignored; they are now refused;
  - `read_text`/`write_text` could translate line endings; the script now works in bytes;
  - checks and writes were interleaved, so an anchor missed at step 3 left step 1 and 2 files written; now nothing is written.

## 6 · PR-10: PASS on form, numbering and the docket line, with one factual misstatement (advisory A1)

**Form and numbering.**
- The five fields are there in the ledger's bold form: `:308` The question, `:315` What the hand assumed, `:323` Its reasoning, `:328` The reversal cost, `:335` How to undo it.
- The heading at `:306` reads `## PR-10 · … — 2026-09-24`. It follows PR-9 (`:284`, dated 2026-09-19). Main's ledger holds PR-1 to PR-9 only.

**Facts that match the record:**
- The edge's guard, effect and refinement match main's `packages/spine/statespec/model.py:505-530` and `:811`, and DOOR-4463 §1.
- "No new literal, no migration", "no new explorer state at either bound" and "minimal and self-describing" match DOOR-4463 `:36` and `:97-98`.
- "Inside the confession's own transaction under the card lock; seals `impact.expanded{audience_ref, snapshot_id, by, reason}` in the naming human's name" matches DOOR-4463 `:392` and its §3 lock table (the confession takes C first).
- "I1 and I6 broken (door 4450, driven)" matches `evidence/doors/u11d-protect-complete-2026-09-24/DOOR-4450.md:272-277`.
- "NOT a bare revert … five non-presumed cures … would refuse every confession on a completed card" matches DOOR-4463 `:376-379` and `:395`.
- The two things for his eye match DOOR-4463 `:380-382`: canon's "beyond the rules", and `lexicon.ts` mapping the word to null.
- "Landed as pull request 194":
  - `gh pr view 194` shows MERGED 2026-09-24T07:41:14Z (13:11 IST) from head `claude/land-u11f-2026-09-24`, titled "…a confession reopens it…";
  - its merge commit `dbfe2e90` is an ancestor of main.
- The clock is right: 72 h from 2026-09-25 09:00 IST ends 2026-09-28 09:00 IST.

**The misstatement.** `:330-332` reads: "the smaller alternative the door names: the confession rides the mint's own `impact.assessed` with no new seal, and the completed track stays complete."
- The door's alternative (DOOR-4463 `:71`) is "The edge could ride that seal". The edge still reopens the track; only the sealed word changes.
- "the completed track stays complete" appears in no line of the door's report. It describes the state door 4450 drove as broken. See A1.

**Docket correction line.** `DOCKET-2026-09-24.md:67`, "(13:40 IST) Correction: …", says:
- that this branch's copy was created today in error (its base lacked the file) and numbered the reopen edge "PR-1";
- that on main the entry is **PR-10**;
- that every mention of "PR-1" in today's docket, commit bodies and pull-request bodies means PR-10 of the ledger.

The docket says what the brief requires.

## 7 · Commit = PR: PASS

- I compared the commit body (after the subject, without Co-Authored-By and Claude-Session) with `gh pr view 197 --json body` (without the review line and the attribution footer). `diff` returned rc 0.
- The paragraph and the Landing-Basis line are byte-identical by `cmp`. The PR title is byte-identical to the commit subject by `cmp`.
- The review line reads: "**Review (ruling 89):** the records door, worker 4473 (Opus 5.5), reviews this range; its report is transcribed into the next records landing. The CI door reviews here."
- **The declared basis.** It cites `c96283f3`. That commit exists and is an ancestor of main, and main's `RULINGS_2026-09-24.md` is byte-equal to its copy there.

## BLOCKING findings

**None.**

## Advisory

1. **A1: cure before the 2026-09-25 09:00 IST digest.** PR-10's reversal-cost field (`PRESUMED_RULINGS.md:330-332`) misstates door 4463's smaller alternative.
   - The door's alternative keeps the reopen edge and changes only the word sealed: ride the mint's `impact.assessed` instead of sealing `impact.expanded` (DOOR-4463 `:71`, `:381`, `:394`).
   - "and the completed track stays complete" is the I1-broken state door 4450 drove. With the completed-track refusal in place, S4a shows the confession would simply be refused.
   - This field is what he reads to decide an overturn inside the 72-hour window.
   - **Cure:** a dated note under PR-10 (the ledger is append-only) in the door's own words.
2. **A2: for the orchestrator to reconcile.** PR-10 (`:315`) says "Under SR-7 (ruling 88) the hand presumed", but its own fields show SR-7's conditions were not met (main's `RULINGS_2026-09-24.md:976-981`; the READ WITH note that apply_drafts.py drafts says the same).
   - **The clock.** The edge landed in #194 at 13:11 IST on 09-24, before the digest that starts SR-7's 72-hour clock (09-25 09:00 IST, by PR-10's own "How to undo it").
   - **The revert test.** Its reversal is "NOT a bare revert", while SR-7 applies "only where a revert restores the prior state".
   - **Possible citation.** Ruling 33's never-block authority (a written assumption, Set-Two-line test) may be the honest one. Either way, the digest should say plainly that the edge was acted on before the clock and that reversing it means a replacement, not a revert.
   - **A stale comment.** Main's `packages/spine/statespec/model.py:506` still says "reversal is a revert of U11f", which contradicts DOOR-4463 A3. That goes to the next unit that touches model.py.
3. **A3: the commit and PR body are inaccurate in two places.**
   - "PREPARER-REPORT-4441.md transcribed": that file is not in the range. Its blob `9da1ba87` is already on main and identical.
   - "DOCKET_2026-09-24.md" should be `DOCKET-2026-09-24.md`.
4. **A4: six time labels ran ahead of the clock and are still uncorrected.** The first commit on `claude/checkpoint-continuation-20260923` governs, as the door note's own rule says:

   | Label | Location | Actual time |
   |---|---|---|
   | "09:35 IST" (door-notes heading) | `RULINGS:1386` | `a7ad7b5c` 09:31:18 |
   | "09:5x" | `NEXT_FREE:32` | `b7b5449b` 09:48:59 |
   | "10:2x" | `NEXT_FREE:36` | `d60d8869` 10:18:10 |
   | "10:4x" | `NEXT_FREE:38` | `26e37962` 10:25:51 |
   | "~10:05" | `DOCKET:18` | `c7d6ea4c` 10:00:58 |
   | "184 merged 10:16" | `DOCKET:24` | gh mergedAt 04:45:05Z = 10:15:05 IST |

   - The NEXT_FREE correction at `:48` covers only 10:5x, 11:0x, 11:2x and 11:3x.
   - Door note 2's own facts hold: batch 10 was recorded at 05:02:41 IST (`de898e9a`) and the relayed section at 05:35:42 IST (`7ac47b38`).
   - The labels for 185–196 all match gh to the minute.
   - **Cure:** one dated correction in the next records landing.
5. **A5: entries 95–97 abbreviate the rulings.** None of these changes a ruling's meaning, but the brief's standard is the rulings' own words.
   - 95 drops "where later rulings bear on it".
   - 97 drops "and to no other" and "Twilio and every other wire stay closed".
   - 96 drops "before any real use".
   - He edits every line before committing (the script's docstring), but future hands read the enacted words.
6. **A6: vault-mirror.py's "ATOMIC" means checks-first, not crash-safe.**
   - The three `write_bytes` calls run in sequence, and each truncates then writes; there is no temp-file-and-rename. A failure between or during them leaves a partial `1_Truth/`, which the vault's auto-sync (by its own warning) could publish.
   - The auto-publish warning is only in the docstring. Nothing prints it before writing.
   - If verify-pins.sh FAILS after the writes, the script prints the failure but does not revert.
   - **Options:** print the warning and require an explicit write flag, or at least add a `ponytail:` line that names the ceiling. It is his tool.
7. **A7: no preparer dry run is on record for the landed script bytes.**
   - Both scripts last changed at `a7ad7b5c` (09:31:18 IST), after 4441's report was transcribed (`be7d1ae8`, 08:57:37 IST). The "dry-run green by 4433/4440/4441" therefore describes the earlier bytes.
   - My overlay re-ran apply_drafts.py alone.
   - vault-mirror.py's rewrite has no run at all. A preparer could dry-run it against a synthetic git repo passed as `--vault=…` (never the default path), and a platform stand-in whose pin differs from `OLD_VISION`.
8. **A8:** PR-10 lacks the `---` separator that stands before every other entry (PR-2 to PR-9). Cosmetic.
9. **A9: for information.** `DOCKET:40` has the ⚑ glyph in prose ("a docstring line carrying ⚑"). A byte scanner for marks will count that line as marked. That is harmless while the docket stays append-only.

## Could not verify

- **vault-mirror.py** was not run, per the wall. I judged it by reading only. Whether its two anchors stand exactly once in the vault's files cannot be known without the vault, which I never read.
- **apply_drafts.py** ran alone at the landing tip. I did not run act 10's `apply_section22.py` before it or `reseat_pins.py` after it. That the whole sequence is green rests on the preparers' earlier runs and on anchors this diff does not change.
- **PR-10's "U11e's terminal organ would have sealed proof over a protection falsely complete"** is an inference about a unit that is not on main.
- **Other docket entries** were not traced to their reports. I checked only the 4450 and 4463 facts, plus the landing times for 184–196 against gh.
- **CI:** at my read, shard 6 and the CI door were IN_PROGRESS. Shards 1–5, the deterministic checker and vitest were at SUCCESS.
- **Walls, not opened:**
  - `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`, and the vault. By name, the last three do not exist on main's tree (`git ls-tree -r --name-only origin/main | grep -cE 'DOSSIER|^crucible/ANSWERS|(^|/)\.env'` returned `0`).
  - The one tree-wide search, a count-only `git grep -l` for the mark glyphs, excluded `sheets/`, `founder-lane/` and `sealed-lane/` by pathspec and printed only a count.
- **Not run:** the full oracle, `land.sh`, `boot.sh`, `test_fictional_register.py`, `vault-mirror.py`.

## Cost

- **Agents:** one, this door (Opus 5.5). No sub-agents.
- **Worktrees:** two scratch worktrees (the review and the apply_drafts overlay), both removed.
- **Network:** `git fetch origin` and `gh pr view` only (194, 197, and 184–196 for the times).
- **Tokens:** about 0.23 M by the harness counter.

SAFE
