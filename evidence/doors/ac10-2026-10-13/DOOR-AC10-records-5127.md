*Saved verbatim by the orchestrating hand from door 5127's SubagentHandback message (the records door on PR #331, AC-10's eighth cut landed as 9e5482f0: REFUSED on one false sentence in a carried README — its B1; the CI door refused on the same sentence; everything else holds; seven advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 08:04 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's classification: a fact in a landed record, found by a fresh door — ruling 237's second counted refusal of AC-10's texts (door 5120's round 1 the first; its round 3 classed ruling 259 class 1 at 04:56); the cure is a ninth cut read by a fresh banner door, whose sign lands it and whose refusal pages the founder.*

# DOOR 5127: records door on PR #331 (AC-10), head 9e5482f0512676bfd35d00d8d2f0b510792a6b5e

**Verdict: REFUSED.** I refuse on one false sentence in a carried README. Everything else holds. The CI door refused on the same sentence, and under ruling 28 that refusal blocks the merge whatever this report says.

Report-only, worker 5127. I wrote nothing in H or in the clone. My scratch was `<S>/5127/`, and I deleted it at close.

Path shorthand:
- `<H>` is the hand's worktree.
- `<S>` is the session scratchpad.
- `<C>` is `<S>/5021/land/clone`.
- `<F>` is `<H>/exchange/session-2026-10-11-claude/floors`.

Where a pasted output carried the trailer's no-reply address or an account-name path, I replaced it with a placeholder in angle brackets.

## STATE

- **Clock** (`TZ=Asia/Kolkata date`): open `Wed Oct 14 05:45:26 IST 2026`, close `Wed Oct 14 06:10:40 IST 2026`.
- **The clone `<C>`:**
  - HEAD `9e5482f0512676bfd35d00d8d2f0b510792a6b5e`, one parent, `89416c7b76aaa5b87ef0dcd0c530a72fb64d5cee`.
  - `git status --porcelain --untracked-files=all | wc -l` gives `0` at open and at close.
  - No `__pycache__` newer than the brief. Every Python run used `-B` and `PYTHONDONTWRITEBYTECODE=1`.
- **H:**
  - At open: HEAD `28f4a4f8f`, porcelain 0.
  - At close: HEAD `3d0f66084`, porcelain 0. These are the hand's commits during my run, not mine.
- **The gate capture** `<S>/5021/land/land-capture-ac10.txt` (690 lines):
  - one `== RESULT` line, `== RESULT: GREEN ✅ ==` at :637;
  - `BINDING HOLDS` at :53 and at :638;
  - `index tree c2c3bd5930914b4cab07ad9bfc6930afd53e8c43` at :57. `git -C <C> rev-parse 'HEAD^{tree}'` gives the same tree;
  - commit `9e5482f0` at :640, `pr https://github.com/librationhq/platform/pull/331` at :677;
  - "This gate ran Python 3.14.3" at :680, and `gate exit 0` at :690.
- **The window's real run** (`realrun14/window-real-89416c7b7.txt`): 62 lines, ending `window exit 0`. The window started 05:18:00; the gate ran 05:18:41–05:42:28.
- **The brief** was 11,030 bytes when I read it (mtime 05:45), not the 10,940 the dispatch states. I followed the text I read.

## 1. The commit's content: holds

- `git -C <C> show --stat=200 HEAD` gives `46 files changed, 6699 insertions(+), 43 deletions(-)`.
- `git diff --name-status --no-renames HEAD^ HEAD | awk '{print $1}' | sort | uniq -c` gives `27 A` and `19 M`.
- **The 46 paths:**
  - 19 branch-side, from `git diff --name-status --no-renames a2eed0dfb dd03c699c`: 2 added (0130 and `test_ac10_crash_replay.py`) and 17 modified;
  - 25 carried records: 16 door reports plus a README, and 7 maker reports plus a README;
  - `fix_plan.md` and `session/HANDOFF_LOG.md`.
  - 19 + 25 + 2 = 46.
- **The two edits:** `git diff --numstat HEAD^ HEAD -- fix_plan.md session/HANDOFF_LOG.md` gives `88 0 fix_plan.md` and `6 0 session/HANDOFF_LOG.md`.
  - fix_plan has one hunk, `@@ -17,4 +17,92 @@`. It sits directly under `## Now (top unchecked item = next pass's work)` and its blank line, and above `> **⟢ 2026-10-13 · THE RULINGS OF 2026-10-13 JOIN MAIN (RULINGS-1).**`.
  - The base's prefix and suffix are kept byte for byte. My script printed `prefix kept: True suffix kept: True inserted lines: 88`.
  - The log hunk is `@@ -1627 +1627,7 @@`, an append after the base's last line (1627 lines become 1633).
