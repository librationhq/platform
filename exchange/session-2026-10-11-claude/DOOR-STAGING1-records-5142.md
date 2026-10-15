*Saved verbatim by the orchestrating hand from records door 5142's SubagentHandback message (the records door on PR #334, STAGING-1's second pull request, head c0029f0de on base 4de20a160: SAFE, BLOCKING none, nine advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:34 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed.*

# RECORDS DOOR 5142 on PR #334 (STAGING-1, second PR): head `c0029f0dee8886b3c069fc8aafe4cef3c86dd47a`, base main `4de20a160`

I am Claude Opus 5.5, worker 5142. I built none of what I judged. This report is report-only. Placeholders: `<S>` is the session scratchpad, `<L>` is `<S>/5100/land`, `<C>` is `<L>/clone3`, `<H>` is the hand's checkout, `X` is `exchange/session-2026-10-11-claude`, and `<HOME>` is the account's home directory.

## STATE

- **Clock** (machine clock, IST, `date`): opened Thu 2026-10-15 16:05:38; closed 16:31:33.
- **`<C>`**:
  - at open: HEAD `c0029f0dee8886b3c069fc8aafe4cef3c86dd47a` on `land-every-staged-event-is-kept-by-the-schema-for-every-writ`, porcelain 0;
  - at close: the same HEAD and branch, porcelain 0. `--ignored` lists 26 entries, which are the gate's. I ran nothing that writes in `<C>`.
- **`<H>`**:
  - at open: HEAD `8a48f7e92`, one modified file (`exchange/digests/cost-ledger-2026-10-11.md`, the hand's);
  - at close: HEAD `53fb793e2`, porcelain 0.
  - The hand's commits in between touched only the cost ledger, two MB-1 records and `STATE-2026-10-11.md` (+3 −0). They touched no carried STAGING-1 record. Line :1332 still passes the window's own test (`grep -c -F 'the hand opens docket item **FOLD-ROLE-1** (ruling 262'` → `1`).
- **Package pins** (`shasum -a 256 | cut -c1-16`; lines; bytes). Every one equals the brief:

| file | sha256/16 | lines | bytes |
|---|---|---|---|
| window | `f4dff8f508dfc632` | 331 | |
| resolver | `a304b044a5b7cf35` | | |
| message | `75a0a79f5ef9a785` | 71 | |
| filled message | `b8e4f8dc2769d498` | 71 | |
| banner | `81ffdcb5b09a49e0` | 1 | 4,715 |
| entry | `68d83fbf3aac6963` | 6 | |
| doors README | `4701685f5d26b17b` | 39 | |
| makers README | `efd577325446bbc0` | 27 | |
| SUMS | `109d37bc8f257f11` | | |
| descriptors | `1b5c07a198400529` | | |

- **Descriptors.** `python3 -I <L>/descriptors_5100.py <L>` → "5 descriptor(s), 0 failing; package round 10", exit 0.
- **The capture.** `land-capture-staging1-r10.txt` (sha16 `97455ebbfe7f9a1d`, unchanged at close) holds:
  - `== RESULT: GREEN ✅ ==`;
  - `BINDING HOLDS` twice (steps 3 and 4b);
  - `-- 4 · verifying · index tree c49ffb7e8a7bbcf7530a8faf207a74e2e9f69968`, which equals `git rev-parse c0029f0de^{tree}`;
  - `pr https://github.com/librationhq/platform/pull/334`;
  - "This gate ran Python 3.14.3".
- **The window's runs.** The real run (`realrun3/window-real-4de20a160.txt`, 15:38:32) shows: "rule 36: 12 cited lines open as cited", "staged: 30 paths = 14 branch-side + 16 carried records", "banner inserted … (67 lines, longest 78)", "fix_plan: +68 -0 log: +6 -0", and "residue: 32 lines". The dry run (`dryrun/hand-dry-4de20a160.txt`) ends "DRY RUN — every refusal passed …".
- **Load readings** before each script run (ruling 284), all below 8: 4.28 (map regeneration), 4.56 (`archmap --check`), 4.67 and 5.21 (`check_landing.py`). I ran no test module.

## The ten items

**1. The commit's content — HOLDS.**
- `git show --stat HEAD` → "32 files changed, 4204 insertions(+), 22 deletions(-)"; `--name-status` gives 18 A and 14 M. The parent is `4de20a160` only.
- The 14 branch-side paths are the map, `db/apply_harness.py`, 0131, the register and ten test modules.
- The 16 carried records:
  - 11 under `evidence/doors/staging-1-2026-10-13/`: a-r4, a-r5, b-r4, b-r5, banner-5121 rounds 1–3, records-5135, CI-333, banner-5140 and README;
  - 5 under `evidence/makers/…`: INV-5099, maker rounds 5, 6 and 7, and README.
- Plus `fix_plan.md` 68 0 and `session/HANDOFF_LOG.md` 6 0 (`git diff --numstat`).
- The fix_plan hunk is `@@ -16,6 +16,74 @@`, directly under `## Now (top unchecked item = next pass's work)` and above AC-10's banner. The log hunk appends at its end.
- Walled paths: 0. Paths under `evidence/captures/`: 0.
- Main's `tools/session.py` SEALED (12 entries, parsed by `ast`) ∩ the commit's 32 paths = `[]`.

**2. The doored files are the doored bytes — HOLDS.**
- **Reproduced in a `--shared` scratch clone of `<C>`:**
  - `merge --no-ff --no-commit fcffe8192` gives rc 1 with exactly the three conflicts. The pinned resolver then printed the window's own lines ("anchor: main's assertion dropped (exactly the one ALWAYS head): … stripped), 110,").
  - `cmp` against HEAD's blob gives EQ for the register, `test_migrations.py` and all 13 branch-side files.
  - `tools/archmap.py` regenerated output equals HEAD's `ARCHITECTURE_MAP.md`. `archmap --check` on HEAD's tree → "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration", rc 0.
