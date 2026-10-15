*Saved verbatim by the orchestrating hand from records door 5135's SubagentHandback message (the records door on PR #333, STAGING-1, head 2bf521dfe on base 4de20a160: REFUSED; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:18 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's classification: a judged refusal on a landing text, the banner, after the gate ran GREEN and CI's eleven runs passed; it binds under ruling 28; STAGING-1's second counted refusal under ruling 237 (door 5121's round 1 the first), so a fresh banner door reads the re-cut package; #333 is closed, and the banner is re-cut, re-doored, re-windowed and re-gated as a new PR; this report is carried as history.*

# DOOR 5135: records door on PR #333 (STAGING-1), head `2bf521dfecf4d1e4f187ef22de1a768681ff6421`, base main `4de20a160`

I am Claude Opus 5.5, worker 5135. I built none of what I judged. Report-only. I wrote nothing in `<H>` or `<C>`, fetched nothing, made no `gh` write and ran no container or test module. In this report `<S>` is the session scratchpad, `<C>` is `<S>/5100/land/clone`, `<L>` is `<S>/5100/land` and `<H>` is the hand's worktree.

## STATE
- **Clock (IST, `date`):** opened Wed 2026-10-14 10:47:27, closed 11:14:59.
- **`<C>`** at open and at close:
  - HEAD `2bf521dfecf4d1e4f187ef22de1a768681ff6421` on `land-every-staged-event-is-kept-by-the-schema-for-every-writ`;
  - one parent, `4de20a160e7c8b539023449d7568df9c8066b5ba`;
  - tree `4e238d7aba720ea4a2ececea801daa1334dd8717`;
  - porcelain with `--untracked-files=all` is `0`.
- **`<H>`:** the hand moved its HEAD during my run to `63ec99313` ("records: the CI door's APPROVE review of PR 333 saved verbatim"). Its dirty paths are the hand's own: the cost ledger and two new reports.
- **The package, by `shasum -a 256`:**
  - window `6f609f8b33b35db5…`; resolver `a304b044a5b7cf35…`;
  - banner `04b029f8…`; entry `b28ef226…`; message template `55dfeac3…`;
  - doors README `36745fab…`; makers README `d7db3321…`.
  - Each equals its pin in the window (:44-49) and its row in `SUMS-staging1.txt`.
  - The filled message is `3dc9457b91aa7b39…`.
- **The window's real run:** `realrun/window-real-4de20a160.txt` has 41 lines (`wc -l`) and ends "window exit 0". It prints "staged: 25 paths = 14 branch-side + 11 carried records", "fix_plan: +55 -0   log: +6 -0" and "residue: 27 lines …".
- **The capture** (`land-capture-staging1.txt`):
  - one `== RESULT: GREEN ✅ ==` (:618) and `BINDING HOLDS` twice (:34, :619);
  - "index tree 4e238d7aba720ea4a2ececea801daa1334dd8717" (:38), which equals `HEAD^{tree}`;
  - pr `…/pull/333` (:644) and "This gate ran Python 3.14.3" (:647);
  - gate from 10:21:25 to 10:46:00 IST, "gate exit 0".

## The ten items

**1. The commit's content.**
- `git -C <C> show --stat HEAD` gives "27 files changed, 2875 insertions(+), 22 deletions(-)".
- `diff --name-status`: 13 A and 14 M.
- The paths are:
  - the 14 branch-side paths;
  - 6 under `evidence/doors/staging-1-2026-10-13/` (the a-r4, a-r5, b-r4, b-r5 and banner-r3 reports, and README.md);
  - 5 under `evidence/makers/staging-1-2026-10-13/` (INV-STAGING-1-5099, maker rounds 5, 6 and 7, and README.md);
  - `fix_plan.md` at 55/0 and `session/HANDOFF_LOG.md` at 6/0.
- A `grep -E -c` over the 27 names for walled prefixes, `DOSSIER`, `.env`, `evidence/captures/`, the 12 `SEALED` entries of `tools/session.py:108-121`, `1_Vision.md` and `CAMPAIGN_CONTRACT.md` returns `0`.
- The `fix_plan.md` insertion sits at :19-72 plus a blank at :73. It is directly under the `## Now (top unchecked item = next pass's work)` anchor and above AC-10's banner (:74).

**2. The doored files are the doored bytes.**
- **Tip blobs.** `rev-parse HEAD:<p>` equals `fcffe8192:<p>` for 10 files: 0131, test_api, test_console, test_console_quarantine, test_criteria_expand, test_damper, test_drain_worker, test_human_act_actor, test_schema_immutability and test_staging_kept. Their tip sha256/16 values match SUMS. The other 4 differ by design.
- **`db/apply_harness.py`.** My `-U0` comparison prints `71 71 True 0`: the change over main equals the branch's change over `a2eed0dfb` line for line, with no removed line. "main moved apply_harness since a2eed0dfb: True".
- **The register.** "base prefix of both: True True; main's prefix of merged: True; tail == branch entry: True 255149 38050 162". The tail opens with `\n## 32 (provisional) · 2026-10-12 — every staged event is kept…`, so main's whole register, then a blank line, then the entry.
- **test_migrations.py.** The added lines are the same at the landing and on the branch. The only removed line is main's `for s in stripped), 110,`, where the branch removed `106,`. There is one assertion literal, `['112']`.
- **The anchor.** Measured with HEAD's own `sqltext.strip_comments`, read from a `git show` copy with bytecode off:
  - `HEAD 131 1 131 True ALWAYS 112`;
  - `HEAD^ 130 … ALWAYS 110`;
  - `0131 ALWAYS: 2`.
- **`ALLOWED_WEAKENINGS`:** 66 keys, no duplicate, and 0129, 0130 and 0131 once each; `"0131": []`.
- **The map.** I did not run archmap (see Could not verify). The landed map diff moves 165 → 166 files, adds the `test_staging_kept.py` row, moves 130 → 131 migrations, adds the 0131 row `0 | 2 | 0 | 0 | 0` and moves the CREATE TRIGGER total 95 → 97.
- **The migration.** It is at 0131, with the re-key note in its header (:6-20). Its blob equals the tip's, sha256 `c429cad1bbebb4e9…`. The SQL from `BEGIN;` has sha256/16 `4858948a76d71367` at both `593176d83` and HEAD (and `76b4395c603ebc27` at `bbdc90fe2`).
- **The 9 carried reports.** `git show HEAD:<p> | cmp -s - <H>/exchange/session-2026-10-11-claude/<name>` gives `cmp=0` for all nine, sha256/16 as follows:

| report | sha256/16 |
|---|---|
| a-r4 | `7de934a8bea0dc25` |
| a-r5 | `861e6b3c995f8e73` |
| b-r4 | `73d4bbe4fa85dceb` |
| b-r5 | `15d43d572264e779` |
| banner-r3 | `644a0b62f1a8357a` (last line `SAFE`) |
| INV | `9ecbe0f0514b1501` |
| maker r5 | `9f8fd36ee23f9b3b` |
| maker r6 | `115e28311bd3d237` |
| maker r7 | `bf61286957b85bcf` |

- **The two READMEs.** With each fill mapped back to its placeholder (each fill found once), the doors README gives `True 36745fab572ffa98` and the makers README `True d7db33212555db77`.
- **The banner.** It is wrapped as the window wraps it (`textwrap.fill`, width 78, `> ` prefixes, `__BANNER_DOOR__` filled). Inserted text equals the wrapped banner: True. Insertion only: True. My own unwrap equals the banner text: True.
- **The log.** `HEAD log == HEAD^ log + entry: True`, 6 lines.
- **The message.**
  - The raw message (`git cat-file commit HEAD`, header stripped) is `cmp=0` against the filled file (12,338 bytes).
  - `git log -1 --format=%B` adds git's own trailing newline (12,339 bytes); the stored message has no extra byte.
  - Mapped back, the three fills are each found once and the result hashes to `55dfeac33709485f7775136492621b4241308161d4019ec293e55a9f55deda4e`, equal to the template: `True`.

**3. The banner, message and entry, sentence by sentence.** Every claim below was checked against the bytes and holds, except the one in B1.
- **The unit's own words.**
  - Witness docstring :1: "STAGING-1 — EVERY STAGED EVENT IS KEPT, BY THE SCHEMA, FOR EVERY WRITER." Verbatim.
  - 0131 header :1-4: verbatim once unwrapped.
  - `spine.a_staged_event_is_kept()`: only `NOT OLD.folded AND NEW.folded AND (to_jsonb(OLD) - 'folded')::text = (to_jsonb(NEW) - 'folded')::text` returns NEW; everything else is `RAISE … ERRCODE = '23514', CONSTRAINT = TG_NAME`.
  - `staging_rows_are_kept` is BEFORE UPDATE OR DELETE, per row; `staging_never_truncated` is BEFORE TRUNCATE, per statement. Both are `ENABLE ALWAYS`.
  - "42501 … before the triggers" is the docstring's "SQLSTATE 42501, before any trigger".
  - The four ceilings are the header's four `ponytail:` blocks; "a superuser stays outside any schema guard" is header :146-147.
  - Name order: 0127's `eh_staging_guard`, `eh_staging_no_truncate` and `eh_existing_fact_mirror`, and 0130's `resend_seal_immutable` and `resend_seal_no_truncate`, are all on `spine.event_staging` (my regex over HEAD's two files) and all sort before `staging_…`.
  - The apply harness reconciles shas (`db/apply_harness.py:414-422`) and has `probe_0131_staged_event_is_kept` (:297).
- **The net diff.** `git diff --numstat a2eed0dfb fcffe8192` gives "14 files changed, 948 insertions(+), 22 deletions(-)", and all 14 per-file pairs equal the message's. test_criteria_expand's +10 are all `#` lines.
- **Commits.** `git rev-list --count a2eed0dfb..fcffe8192` is `28`. On authorship, see A3.
- **The 82 refusals.** "six tests": 6 `def test_` methods. "82 … the flip test 13 for each role, …" equals door 5102's b-r5 :51-52 ("flip test 13 / 13, rewrite test 16 / 16, 0127 test 8 (spine_app) and 10 (owner), DELETE test 2 + 1, TRUNCATE test 2 + 1"; "total **82**"). 26+32+18+3+3 = 82.
- **The sabotages.** Maker rounds 1, 3 and 4 are recorded in the landed register entry: S1–S6 at :1026, round 3 at :1040 onward, D11 at :1076.
- **"seven owner-run cleanups in six test modules … every assertion identical by syntax tree".** My AST multiset of `assert*` calls is equal for all six modules: test_api 86/86, test_console 171/171, test_console_quarantine 119/119, test_damper 162/162, test_drain_worker 30/30, test_human_act_actor 43/43.
- **Entry 34.**
  - The landed register :1091 reads "main's HARDENER-1 entry is 32, AC-10 takes 33, and STAGING-1 takes 34 … read as 34".
  - Main's register notes AC-10's entry as 33 at :766.
  - The message names the number as the hand's ("The register entry the hand numbers 34 at landing").
  - `<H>`'s `STATE-2026-10-11.md:1729` is batch item 9 ("the landing number is a reading … assigned by the hand in landing order … STAGING-1 34").
  - Main's copy of that file is 427 lines (`wc -l`) and holds no FOLD-ROLE-1 (`grep -c` → 0), so it predates both lines.
  - `<H>`:1332 opens FOLD-ROLE-1 "plus the `synthetic` flip guard", as the message cites.
- **The base sentence:** found once.
- **The anchor sentence:** "112 … main's 110 after AC-10 and 0131's two" holds as measured above.
- **Stranger sources.** `tools/stranger_sources.json` has 14 `files`, and their intersection with the 27 paths is `[]`.
- **HARDENER-1** is #327 (`659efeedd` subject ends `(#327)`).
- **The cited lines**, each opening read with `sed -n` on `4de20a160`:

| cite | opens |
|---|---|
| 10-13 :7 | `**259 — The ten standing authorities, granted.**` |
| 10-13 :13 | `**262 — Item 52, the staging area.**`, carrying "The record's reading stands; STAGING-1 lands" |
| 10-13 :21 | `**265 — Item 42, and the delegation it settles.**` |
| 10-13 :51 | `**276 — Ruling 265's reach.**` (Selected: (2) "A general delegation") |
| 09-12 :262 | `## 13. THE AUTHORITY THAT REPLACES IT` |
| 09-24 :78 | `## 64 · …` |
| 09-24 :989 | `## 89 · …` |
| 09-30 :15 | `## 123 · …` |
| 10-11 :5 | `**Ruling 235 — …` |
| STANDING_AUTHORITY :143 | `**36 · …` |
| STANDING_AUTHORITY :158 | `**38 · …` |

  - The 10-13 file on main hashes to `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b`.
  - The class-7 paraphrase at :7 matches the offered text: "Provisional settings and migration numbers are the hand's, with the contiguity rule and a dated reason".
- **Rule 36.** The basis rests on 262, 265, 276 and 13 only. Ruling 259 is cited in the body for the number, never as basis. Every cited ruling is in a file on main at the base.
- **Ruling 241.** The texts quote only ruling 262's selected option text: "The record's reading stands; STAGING-1 lands" and, in message :17, its third clause (see A7).
- **Door accounts**, each found by `sed -n`/`grep -F`:
  - round 1 at `b394962ed`:
    - 5101 a-5101 :180-182 "**None.**", last line SAFE;
    - 5102 b-5102 :162 opens with the quoted B1 heading verbatim, last line REFUSED.
  - round 2 at `63f3b176b`, both reports' HEAD line: 5102 b-r2 :5 opens "**Verdict: SAFE.** B1 is cured. Nothing is blocking."; 5101 a-r2 :141-143 "**None.**", SAFE.
  - round 3 at `bbdc90fe2`: both "**None.**", SAFE.
  - round 4: a-r4 :139-141 "**None.**", SAFE; b-r4 :5 "**Verdict: SAFE.**", :135-137 "**None.**", :150 "RULING 123: `[]`". Tips `593176d83` and `23b1b72d9`, parents `d7e6c0bd2` and `593176d83` (a-r4 :14, :17).
  - round 5: a-r5 :126-128 "**None.**", SAFE; b-r5 :5 "**Verdict: SAFE.** Round 6 changes words only.", :97-99 "**None.**". Tips `fcffe8192` and `86aa496fb` (b-r5 :9-10).
- **The runs before the gate.** The run lists at message :55-56 match a-r5 :106-121 and b-r5 :86-94 row for row.
- **Advisory accounts.** a-r4 A1–A4, a-r5 A1/A2 and b-r4/b-r5 A1 are at a-r4 :145-154, a-r5 :132-133, b-r4 :141 and b-r5 :103. `b170850df` is maker round 6's commit and `35b4a07cf` is an ancestor of the tip. Door 5075's round-7 A1–A3 are on main at `evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r7-5075.md:101-107`.
- **Carry statements.** No door-round-1–3 report, maker-round-1–4/8/9 report or banner-door round-1/2 report is in the landed tree (`ls-tree -r HEAD | grep STAGING` lists only the 9 carried). The doors README :28 and makers README :25 say so.
- **Cut descriptors.** No text names an earlier cut as the one that lands; on makers README :9, see A6.
- **The one failure:** the banner's account of door 5102's round-1 refusal. See B1.

**4. Accounts of another door's refusal.**
- Door 5102 round 1: the message (:35) copies B1's heading verbatim (b-5102 :162) and says the file is off main (:34). The entry says only "5102 refused door round 1". The banner's account at `fix_plan.md:36-38` is not a copy: see B1.
- Door 5121 round 1 (`DOOR-STAGING1-banner-5121.md`, :24-26 REFUSED on two items): no text quotes its heading or names its refusal. The message (:52) names only that round's A1–A9, which the carried r3 report recounts (:24-31). No refusal is named without a carry or an off-main statement, so there is no rule-38 finding. On the omission, see A1.

**5. The trailers.**
- Message :61-63 are contiguous, with no blank line: `Landing-Basis:`, `Claude-Session: https://claude.ai/code/session_01YU286HZGotaSPXtW4kmAR3`, and `Co-Authored-By: Claude Fable 5.1 <the no-reply address>`.
- `git log -1 --format=%B HEAD | git interpret-trailers --parse` gives those three keys, rc=0.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P <C>/evals/check_landing.py --message <the filled file>` gives `exit=0` and prints "founder 2026-10-13 · ruling 262 (exchange/RULINGS_2026-10-13.md:13 — the record's reading stands; STAGING-1 lands) · landed under his general delegation of 2026-10-13, rulings 265 and 276 (exchange/RU…".

**6. Rule 38.** Every report the basis rests on (doors 5101 and 5102 at `fcffe8192`) is carried. The cited records that are neither carried nor on main:
- door rounds 1–3: the message :34 and doors README :28 say so, and their verdicts are retrievable in the landed register (:1041, :1070-1071, :1093-1094 of entry text);
- maker rounds 1–4: makers README :25 says so, and the sabotages are in the landed register;
- maker rounds 8 and 9: makers README :5 says they changed only the texts and the window, and the carried r3 report verifies them;
- banner door rounds 1 and 2: cited by message :52, and no text says they are off main. Their facts are in the carried r3 report (:14-42). See A1.
- STATE :1332: the message says it is in the hand's checkout and that main's copy predates the line.
- The SUMS file: cited by no landing text.

**7. One PR open; the PR body.**
- `gh pr list --state open --json number,title` gives `[{"number":333,"title":"land: every staged event is kept by the schema, for every writer — STAGING-1 (rulings 262 265 276; 64 89 123 235)"}]`. The title equals the subject.
- `gh pr view 333 --json body` equals the message minus its subject modulo trailing whitespace: 12,223 bytes against 12,221, strip-equal `True`, trailers included.
- `mergeStateStatus` was `BLOCKED` while a shard ran, then `UNSTABLE` at 11:13:55, then `CLEAN` at close.
- Reviews (`gh api …/pulls/333/reviews`): `libration-door[bot] | APPROVED | 2bf521dfe… | 2026-10-14T05:28:54Z`. It is the only review.

**8. The check runs by the raw API.** At 11:14:04 IST all 11 runs read completed and success:
- AI code review (advisory);
- console witnesses (vitest);
- shard 1 of 6 through shard 6 of 6;
- success-condition (the oracle);
- the deterministic checker;
- the door (libration-door).

Count: 11. Shard 1 was `in_progress` from 11:05 until between 11:12:29 and 11:13:41.

**The CI door's review, verbatim (copied lines):**
- header: "**libration-door — records door, exit 0 → APPROVE**";
- meta: "_harness: claude; model served: claude-opus-5-5; effort requested: xhigh; tokens in/out: 136899/84198; notional API cost as the harness reports it: $2.7791439999999996_";
- verdict: "**Blocking grounds driven: none.**";
- its could-not-judge list: "check 2: the digests; check 4: equality with the landing message, and the subject against the PR title; check 6: the capture is NOT AVAILABLE; check 7: the model; check 8: his word, and the oracle. None of these may be read as an approval.";
- last line: "RECORDS SAFE".

It judged and did not refuse. Its G3.1 names the same banner sentence as B1 below: "*Measurement:* this is a paraphrase, not a copy. … *Why I cannot drive it:* the door's own text (`DOOR-STAGING1-b-5102.md`) is neither carried nor on main, so I cannot check whether B1's body carries these words." I can read that text, and it does not carry them (B1).

**9. Fictional data and the guard.** Main's `packages/spine/pii.py`, from a `git show 4de20a160:` copy with bytecode off, over the added lines of all 27 files (2,875 lines):
- the only raw hit is `M-STAGING-1-5100-round7-report.md ['email']`;
- the net with the trailer's one exempt address set aside is `{}`, so 0 non-fictional kinds;
- the message gives raw `['email']`, net `[]`;
- email-shaped strings in the added lines: 7, at `example.edu` 6 and the exempt trailer domain 1;
- literal SSH-remote spellings: `0`.

**10. The clone and the host.**
- `<C>` porcelain with `--untracked-files=all` is `0` at close, HEAD unchanged. `.git/index` is still at 10:45:53; my `git status` calls took and released the index lock (directory mtime 11:09:36).
- Nothing of the hand's was deleted.
- `<S>/5135/` was removed at close (`ls` → "No such file or directory").

## BLOCKING

**B1. The banner retells door 5102's round-1 refusal in the hand's words, with its scope changed, instead of copying it.** At `fix_plan.md:36-38` (banner-staging1.txt) it says: "door 5102's door-round-one sabotage, the whole-row comparison narrowed by one column, stayed green under the first witness, its B1". The door's own text says something else. Its B1 heading reads "a sabotage that narrows the whole-row comparison stays green in every witness" (`<H>/exchange/session-2026-10-11-claude/DOOR-STAGING1-b-5102.md:162`). Its measurement line reads "D1 (the whole-row comparison silently drops one column …): **NOT caught by any of the three witnesses.** See B1." (:90). No line of that report carries "under the first witness"; the door's scope is every witness, all three. This summary of a refusal beside a door's name, with a scope, breaks §4.7(3) ("an account of another door's refusal must be copied from that door's own text") and the hand's rule at `STATE-2026-10-11.md:1830` as the brief binds it ("no count, scope or summary"). The brief names "a retold refusal" as blocking. The message (:35) already copies the heading verbatim and the entry carries no summary, so the cure is confined to the banner. Either quote B1's heading verbatim, or describe the witness's sabotages without attributing them to door 5102's refusal, as message :19 does. Then re-pin, re-door, re-window and re-gate. The orchestrator dispatches that; I commission nothing.

## Advisory

- **A1. Banner door 5121's round-1 refusal goes unnamed, and its rounds 1 and 2 are not declared off main.**
  - Message :52 cites that round's A1–A9 and round 2's A1–A5.
  - Neither report is carried, and no text says either is off main. The message's "door rounds 1 to 3 … files not on main" (:34) sits in the code doors' paragraph.
  - The facts are retrievable from the carried r3 report (:14-42).
  - This is the class of door 5126's A1 on MB-1 (`STATE-2026-10-11.md`, 04:05 entry).
- **A2. The dates.**
  - The banner head and the entry header say 2026-10-13.
  - The commit is `2026-10-14 10:45:53 +0530`, which is 05:15 UTC on the 14th, so no clock makes it the 13th. The CI door's guess of "21:20 UTC on the 13th" does not hold.
  - AC-10 (#332) did the same, and records door 5130 left it as its A7.
- **A3. "28 commits by maker 5100" rests on a report that is not carried.**
  - Ten of the 28 (`2f90f099`…`f4d04d38`, 2026-10-12 13:24–14:08) carry `Co-Authored-By: Claude Fable 5.1` and a different session id. The other 18 carry `Claude Opus 5.5`.
  - Maker round 1's report (`<H>`, not carried) says at :6: "The commit trailers are the hand's attribution, as briefed".
  - This is the class of 5130's A8.
- **A4. "every checker move with its refusal first" (message :19) over-reaches.** Its own list includes "test_criteria_expand.py, comments only", which has no refusal; the register files it under dated corrections. This is the CI door's R6.
- **A5. Makers README :19 calls maker round 6 "(comments only)".** `git diff --stat 593176d83 fcffe8192` shows 4 files, +59 −22:
  - SQL comments;
  - a Python comment;
  - the witness's docstring;
  - 29 appended register lines.

  Door 5102's own words are "Round 6 changes words only".
- **A6. Makers README :9 and :20 call maker round 7's subject "this landing package".** The package that lands is round 9's. :5 and :23 qualify this, so it is not false. The table row read alone invites the 5131/5132 stale-descriptor misreading.
- **A7. Ruling 241, strict reading.**
  - Message :17 quotes the selected option's third clause, the deployment-side closure, which is not the clause this landing rests on. Ruling 241's selected option keeps "the clause they rest on" and withholds "every other span".
  - The brief's standard ("operative clauses") and banner door 5121 (round 1, :167) admit it as ruling 262's operative clause, so I do not refuse on it. His reading would settle it.
- **A8. A direction to a checker inside a carried record.** The carried r3 report's save header (:1) says "the records door reads the carried set at the PR". That is rule 37's class, and the CI door's "Instruction found".
  - I read the carried set on my own mandate.
  - The MAKER_R7 fill is the round-7 report, `bf61286957b85bcf`, whose first line says "maker 5100's round-7 SubagentHandback".
- **A9. Account-name paths in carried records.**
  - 15 lines in four carried records embed the OS account name: INV 7, maker r5 4, r6 2, r7 2.
  - The message, banner, entry, READMEs and door reports have none.
  - This is banner door 5121's round-2 A5, which the message records as "the hand's".
- **A10. The CI door's code-side advisories, copied and not re-judged.** These sit in doored branch files that doors 5101 and 5102 signed.
  - R1: the register's `staging_quarantine` cross-reference.
  - R2: 0131's header cites "entry 32", now one of three `## 32 (provisional)` headings (register :727, :762, :1008), and it is immutable once landed.
  - R3: test_criteria_expand's "migration 0131 (number provisional)".
  - R4: the "Total ALWAYS 95 → 97" label.
  - R5: test_console's comment naming an unbound `ahead`.
- **A11. The diff size does not reproduce.**
  - The brief's "267,435 bytes" against my 278,156 (`git diff HEAD^ HEAD | wc -c`) and 278,022 (`gh pr diff 333`).
  - The door's measure excludes manifest prefixes (`tools/door.py:365-368`).
  - It is under the 800,000 cap either way, and the door read it whole.

## Could not verify

- **archmap.** I did not run `tools/archmap.py --check` (no module runs). I rely on the window's "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" and the gate's `spine-statespec ✓ pass`, which includes `test_archmap`'s `test_the_committed_map_is_the_tree`, on index tree `4e238d7a…` = `HEAD^{tree}`.
- **The code's behaviour,** including the 82 refusals as run. That is door 5102's count; I counted the tests and the assert ASTs only.
- **His word beyond the hand's record.** Ruling 262 is a dated ruling in the rulings file on main at `475970897b525c61…`. I read no GitHub artifact of his account, so under §4.7(8) his word is NOT ESTABLISHED beyond that record.
- **The CI door's model.** Its meta line names `claude-opus-5-5` at effort `xhigh`. Whether that is the most capable model available is not established; `gh variable list` is not among my reads.
- **Whether each door and maker built none of what it judged.** I have only their own words.
- **Hold-close paraphrase inside the 11 carried records,** beyond name and guard scans.
- **Branch commits after the squash merge.** Whether `b170850df` and the other branch commits stay retrievable after a squash merge depends on the branch on GitHub, which I did not read.

**Disclosures.**
- No walled path was opened; I searched named files only.
- zsh slips, each re-run correctly:
  - an `echo ===` printed "(eval):1: == not found";
  - `set -- $pair` did not split, so one cmp loop failed harmlessly and was re-run by basename;
  - two `ugrep` complexity errors, re-run in Python.
- My background poll loop ended at once because `sleep` did not hold; I polled by hand.
- I read the commit's trailer block once in my own tool output and do not reproduce its address here.
- The brief file reads 11,896 bytes (sha256/16 `96ce5a1331926dcc`), not the 11,802 the dispatch said. I read it whole as it stood at 10:47.

REFUSED