- **Walled and capture paths:** `git diff --name-only --no-renames HEAD^ HEAD | grep -E '^(sheets/|exchange/founder-lane/|exchange/sealed-lane/|evidence/captures/)|DOSSIER|crucible/ANSWERS|(^|/)\.env' | wc -l` gives `0`.
- **Sealed files:** none of the 46 is in `SEALED` (`<C>/tools/session.py:108-121`), and none is `1_Vision.md` or `CAMPAIGN_CONTRACT.md`.
- **His marks:** `git diff HEAD^ HEAD | grep '^-' | grep -v '^---' | grep -c '⌁\|⚑'` gives `0`.
- **GitHub matches the clone:**
  - `gh pr diff 331 --name-only`, sorted, equals the commit's names (`diff` exit 0).
  - The `^[+-]` lines of `gh pr diff 331` and of `git diff HEAD^ HEAD` hash the same: `eb19c044942c64b8` both.

## 2. The doored files are the doored bytes: holds

My script (run with `python3 -I -B`) printed:

```
branch-side: 19
EQ e2134914e01f e2134914e01f db/apply_harness.py
… 16 rows, every one EQ (HEAD:<p> blob == dd03c699c:<p> blob)
tip-blob equal: 16
register: HEAD^ prefix of HEAD: True | tail == branch entry: True | tail lines: 246 bytes: 58751 | HEAD^ bytes: 196398
ALWAYS anchor literals: ['110']
migrations: 130 contiguous: True last: db/migrations/0130_an_ambiguous_send_reconciles_or_resends.sql
measured ALWAYS over 0001-0130: 110
carried files: 25
… 25 rows, every one EQ against <F>/<name>, the READMEs against <S>/5021/land/README-{doors,makers}-ac10.md
carried equal to source: 25
banner file sha256: c2446d69949f1187ae92e02ccec94a676f5f52923d860a35ef49269ddd58cc9b
inserted == wrap(banner with fill): True
log: prefix kept: True appended == entry file: True appended newlines: 6
entry sha256: 5f61cd93547261f095bb0dc54b3cadfeeb11f68ea469c97f8d48cf55c10bc5c7
filled sha256: e7bc29436ce60c8bab1bff0593db7c10c949d81bd30549b7d4b5cd19123eb1b7
commit body == filled: False | == filled.rstrip+\n: True | len commit 16430 filled 16429
base sentence count: 1
restored sha256: bddb4bf9fab67217f4eb12a4197a28a61eda2ef999eab14569a5ef34ddce8638 == PIN_MSG: True
placeholders in filled: [] | __BANNER_DOOR__ in raw message: False
```

The wrap was applied as the window applies it: `textwrap.fill` at 78 with `> ` prefixes and `__BANNER_DOOR__` filled with `floors/DOOR-AC10-banner-r4-5120.md`.