- **Direct object checks (`git show`):**
  - 10 files are byte-equal to `fcffe8192`: 0131 and nine tests.
  - `db/apply_harness.py`: the `-U0` change over `4de20a160` equals the branch's change over `a2eed0dfb`. That is 71 `+` lines. My helper first printed 72 because it counted the trailing empty string; the equality held either way.
  - The register: main's 255,149 bytes are a byte-prefix of HEAD's, and the tail equals the branch's entry byte for byte (162 lines).
  - The ALWAYS anchor: exactly one assertion, literal `112`. The tree's own `strip_comments` measures 112 over 131 contiguous migrations (0001–0131): main's 110 plus 0131's 2.
  - 0131's sha256 begins `c429cad1bbebb4e9`. Its SQL from `BEGIN;` hashes to `4858948a76d71367` at `593176d83`, at `fcffe8192` and at HEAD. The re-key note is at :6–20.
- **Carried records:**
  - All 12 fixed rows: sha256 in `<H>` equals the window's pin, and the copy in the commit equals `<H>`.
  - Last lines are SAFE for a-r4, b-r4, a-r5, b-r5, 5121 r2 and 5121 r3. They are REFUSED for 5121 r1 and 5135, and "RECORDS SAFE" for CI-333.
  - `DOOR-STAGING1-banner-5140.md` (`bcf192316a63a203`, 206 lines, SAFE) and `M-STAGING-1-5100-round7-report.md` (`bf61286957b85bcf`) each equal their source.
- **READMEs:** with the fills mapped back, the doors README (`1cdeca7ad053dbf9` in the commit) equals its pin (True), and so does the makers README (`a093435c5fb815fd`, True). Each fill value occurs once.
- **Banner:** `textwrap.fill(width=78, "> ")` of the filled banner equals the 68 inserted lines exactly. Unwrapped, they equal the banner file (67 lines, longest 78).
- **Log:** HEAD's log equals the base's log plus the entry file, byte for byte.
- **Message:** the body of `git cat-file commit HEAD` equals the filled message exactly. With the three fills reverted it hashes to `75a0a79f5ef9a785` (True), and each fill occurs once.