- **The map.** `python3 -I -B <C>/tools/archmap.py --check` gives `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
  - I ran `git merge-file` on the map in my scratch (base `a2eed0dfb`, ours `HEAD^`, theirs `dd03c699c`).
  - Its result differs from HEAD's map in three places only. The conflict hunk is resolved to both migration rows plus the unit's Total, `| **65** | **95** | **234** | **64** | **52** |`.
  - The other two are `990c990` (164 → 165 files, 155 → 156) and `1162c1162` (129 → 130 migrations). Those are the "two count lines" the regeneration moved.
- **`test_migrations.py`.**
  - Against HEAD^, the only removed line is `                for s in stripped), 107,`. Against the tip, nothing is removed (`31 0`).
  - Main measures 107 over 0001–0129, and 0130 adds 3.
  - The tip's literal is already 110, while the branch's own corpus measures 106 + 3 = 109. That is the "fails alone by construction" that door 5075 measured: `DOOR-AC10-b-r6-5075.md:71`, "`AssertionError: 109 != 110`".
- **The message.**
  - The message part of `git cat-file commit HEAD` is 16,429 bytes and byte-equal to `dryrun14/land-msg-ac10.filled-89416c7b7.txt` (sha256 `e7bc29436ce60c8b…`).
  - `git log -1 --format=%B` adds one trailing newline, making 16,430 bytes.
  - With "This landing's base is main at 89416c7b7." mapped back to its placeholder, the message hashes to `PIN_MSG`, which is also the sha of `land-msg-ac10.txt`.
- **The brief is wrong about one placeholder.** `__BANNER_DOOR__` is a placeholder of the banner, not of the message. The raw message carries only `__BASE_SHA__`, and the filled message does not contain the banner door's path; the banner does.

## 3. The three texts against the bytes: holds (advisories A1–A4)

**Quotations.** My script checked every quotation in the three texts against the carried reports, door 5120's four reports in `<F>`, the witness, 0130 and `MERGED_FLOORS_PROPOSAL.md`. Every substantive quotation was found. The three "MISS" rows were my regex pairing the text between two quotations, not quotations.

**The unit in its own words.**
- The witness's docstring opens with the quoted sentence (`test_ac10_crash_replay.py:1-2`). It has `SEED = 20261011` (:146), `TRIALS` defaulting to 100 (:150), 17 `def test_` methods, and "SEALED — PENDING" (:13).
- 0130's first line is `-- 0130 — AN AMBIGUOUS SEND RECONCILES OR RESENDS ONCE (AC-10; §5.6/B-14).`
- Its header names, as the texts say:
  - what the schema holds and what the code holds;
  - the ceilings, including "the table owner or a superuser" in its round-4 correction;
  - `resend_seal_immutable`, and the guards `delivery_resend_is_live` and `delivery_resend_is_once` (23514).
- `BEGIN;` is at :174. From that line to the end the file is byte-equal at `77b93485c` and `dd03c699c` (sha256 `8403fc29…` both).
- **`send.py`:**
  - `SEND_UNKNOWN_SECONDS = 60` (:1819), the 15-minute `RECONCILIATION_WINDOW`, and `RESENDS_ON_AMBIGUITY = 1` (:1841);
  - `reconcile_ambiguous` catches `(CheckViolation, RaiseException)`. It counts `refused` at `_LOG.warning` when the constraint name is in `_RESEND_GUARDS`, and `refused_other` at `_LOG.error` otherwise;
  - the two `ponytail:` notes, `FOR SHARE` (:2023), and the compare-and-swap `AND attempt_count = %s AND updated_at = %s` (:2032).
- **Elsewhere in the code:**
  - `worker._dispatch` calls `mark_ambiguous(..., older_than_seconds=SEND_UNKNOWN_SECONDS)` (:911) and `reconcile_ambiguous` (:920);
  - PS-104 and PS-105 are rows in `PROVISIONAL_SETTINGS.md`, each "ratified? no";
  - `restore_reach._EXHAUSTED` leads to `outcome_unknown`; `lexicon.ts:427` holds `'reason:outcome_unknown': null`, and DESIGN.md's A35 row names it;
  - `test_workorder.py::test_ONE_HUNDRED_concurrent_creates_yield_EXACTLY_ONE_row` already exists at `a2eed0dfb`;
  - `MERGED_FLOORS_PROPOSAL.md:62` carries both quoted floor phrases.

**The net diff.**
- `git diff --numstat a2eed0dfb dd03c699c` matches every per-file pair in the message:

  | file | + / − |
  |---|---|
  | 0130 migration | 408/0 |
  | send.py | 279/12 |
  | worker.py | 97/2 |
  | restore_reach.py | 68/7 |
  | test_ac10_crash_replay.py | 1324/0 |
  | apply_harness.py | 127/0 |
  | test_migrations.py | 128/1 |
  | delivery-receipt matrix | 7/1 |
  | its model | 19/2 |
  | journey 3 | 55/9 |
  | journey 4 | 10/0 |
  | test_send_worker.py | 3/1 |
  | test_workorder.py | 19/0, all comment lines (0 added lines that are neither `#` nor blank) |
  | stranger_sources.json | 2/2 |
  | lexicon.ts | 9/0 |
  | DESIGN.md | 2/2 |
  | PROVISIONAL_SETTINGS.md | 9/0 |
  | CHECKER_CHANGES.md | 246/0 |
  | the map | 7/4 |

- `--shortstat` gives `19 files changed, 2819 insertions(+), 43 deletions(-)`, and `rev-list --count a2eed0dfb..dd03c699c` gives `37`.
- `comm -12` of main's and the branch's changed names since `a2eed0dfb` gives exactly the three files the message names: the map, the register and `test_migrations.py`.

**The numbers.**
- Main's last migration is `0129_the_hardener_names_its_catalogs.sql`.
- Main's register has `## 32 (provisional) · 2026-10-12 … (HARDENER-1 …)` at :727 and "moves the anchor to 108" at :756. So "Main's HARDENER-1 entry had expected 108" holds.
- 107 + 3 = 110.

**Door accounts and counts, against the carried reports by line.**
- **Verdicts and blocking lines:**
  - door 5074 r1: `:5` "**Verdict: REFUSED, on one blocking finding.**", B1 at `:137`;
  - door 5075 r1: ends SAFE;
  - r2: door 5074 `:5` "**Verdict: SAFE.**"; door 5075's B1 at `:134`, ending REFUSED;
  - r3–r5: all six reports end SAFE;
  - r6: both doors `:5` "**Verdict: SAFE.**", with "**None.**" at `a-r6:128` and `b-r6:114`, and "— NO" for each journey at `b-r6:130`;
  - r7: door 5074's `:5` and B1 `:171`, both verbatim; door 5075 at `:5` and `:97`, and "— NO" at `:120`;
  - r8: door 5074 `:5`; door 5075 r8b `:7` "**Verdict: SAFE, and I sign `dd03c699c`.**" and "— NO" at `:122`.
- **Tips:** each round's tip (09c46cbf5, e4717859e, b53f41209, f2ae64dbd, b999170f4, 77b93485c, 436acf0de, dd03c699c) appears in both doors' reports for that round, and each is an ancestor of the tip. The probe `d7e6c0bd2` is not in the clone. `a-r6:11` reads "HEAD `d7e6c0bd2`, with parents `659efeedd` and `77b93485c`".
- **The floor table (400 / 301 / 151 / 148, no FAILED row):**
  - printed by both doors in rounds 5 and 6: `a-r5:133`, `b-r5:106`, `a-r6:109`, `b-r6:90`;
  - printed by the maker in round 3 (:83) and round 4 (:61). Maker round 7 (:77) states them as the numbers from its runs and the doors' runs of rounds 5 and 6.
- **Module lists:** door 5074 r6's table (:97–114, archmap at :73), maker r6's table (:91–109), and door 5075 r6's table (:89, :99–108) each hold exactly the modules the message lists.
- **Rounds 7 and 9 changed what the message says they changed:** `git diff --numstat 77b93485c 436acf0de` gives 0130 `4 2` and the register `20 0`; `436acf0de dd03c699c` gives the register `2 0`.
- **The advisories named as taken or left** exist where the message says. On the doors 5074 and 5075 side: `a-r6:132/136/137/142`, `a-r5:150/154`, `b-r5:126/127/131`, `b-r6:118`, `a-r7:184/185`, `b-r7:101/106/107/108`, `a-r8:150`, `b-r8b:113/114`.
  - On the banner door's side: `-r2-5120.md:142/146` and `-r3-5120.md:152/153`.
  - A-r6-3's "legal" and "uneven" are the door's own words (`a-r6:141`).

**Entry 33.**
- The landed register's AC-10 heading is still `## 32 (provisional) · 2026-10-11 …` (:762).
- Under it, at :766, sits the dated line "Numbered **33** at landing (2026-10-13, the hand's assignment; round 7)".
- The numbering scheme is batch item 9 at `STATE-2026-10-11.md:1729` in H. Main's copy of that file is 427 lines (`git show HEAD^:… | wc -l`). See A2.

**The order sentence: true.**
- `STATE-2026-10-11.md:1826` opens "- *(04:01 IST) **Added to his next batch — item 13, …".
- `:1834` opens "- *(04:25 IST) **R-1 IS HELD for the founder". Its queue places "R-1 on his word" after TERM-1. Lines 1835–1854 do not move the hold.
- **R-1's payload:** `git --no-optional-locks -C <S>/r1-5/clone6 diff --cached --name-status` gives 11 rows, all `A`, all under `exchange/`. None is the register, the map, a code path or the contract.
- **Main holds none of R-1 or MB-1:**
  - `git ls-tree HEAD^ -- exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md` is empty, and so is the same read at HEAD;
  - `## 32a` occurs 0 times in HEAD's register, and `evidence/doors/mb-1-2026-10-12` is absent at HEAD.