**3. The banner, the message and the entry, sentence by sentence — HOLDS** (the nuances are advisories).
- **The unit's own words.** The witness's line 1 is verbatim. 0131 :1–4 is verbatim with the comment markers joined.
- **The schema.** One function and two `ENABLE ALWAYS` triggers. The only `RETURN NEW` is under the whole-row text equality, and everything else raises 23514 with `CONSTRAINT = TG_NAME`. `staging_rows_are_kept` is BEFORE UPDATE OR DELETE per row; `staging_never_truncated` is BEFORE TRUNCATE per statement.
- **The name order.** Every trigger main creates on `spine.event_staging` sorts before `staging_…`: `eh_staging_guard`, `eh_staging_no_truncate` and `eh_existing_fact_mirror` (0127), and `resend_seal_immutable` and `resend_seal_no_truncate` (0130).
- **The ceilings.** The four ceilings are the header's four `ponytail:` blocks.
- **The net diff.** `git diff --numstat a2eed0dfb fcffe8192` matches every per-file figure of message :5. Shortstat: "14 files changed, 948 insertions(+), 22 deletions(-)".
- **The commits.** `rev-list --count` → 28. `%(trailers:key=Co-Authored-By,valueonly)` → 18 Claude Opus 5.5 and 10 Claude Fable 5.1, one trailer per commit.
- **82 refusals.** `DOOR-STAGING1-b-r5-5102.md:51–52` reads "flip test 13 / 13, rewrite test 16 / 16, 0127 test 8 (spine_app) and 10 (owner), DELETE test 2 + 1, TRUNCATE test 2 + 1" and "total **82**": 26 + 32 + 18 + 3 + 3 = 82. The witness has 6 `def test_`.
- **The cleanups.** The `assert*` AST multisets are equal in all six modules: api 86/86, console 171/171, console_quarantine 119/119, damper 162/162, drain_worker 30/30, human_act_actor 43/43. Removed `event_staging` deletes: 1 + 1 + 2 + 1 + 1 + 1 = 7. `test_criteria_expand.py` has 0 non-comment changed lines.
- **The sabotages.**
  - Maker round 1, S1–S6: `M-STAGING-1-5100-report.md:116–121`.
  - Maker round 3, D1 over each of the 7 non-`folded` columns (the columns from 0002 and 0096), plus D7 and D8: `…round3-report.md:52–60`.
  - Maker round 4, D11: `…round4-report.md:55`.
  - All are recorded in the landed register.
- **Entry 34.** The register holds three `## 32 (provisional)` headings (HEAD :727, :762, :1008). Its own :1091 reads: "The hand assigns it at landing … STAGING-1 takes 34 … '32 (provisional)' is read as 34 from this line on." The message calls the number the hand's (A4).
- **The anchor sentence.** 112 = main's 110 + 0131's 2.
- **The base sentence.** Found once.
- **Stranger sources.** `tools/stranger_sources.json` holds 14 files, and 0 of them are in the commit.
- **Migration numbers.** HARDENER-1 is `659efeedd` "(#327)" with 0129; AC-10 is 0130.
- **The cited lines.** Each opens as cited on main at `4de20a160`:
  - `RULINGS_2026-10-13.md` :7 `**259 — …`, :13 `**262 — Item 52, the staging area.**` (carrying "The record's reading stands; STAGING-1 lands"), :21 `**265 — …` and :51 `**276 — …`. The file is at sha256 `475970897b525c61…`.
  - `RULINGS_2026-09-12.md:262` `## 13. …`.
  - `RULINGS_2026-09-24.md` :78 `## 64 · …` and :989 `## 89 · …`.
  - `RULINGS_2026-09-30.md:15` `## 123 · …`.
  - `RULINGS_2026-10-11.md` :5 `**Ruling 235 — …` and :13 `**Ruling 237 — …`.
  - `STANDING_AUTHORITY.md` :143 `**36 · …` and :158 `**38 · …`.
  - Class 7 of ruling 259 reads "(7) Provisional settings and migration numbers are the hand's, with the contiguity rule and a dated reason".