- **The window's controls:**
  - `dryrun14/control-r1-held.txt` refuses with "REFUSE: main already holds R-1's records (exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md): the texts say R-1 is held";
  - `control-32a.txt` refuses with "REFUSE: main already holds MB-1's register entries (## 32a): AC-10 lands before MB-1";
  - `dryrun14b/control-banner-input-r2.txt` refuses with "REFUSE: the banner already names exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r2-5120.md".

**The basis line, rule 36 and ruling 241.**
- Every one of the 17 cited lines opens as cited at `89416c7b7`, among them:
  - `RULINGS_2026-10-11.md:33` "**Ruling 242 — Act 3's floors' lists: as the ratified floors stand, all sixteen (item 5).**";
  - `RULINGS_2026-10-13.md:21` "**265 — Item 42, and the delegation it settles.**" and `:51` "**276 — Ruling 265's reach.**";
  - `RULINGS_2026-09-12.md:262` "## 13. THE AUTHORITY THAT REPLACES IT — RULED: A DECLARED BASIS PLUS A CHECKER";
  - `RULINGS_2026-10-13.md:7` "**259 — …";
  - 200 at 09-30:468, 71 at 09-24:390, 131 at 09-30:69, 147 at 09-30:174, 72 at 09-24:425, 64 at 09-24:78, 89 at :989, 123 at 09-30:15, 235 at 10-11:5;
  - `STANDING_AUTHORITY.md:143` "**36 · …" and `:158` "**38 · …".
- `RULINGS_2026-10-13.md` at the base hashes to `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b`.
- Ruling 276's selected option is (2) "A general delegation".
- Ruling 259's class (7) reads "Provisional settings and migration numbers are the hand's, with the contiguity rule and a dated reason; ruled numbers stay his." The message's unquoted paraphrase matches it.
- **Rule 36:** the basis rests on 242, on 265 and 276 as the delegation, and on 13. Ruling 259 is cited in the body for the migration number, not as the basis. Every cited file is on main at the base.
- **Ruling 241:** the three texts quote no span of his words. Every quotation in them comes from a door, the code or the ratified floor row.

## 4. Accounts of other doors' refusals: holds, copied from the doors' own text

- **Door 5074 round 1:** the verdict's bold span at `:5` and B1 at `:137`, both verbatim.
- **Door 5075 round 2:** B1 at `:134`, verbatim; the report ends REFUSED.
- **Door 5074 round 7:** the verdict at `:5` and B1 at `:171`, both verbatim.
- **Door 5120 round 1:** `sed -n '165p' <F>/DOOR-AC10-banner-5120.md` gives "**B1. As cut, the package cannot land in the order the brief and the hand's record name, after MB-1. On that base three of its facts are false, and the window refuses there only by accident, after it has merged, resolved, carried and staged in the real landing clone.**" The report ends REFUSED.
- **Door 5120 round 3:**
  - `:126` reads "**B1. The order sentence asserts a landing that has not happened, and it counts R-1's landing short.**"
  - `:136` reads "**B2. Makers README line 30 retells door 5074's round-7 refusal in the maker's words beside the heading it copies, against the hand's rule of 04:13 and §4.7(3).**"
  - The report ends REFUSED.
- **The rounds it judged:**
  - Round 2 ends SAFE and reads the sixth cut (its `:3`).
  - Round 3 reads the seventh cut (`:8`).
  - Round 4 reads the eighth cut (`:9`), pins the five texts at the bytes that landed (`:26-30`), and ends SAFE.
- **No retelling.** No sentence in the three texts sums up a refusal's grounds beside a door's name. The words beside each refusal are its heading verbatim, its verdict line verbatim, or "refused round N". The counts that do appear are counts of the record (A1).

## 5. The trailers: hold

`git log -1 --format=%B HEAD | git interpret-trailers --parse` returns three lines:

```
Landing-Basis: founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — …
Claude-Session: https://claude.ai/code/session_01YU286HZGotaSPXtW4kmAR3
Co-Authored-By: Claude Fable 5.1 <the no-reply attribution address>
```