- **Rule 36.** The basis rests on 262, 265, 276 and 13, and 237 is cited as law. All of them are on main at the base. Every ruling the five texts name (13, 64, 89, 123, 235, 237, 259, 262, 265, 276) is on main.
- **#333.** `gh pr view 333` → `"closedAt":"2026-10-14T05:48:38Z"` (11:18:38 IST), created 05:15:59Z the same day. The closing actor is the PR's author, by the events API. The one review is `libration-door[bot] Bot APPROVED 2026-10-14T05:28:54Z`. Its head `2bf521dfe` carried 11 runs, all `completed | success`. 5135's carried report quotes `== RESULT: GREEN ✅ ==` (:23).
- **Quotations.** I checked every double-quoted span of six characters or more in the five texts against the reports in `<H>`, 0131's header, the witness, the register at HEAD and main's rulings files: "39 quotations, 0 not found".
- **Door accounts.**
  - Round tips are `b394962ed`, `63f3b176b` and `bbdc90fe2`.
  - Every code-door report of rounds 1–5 reads `**None.**` under BLOCKING and ends SAFE, except b-5102 (REFUSED).
  - b-r2 opens "**Verdict: SAFE.** B1 is cured. Nothing is blocking."; b-r5 opens "**Verdict: SAFE.** Round 6 changes words only.".
  - The round-5 run lists at message :63–64 equal a-r5 :106–121 and b-r5 :86–94.
  - Every advisory account at message :53–60 matches the reports' A/R headings: 5101 r4 A1–A4 (A3 "It is true at `35b4a07cf`"; `b170850df` is round 6's commit), 5101 r5 A1/A2, 5102 r4 and r5 A1, 5121 r1 A1–A9, r2 A1–A5, r3 A1/A2, 5135 A1–A11, CI #333 R6–R8.