- They form one contiguous last paragraph, and `Landing-Basis` appears nowhere above it.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P <C>/evals/check_landing.py --message <S>/5021/land/dryrun14/land-msg-ac10.filled-89416c7b7.txt` exits 0. It prints the basis value whole: "founder 2026-10-11 · ruling 242 (… :33 — the sixteen floors' lists stand as ratified; AC-10 is the tenth, exchange/MERGED_FLOORS_PROPOSAL.md:62) · landed under his general delegation of 2026-10-13, rulings 265 and 276 (exchange/RULINGS_2026-10-13.md:21 and :51, on main at sha256 475970897b525c61…) · on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the oracle's verdict in the gate's capture and in CI, two checkers that built none of it signed (doors 5074 and 5075 at dd03c699c, carried under evidence/doors/ac10-2026-10-13/), and the basis declared here".

## 6. Rule 38: the declared basis holds; one landed sentence is false (B1)

- **Carried, and the landing rests on them:**
  - doors 5074 and 5075, rounds 1 to 8. The basis's two signers are `a-r8` and `b-r8b`, both at `dd03c699c` and both ending SAFE;
  - maker 5021's reports of rounds 3 to 9.
- **Cited, and neither carried nor on main.** `git ls-tree -r --name-only HEAD -- exchange/session-2026-10-11-claude/floors | grep -c AC10` gives 0.
  - Door 5120's `DOOR-AC10-banner-5120.md`, `-r2-`, `-r3-` and `-r4-5120.md`. Each is named "a file not on main".
  - Door 5075's original `DOOR-AC10-b-r8-5075.md`. The doors README cites it at :44 by sha256 `7df9dcfc3189b435…` and says it is "not carried"; my hash of the file in `<F>` matches.
  - The hand's state-note lines `:1729`, `:1826` and `:1834`, which main's copy predates; the texts say so.
- **Not carried and not cited by the three texts:** maker rounds 1–2 and 10–14b.
- **Whether the texts rest on them.** The basis rests on none of these. The texts cite door 5120 and the state notes as disclosed history and as the source of the order. That is the shape #329 landed with records door 5119's round 2 SAFE; its rule-38 section treats the declared basis as the test.
- The records-door reports of earlier landings are not carried here, and the texts do not rest on them.
- **But one landed sentence overclaims.** The doors README's line 3 says "The landing carries the reports its words cite." That is false (B1).

## 7. One PR open; the PR body; the merge state

- `gh pr list --state open --json number,title` gives only #331, titled "land: an ambiguous send reconciles or resends once, and a worker killed at any of the five kill points is recovered by the beat — AC-10 (rulings 242 265 276; 64 89 123 235)". The re-read at close gives `[331]`.
- **`gh pr view 331 --json …`:**
  - state OPEN, base `main`, head `land-an-ambiguous-send-reconciles-or-resends-once-and-a-work`;
  - headRefOid `9e5482f0512676bfd35d00d8d2f0b510792a6b5e`;
  - **mergeStateStatus `BLOCKED`**;
  - one review: `libration-door`, `CHANGES_REQUESTED`, at 2026-10-14T00:27:56Z (05:57:56 IST).
- **Title and body:**
  - The title equals the commit subject: True.
  - The body equals the commit message after its subject and blank line, trailers included, plus one trailing newline (`body == rest + "\n"`: True).

## 8. The check runs, by the raw API

`gh api repos/librationhq/platform/commits/9e5482f0512676bfd35d00d8d2f0b510792a6b5e/check-runs --paginate --jq …`, final read at 06:10:08 IST, shows **11 runs, every one completed: 10 success and 1 failure.**

```
AI code review (advisory) | completed | success
success-condition (the oracle) | completed | success
shard 3 of 6 | completed | success
the door (libration-door) | completed | failure
the deterministic checker | completed | success
shard 1 of 6 | completed | success
shard 2 of 6 | completed | success
shard 5 of 6 | completed | success
shard 4 of 6 | completed | success
shard 6 of 6 | completed | success
console witnesses (vitest) | completed | success
```

My earlier reads, at 05:59, 06:04, 06:05:46, 06:06:31 and 06:08:54 IST, each showed 9 registered runs and `shard 1 of 6` in progress.

**The CI door `libration-door` posted a review, and I copy it verbatim.**

Header line:
> **libration-door — records door, exit 1 → REQUEST_CHANGES**

Meta line:
> _harness: claude; model served: claude-opus-5-5; effort requested: xhigh; tokens in/out: 308927/100734; notional API cost as the harness reports it: $4.4860880000000005_

Its blocking ground, whole:
> **B1, BLOCKING.**
> - **File:** `evidence/doors/ac10-2026-10-13/README.md`, line 3.
> - **Claim:** "The landing carries the reports its words cite."
> - **What I measured.** I listed every report the landing's own words cite and checked it against the 46 paths.
>   - Carried: 23 (16 door reports and 7 maker reports).
>   - Cited by path, line or sha, and not carried:
>     - `DOOR-AC10-banner-5120.md` (message, `:165`);
>     - `-r2-5120.md`;
>     - `-r3-5120.md` (`:126`, `:136`);
>     - `-r4-5120.md` (the banner names it as "the banner door's report");
>     - door 5075's original round-8 report, whose sha `7df9dcfc…` this same README cites while saying it "is not carried".
>   - The makers README also names maker rounds 1, 2 and 10–12 as "Not carried".
>   - The message itself says: "That report and door 5075's original round 8 stay in the hand's records, files not on main."
> - **Why it blocks.** The sentence is a false claim that the landing satisfies rule 38, made inside a record that lands on main.
> - **Cure.** State what is true, or carry the cited reports. RULINGS-1 carried its banner door's signing report under rule 38. The README is pinned, so the cure needs a re-cut and the banner door again.

Its closing line:
> RECORDS REFUSED

## 9. Fictional data and the person-data guard: holds

- Main's `packages/spine/pii.py` has blob `f1fca34e…` at both `89416c7b7` and HEAD. I loaded it from a copy in my scratch.
- I ran its `non_fictional_pii` over every added line of `git diff --no-renames -U0 HEAD^ HEAD`: 6,699 lines in 46 files.
  - Raw: `['email']`. With the trailer's no-reply address set aside: `[]`.
  - Only two files return anything: `DOOR-AC10-b-r7-5075.md` and `M-AC10-5021-round7-report.md`. Each has 1 occurrence of that address and gives `[]` once it is set aside.
  - The commit message gives raw `['email']` from 1 occurrence, and `[]` once it is set aside.
- So 0 non-fictional kinds, net.

## 10. The clone and the host left as found: holds

- `<C>`: HEAD `9e5482f05`, porcelain 0 at close.
- H: porcelain 0. Its HEAD moved from `28f4a4f8f` to `3d0f66084` by the hand's own commits.
- I deleted nothing of the hand's. I removed only `<S>/5127/` (confirmed gone).

## BLOCKING

**B1. `evidence/doors/ac10-2026-10-13/README.md:3` states something the same commit's bytes contradict: "The landing carries the reports its words cite."** The commit itself shows otherwise. Line :44 of the same README cites door 5075's original round-8 report by sha256 (`7df9dcfc3189b435…`, which equals the file in `<F>`) and says it "stays in the session's records as history and is not carried". The banner (the fix_plan insertion) names `exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r4-5120.md` as "the banner door's report", "a file not on main", and quotes rounds 1 and 3 of the same door by path. The message cites those reports at `:165`, `:126` and `:136`. `git ls-tree -r --name-only HEAD -- exchange/session-2026-10-11-claude/floors | grep -c AC10` gives 0, and none of these five reports is under `evidence/`. **Why I hold it blocking.** The brief's first blocking class names the banner, the message and the entry. This sentence is in a README that the same window pins (`PIN_README_DOORS 697da6ff…`) and that lands with those texts as the landing's account of its own records. The banner door read it with them. This package's own banner door refused its round 3 on a README line (`-r3-5120.md:136`, B2), and the hand accepted and cured that refusal. If the orchestrator reads the brief's list as exhaustive, this falls to an advisory, and every listed class is otherwise clean. **Either way, the CI door refused on this same sentence (its B1, item 8), and under ruling 28 that refusal blocks the merge whatever this report says.** The cure is the hand's: make line 3 say what is true, or carry the cited reports. The README is pinned, so the cure means a re-pin, the banner door again, the window and the gate.

## Advisory

- **A1. Some counts sit beside doors' names, but they count records, not a refusal's grounds.**
  - The message copies two verdict lines that carry the doors' own counts: "**Verdict: REFUSED, on one blocking finding.**" (`DOOR-AC10-a-5074.md:5`) and round 7's line (`-a-r7-5074.md:5`).
  - Those are the doors' words, so §4.7(3) holds. The hand's rule (`STATE-2026-10-11.md:1830`) allows "its heading verbatim". Banner door 5120 named this as its round-3 A3 and round-4 A1, and the texts say they left it.
  - "the three refusals as history" appears in the banner, the entry and the doors README (:14). The message says "Three reports refused … door 5074's rounds 1 and 7, and door 5075's round 2".
  - These are true: exactly three carried reports end REFUSED.
  - A strict reading of the rule's "no count" could reach them. I read the rule's own examples ("on one sentence", "two findings") as counts of a refusal's grounds, which these are not.
- **A2. The entry number is the hand's reading, and two of the three texts state it bare.**
  - The banner says "the register entry is 33" and the entry says "The register entry is numbered 33". Only the message says "the hand numbers 33 at landing".
  - In the landed register, the AC-10 heading reads `## 32 (provisional)` (:762); the dated line at :766 makes it 33 as "the hand's assignment".
  - The scheme waits on his confirmation as batch item 9 (`STATE-2026-10-11.md:1729`, not on main), and no text cites it.
  - The bytes do not contradict the texts.
- **A3. The dates are the package's, not the landing's.**
  - The banner head and the entry heading read 2026-10-13. The commit is dated `2026-10-14 05:42:21 +0530`.
  - The precedent on main is `e397136c`: a 10-11 entry that landed 2026-10-13 at 02:22.
  - The texts disclose this as left (the banner door's round-2 A3 and round-3 A4).
- **A4. The banner and the entry say "Every door report of rounds one to eight is carried".**
  - Door 5075's original round 8 (`DOOR-AC10-b-r8-5075.md`, sha256 `7df9dcfc…`) is not carried. Its content rides as the door's own 8b re-issue (`b-r8b:1-3`).
  - The message and the doors README say so. The banner and the entry do not. This is the CI door's A1.
- **A5. The makers README's "Not carried" line is incomplete.**
  - Line :32 names rounds 1, 2 and 10–12. Rounds 13, 13b, 14 and 14b are also in `<F>` and also not carried; 14 and 14b built the eighth cut.
  - The line is not false, but a reader would take it as the whole list.
  - The same README's :35 rests a figure ("door 5120 counted 288 files") on a door-5120 report that is not carried.
- **A6. The CI door's other findings, checked against the bytes.**
  - Its A3 (the `outcome_unknown` task stated unconditionally): the texts simplify `restore_reach`'s rule for opening a task. The code doors signed the code.
  - Its A4 is half answered: maker round 7 (:77) states the counts as "from my runs and the doors' runs of rounds 5 and 6".
  - Its A5 holds: the register's :766 says "its eight `### 32 · round N` sub-headings", and `awk 'NR>=762' | grep -c '^### 32 · round'` gives 9 at landing. These are doored branch bytes, not the three texts.
  - Its notes that send.py's and journey 3's docstrings call the operator task "not built" are for the code doors. I did not judge them.
- **A7. Small notes on the record.**
  - `SUMS-ac10.txt` lists `land-msg-ac10.txt` (`bddb4bf9…`) but not the filled copy (`e7bc2943…`). The filled copy maps back to the listed pin.
  - "37 commits by maker 5021": `git log --format=%an` gives the session's git identity for all 37 commits. The maker attribution rests on the branch name and on door 5074 round 8's count, not on the commit objects.
  - The account-name class appears once in door 5074's round-1 report and 11 times across the seven maker reports. I counted with `grep -o` and do not print the value. Both READMEs disclose it, and the guard returns `[]` for it.
  - §4.5's list of ten runs does not include "the deterministic checker", which ran here (11 runs in all).
  - The brief's size was 11,030 bytes, not the 10,940 stated.

## Could not verify

- **Whether the model that judged was the most capable available.** The CI door's meta line reads "model served: claude-opus-5-5; effort requested: xhigh". I did not read `gh variable list`, which is outside the brief's listed reads, so I cannot say.
- **The gate's modules, beyond the capture's own lines.** I ran no module and no container.
- **The window's real run, beyond its output file.** I did not re-run it.
- **The merge probe `d7e6c0bd2`.** It is not in the clone; I rely on the doors' reports for it.
- **The product prose beyond the cited symbols.** That is the code doors' domain.
- **Ruling 241 over branch-side code.** 0130's header and the code quote ruling 131's selected option 4 times as added lines. On main that phrase appears only in `RULINGS_2026-09-30.md`. I applied ruling 241 to the three texts only, as the brief asks.
- **Hold-close paraphrase inside the 25 carried records.** I did not read for it; that is a disclosure door's job.

REFUSED