**4. Accounts of another door's refusal — HOLDS.**
- Each heading is whole, read from its line: b-5102 :162, banner-5121 :269 and :280, records-5135 :191. These are each report's only B headings.
- I scanned the five texts with the headings masked. Beside a door's name, only the heading, the verdict word and the round appear.
- The one label is message :59, "records door 5135's B1 is cured in maker round 10" (5140's A6), which carries no count, scope or summary.
- Save headers:
  - 5121 r1 is in the bare form (`git diff --numstat 08005f169` → `1 1`; it discloses its 11:22 re-cut);
  - r3 gives `1 1` against `fd8354fbf` (its clause directing the records door is removed; disclosed);
  - 5135 has one commit, `3c9d0680a`, and equals it.
  - 5135's header classification carries "on a landing text, the banner" (A5).

**5. The trailers — HOLDS.**
- `git interpret-trailers --parse` over the commit body gives exactly three keys, `Landing-Basis`, `Claude-Session` and `Co-Authored-By`, contiguous and last, rc 0.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P <C>/evals/check_landing.py --message <L>/filled/land-msg-staging1.r10-4de20a160.txt` → prints the basis line, rc 0.
- `--base 4de20a160… --head c0029f0de…` → "sealed set: ✓ none of the 12 sealed paths touched", "append-only: ✓ … fix_plan.md +68 -0 · session/HANDOFF_LOG.md +6 -0", "trailers: ✓", "digests: ✓ 0 claim(s)", "person-data: ✓ clean over 4204 added line(s) in 32 file(s)", and "check_landing: ✓ all five checks clean", rc 0.

**6. Rule 38 — HOLDS** (the texts disclose every off-main record; A6).
- Door rounds 1–3 are in `<H>` only (`git ls-tree -r 4de20a160 | grep -c STAGING` → 0). Message :35 says "files not on main", and doors README :3 and :33 say so too.
- Maker rounds 1–4: makers README :25 says "not carried … in the hand's checkout"; their sabotages are in the landed register.
- Maker rounds 8, 9, 10, 10b and 10c: not carried. Makers README :5 confines the carry to rounds 5–7, and those rounds are attested by the carried banner-door reports (5121 r2 and r3, 5140).
- #333's capture: message :44 and doors README :34 say "not carried", and 5135 quotes its result line.
- STATE :1332: "in the hand's checkout; main's copy of that file predates the line". Main's copy has 427 lines and 0 `FOLD-ROLE-1`.
- The SUMS file is cited by no text.

**7. One PR open; the PR body — HOLDS.**
- `gh pr list --state open` → only `334`.
- The PR title equals the commit subject.
- The body equals the message minus its subject, modulo trailing whitespace (True). Exact equality is False only because the body ends in `\n\n\n`.
- At close: `mergeStateStatus` is `BLOCKED` (a check still running), and `reviews` holds one, `libration-door` `APPROVED` `2026-10-15T10:47:32Z` on `c0029f0de`.

**8. Check runs by the raw API — INCOMPLETE AT CLOSE.**
- At 16:31:22, `gh api …/commits/c0029f0d…/check-runs --paginate` → `total_count` 9:
  - `console witnesses (vitest) | completed | success`;
  - `shard 1 of 6 | in_progress | null`;
  - shards 2–6 each `completed | success`;
  - `the deterministic checker | completed | success`;
  - `the door (libration-door) | completed | success`.
- `success-condition (the oracle)` and `AI code review (advisory)` (both on #333's head) had **not registered**. I polled from 16:10 to 16:31 and waited no longer.
- **Diff size.** `gh pr diff 334 | wc -c` → **415,077**. The hand's 415,275 equals `git diff 4de20a160 c0029f0de | wc -c`. Both are under the 800,000 cap (A8).
- **The CI door's review, verbatim.** Its head is "**libration-door — records door, exit 0 → APPROVE**", with the meta line "_harness: claude; model served: claude-opus-5-5; effort requested: xhigh; …_". Its verdict lines are "**Blocking grounds driven: none.**", then could-not-judge on "check 2: the digests; check 4: equality with the landing message, and the subject against the PR title; check 6: the capture is NOT AVAILABLE; check 7: the model; check 8: his word, and the oracle." and "None of these may be read as an approval.", and last "RECORDS SAFE".
- No judged refusal. The could-not-judge items are recorded as that, never as an approval (ruling 28).

**9. Fictional data and the guard — HOLDS.**
- Main's `packages/spine/pii.py` (`git diff --quiet` shows it unchanged by the commit) was run over every added line (4,204 lines in 32 files):
  - raw `{'email': 1}`, in the round-7 maker report only (the trailer's no-reply address);
  - net `{}` once that address is set aside.
- Email-shaped spans: 6 at `example.edu` and 1 at the exempted no-reply domain.
- Literal SSH-remote spellings: 0.
- **Account-name lines** (counted, never printed, case-insensitive): INV-5099 7, round 5 4, round 6 2, round 7 2, total 15. That is the disclosed class (5135's A9). There are 0 in the five texts and the door reports.
- His glyphs: `-` lines with ⌁ or ⚑: 0 of 22. The two `+` lines are the CI-333 review's own check sentences about them.

**10. The clone and the host — HOLDS.**
- `<C>` porcelain (untracked, not ignored) is 0 at close, and HEAD is unchanged.
- I deleted nothing of the hand's.
- My only writes were under `<S>/5142/`: a `git clone --shared --no-checkout` of `<C>` (which writes nothing in `<C>`) and helper scripts. It was removed at close (`ls` → "No such file or directory").

## The two disclosed matters

**(a) Ruling 241 — judged: no breach established; advisory A1 (not a refusal).**
- **What ruling 241 says.** It reads (`RULINGS_2026-10-11.md:29`): "Only the operative clauses that are a landing's basis (Recommended)" — "The Landing-Basis trailers keep quoting the clause they rest on …; every other span is withheld and cited by reference …".
- **What it was asked about.** Item 14 (`X/FOUNDER-BATCH-2026-10-11.md:159–161`, on main) put to him quotations of his continuation command and "the option texts you selected from answer records that are not on main".
- **Ruling 262's option is already on main whole.** Its selected option is recorded in full at `RULINGS_2026-10-13.md:13`. That file landed after ruling 241, and it is the artifact rule 36 requires.
- **The record's own practice after 241 reads the ruling narrowly.** 0130 on main quotes ruling 131's option label "A human reaches them, under a true word" (:91). That is not AC-10's basis, and it landed under records door 5130.
- **So a breach rests only on the strict general reading,** which the ruling's own question does not compel. That reading is with the founder at the 2026-10-15 digest and unanswered.
- **§4.7(5)** is clean (item 9).
- I do not refuse on it. **The exposure is wider than the brief disclosed, and part of it cannot be re-cut once merged** (A1).

**(b) The dates — judged: advisory A2.**
- The banner head reads "2026-10-14", and so does the entry's heading "## 2026-10-14 — product landing". The commit is `Thu Oct 15 16:04:06 2026 +0530` (10:34 UTC on the 15th), so no clock makes it the 14th.
- I read the date as the package's (re-cut and doored on 2026-10-14). Main's log has dated entries by the work, not the commit, at least three times: AC-10 "2026-10-13" on a commit of 10-14 10:19; `e397136c5` "2026-10-11" committed 10-13; `71fde761e` "2026-10-03" committed 10-05. Records doors 5130 and 5135 left this class advisory.

## BLOCKING

**None.**

## Advisory

- **A1. Ruling 241: the exposure is wider than the brief named, and two of the files cannot be re-cut once merged.**
  - Ruling 262's selected option is quoted beyond its basis clause in four places:
    - **register HEAD :1044** quotes the whole option: the label "Confirm, land the guard, commit shape b wide (Recommended)" and its full text, including "the fold's own role, the chain closed to the app role, and the owner's DISABLE TRIGGER refused become a committed hardening before the first real campus, built when your deployment hand is available". It was written in maker round 3 (`63f3b176b`, 2026-10-13 07:27). Neither the brief, the hand's STATE :1939 reading nor door 5140's A9 names it;
    - **0131 :97–99** quotes the label "Confirm, land the guard, commit shape b wide" (also not named);
    - **0131 :133–134** quotes "a committed hardening before the first real campus, built when your deployment hand is available";
    - **0131 :143** quotes "the owner's DISABLE TRIGGER refused".
  - The banner and the entry carry the unquoted parenthetical.
  - The message's quote of the same clause was stripped on 5135's A7, so the package now applies two standards to one span.
  - STATE :1939 says "his reversal at any digest re-cuts the texts". That holds for the banner, the entry and the message only. After the merge the register is append-only and 0131 is immutable, so a strict answer from him could be met only by a dated correction, and the spans stay in history. That is a fork for him; whether to merge before his answer is the hand's call.
- **A2. The dates (disclosed matter b).** The banner head and the log heading read 2026-10-14, and the commit is 2026-10-15. This is door 5140's A13 class. Filling the date at the window's run would retire it.
- **A3. Message :19, "every checker move with its refusal first", and the empty `"0131": []` allowance.**
  - Its first clause holds on the register's grouping (one `test_migrations` move, refusal "108 != 106" first).
  - Message :60 calls the CI door's R6 "taken" but answers only that clause, not "The empty allowance has no refusal of its own; it shares the anchor commit's." (door 5140's A7; #334 CI R1).
- **A4. The banner and the entry state "entry 34" without naming it the hand's reading.**
  - The message and the register's own :1091 do name it ("The hand assigns it at landing").
  - The scheme is the hand's batch item 9 (STATE :1729, "He confirms the scheme or rules another"), and I found no ruling on it on main.
- **A5. 5135's save header** classifies "a judged refusal on a landing text, the banner".
  - It names the refused text, which matches 5135's own B1 heading and its "the cure is confined to the banner". It summarises no grounds, so I read it within the STATE :1912 bare form ("the door, the round, the verdict word and, if the hand classes it, the class").
  - The CI door's #334 R11 calls it "a scope in the hand's words".
  - Its other clauses are true: GREEN, and "CI's eleven runs passed" (11 of 11 `success`).
- **A6. Rule 38: the texts quote reports that are neither carried nor on main.**
  - Door 5102's round-2 verdict "**Verdict: SAFE.** B1 is cured. Nothing is blocking." (b-r2-5102) and the round-1 to round-3 accounts are disclosed as in `<H>`. The landing's basis rests only on the carried round-5 reports.
  - 0131's header and the register cite item 52 of `FOUNDER-BATCH-2026-10-11.md`. Main's copy lacks item 52, and it waits on "the next records landing", a future act (#333 CI R7, #334 CI R10).
- **A7. Branch-side register sentences, copied, not re-judged** (#334 CI R4–R9; message :59 leaves the class "as named"):
  - "Each of these is a `ponytail:` line in 0131's header" is false at this tree (R4);
  - "1226 = 1226 bytes" counts characters (R5);
  - 0131 :19 cites "entry 32" (R6);
  - test_criteria_expand says "(number provisional)" (R7);
  - test_console names `ahead` (R8);
  - "Total ALWAYS 95 → 97" (R9).
- **A8. The diff-size figure depends on the tool.** `gh pr diff` gives 415,077 bytes and `git diff` gives 415,275: gh abbreviates the index lines. Both are under 800,000.
- **A9. The probes' parentage rests on the carried reports.** `d7e6c0bd2`, `23b1b72d9` and `86aa496fb` are in neither `<H>`'s nor `<C>`'s store. The parentage the doors README states at :17 and :31 (AC-10's probe = main `659efeedd` + `77b93485c`; parents `d7e6c0bd2`+`593176d83` and `d7e6c0bd2`+`fcffe8192`) is as b-r4 :3 and b-r5 :3 state it.

## Could not verify

- **CI's oracle.** `success-condition (the oracle)` and `AI code review (advisory)` had not registered at 16:31:22, and shard 1 of 6 was `in_progress`. So ruling 13's first condition "in CI" is not established by me. §4.5 and §4.6(2) are to be re-read at the merge.
- **His word beyond the hand's record.** Rulings 262, 265 and 276 are in the rulings file on main at `475970897b525c61…`. I read no GitHub artifact of his account, so under §4.7(8) it is NOT ESTABLISHED beyond that record.
- **The code's behaviour** (the 82 refusals, the sabotages, the cleanups as run). That rests on doors 5101 and 5102 and the makers' tables. I counted tests, ASTs and removed lines only.
- **The CI door's model.** Its meta line reads `claude-opus-5-5`, `xhigh`. Whether that is the most capable model available is not established; `gh variable list` was not among my reads.
- **Whether each door and maker built none of what it judged.** I have only their own words.
- **Hold-close paraphrase inside the 16 carried records,** beyond the name and guard scans.
- **The probes' parentage** (A9).

**Disclosures.**
- I opened no walled path, and every search was over named files or git objects.
- One read-only chain began with `cd <L>`, the ledger's class. It used absolute paths and wrote nothing.
- `archmap --check` ran in a subshell `cd` into my scratch clone.
- One zsh `echo =====` failed (`==== not found`).
- `git interpret-trailers --parse` ran with `<H>` as its working directory. It parses stdin only.
- My tool output showed the trailer's no-reply address, the PR author's login and account-name paths. None is reproduced here.
- I ran main's `pii.py` and `sqltext.py`, `check_landing.py`, the pinned resolver, `tools/archmap.py` (in my scratch clone) and `descriptors_5100.py`. I ran no test module.

SAFE
