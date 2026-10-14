*Saved verbatim by the orchestrating hand from door 5121's SubagentHandback message (STAGING-1's banner door on the round-7 package: REFUSED; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 22:19 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. The hand's classification: STAGING-1's first counted refusal under ruling 237; the cure was maker 5100's round 8 for this door's round 2; this report is carried as history. This header was re-cut at 11:22 IST, 2026-10-14, to the bare form the hand set after records door 5130's A1 — the door, the round, the verdict word and the hand's classification, never a count, scope or summary of the refusal's grounds in the hand's words; the first header is in the session branch's history, commit 08005f169.*

# DOOR 5121 — the banner door on STAGING-1's landing package (maker 5100's round 7, `<S>/5100/land/`), before the window

**What I read**, named first because the doors README's row for this report says its opening names it:
- the landing texts: `land-msg-staging1.txt`, `banner-staging1.txt`, `log-entry-landing-staging1.txt`, `README-doors-staging1.md`, `README-makers-staging1.md`; the window `free-tree-window-staging1.sh` and the resolver `resolve_5100.py`, whole; `SUMS-staging1.txt`; every file in `land/dryrun/`;
- maker 5100's reports of rounds 5, 6 and 7 whole, and of rounds 1, 3 and 4 for their sabotage tables;
- doors 5101 and 5102: round 5 whole; rounds 1 to 4 by their verdict lines, quoted headings and advisory lines; door 5075's AC-10 round-7 advisories; door 5115's RULINGS-1 banner report for shape;
- `exchange/THE_HANDOFF.md` §4.4 to §4.9 and §8; `exchange/STANDING_AUTHORITY.md:140-162` (rules 36 to 38);
- at the tip `fcffe8192` (`git -C W show`, `diff`, `log`, `rev-list` only): the 0131 migration, the witness `test_staging_kept.py`, the register and the numstat;
- at `659efeedd`: every cited rulings line, `packages/spine/pii.py`, `packages/spine/tests/sqltext.py`, `evals/check_landing.py`, `tools/session.py`'s SEALED, `tools/stranger_sources.json`, `scripts/land.sh`'s push line, the HARDENER-1 doors README;
- `exchange/RULINGS_2026-10-13.md` in H and at PR #329's head; FOLD-ROLE-1's line at H's `exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1332`.

I am Claude Opus 5.5, worker 5121, and I built none of this. Report only:
- nothing written in H or W, no fetch, pull or push, no `gh` write, no container, no module run, no window run;
- the `gh` reads were `gh pr view 329` and one contents read at its head;
- scratch only under `<S>/5121/`.

Clock (local machine clock, IST, read with `date`): opened Tue Oct 13 21:55:57 IST 2026, closed 22:13:28 IST.

In this report `<S>` is the session scratchpad, H the hand's checkout and W the unit's worktree `staging1-5100`.

## The mandate, item by item

### 1. The shas, and the person-data guard

**The package** (`shasum -a 256` over `<S>/5100/land/`). Each equals its row in the SUMS table and in the brief:
- message `ffae5d162b9fd43db621230b2f46be9e60bfa9918e134fa6537dbe479b96549c`
- banner `729174cece2cff5a137ce6b478f3565b0991a44bb36be7250ac1087b19194229`
- entry `23d2a8f5667a8965960b74581708e5114938d57bd735cdb52225a6894d96bc82`
- doors README `f08a23aec67314a93faaa283af2c0a6c2b611f32211a394bd8fe6c813a5976f3`
- makers README `052f88c120593d7ee5b00617deeb31e593839cd4ebb892ad63fac30bb17a62a9`
- window `656173dcc500f9a1aa53a904164a9a0e73c5cf22bc7cf7f66baea62f5bac0579`
- resolver `a304b044a5b7cf35a40c90ea0de95b4f5b1f8cb330543f76ad59b9ba498977cf`

**The six fixed records in H** equal the SUMS table and the window's `CARRY_FIXED`:

| record | sha256 (16 hex) |
|---|---|
| `DOOR-STAGING1-a-r4-5101.md` | `7de934a8bea0dc25` |
| `DOOR-STAGING1-b-r4-5102.md` | `73d4bbe4fa85dceb` |
| `DOOR-STAGING1-a-r5-5101.md` | `861e6b3c995f8e73` |
| `DOOR-STAGING1-b-r5-5102.md` | `15d43d572264e779` |
| `M-STAGING-1-5100-round5-report.md` | `9f8fd36ee23f9b3b` |
| `M-STAGING-1-5100-round6-report.md` | `115e28311bd3d237` |

The seventh record, `M-STAGING-1-5100-round7-report.md`, is `bf61286957b85bcf…` in H.

**The 14 branch-side files at `fcffe8192`.** My `sums14.py` (`git -C W show <tip>:<path>`, then sha256, against SUMS) printed `branch-side: ok=14 bad=0`.

**The rulings file** is `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b` in two places:
- in H;
- at PR #329's head `1491467f2e4d`, read with `gh api -H "Accept: application/vnd.github.raw" …/contents/exchange/RULINGS_2026-10-13.md?ref=…` into scratch.

**The person-data guard.** I ran main's `pii.non_fictional_pii` twice per file: raw, and with the one `_COMMIT_TRAILER` address set aside (`piicheck.py`):
- the six fixed records: `raw [] net []`, 0 at-signs each;
- the round-7 report: `raw ['email'] net []`, 2 at-signs.
  - One is the trailer address in its quoted basis block (:32), which `_COMMIT_TRAILER` admits under `evidence/`.
  - The other is the anchored origin regex at its :108. It spells the GitHub SSH remote with a backslash before the host's dot.
  - Main's EMAIL pattern does not match that spelling. Measured over the file's bytes, it finds one hit, whose domain is the trailer's.
  - So no carried file fails the guard. An unescaped spelling in that line would fail it, as door 5075's did for AC-10.
- banner, entry and both READMEs: `raw [] net []`, 0 at-signs;
- the message: `raw ['email'] net []`, the trailer alone.
- No branch-side `.py` source names a home directory: `git -C W grep -E "/(Users|home)/[A-Za-z0-9_.-]+/"` over the tip's `packages/spine/tests/`, `tools/`, the harness and 0131 exited 1, so `test_session_tool`'s home-path scan has nothing to find.

### 2. The message, fact by fact

**The unit in its own words.** My check printed:

```
header quote verbatim (comment markers joined): True
docstring opens with quote: True
message carries both: True True banner carries both: True True
```

The migration's quote is its lines 1–4 with the `-- ` markers joined.

**The schema.** Every clause of message lines 7–10 is in 0131 at `fcffe8192`:
- `spine.a_staged_event_is_kept()` (:151-165);
- `staging_rows_are_kept`, BEFORE UPDATE OR DELETE, FOR EACH ROW, ENABLE ALWAYS (:167-171);
- `staging_never_truncated`, BEFORE TRUNCATE, FOR EACH STATEMENT, ENABLE ALWAYS (:172-176);
- the comparison `(to_jsonb(OLD) - 'folded')::text = (to_jsonb(NEW) - 'folded')::text` under `NOT OLD.folded AND NEW.folded` (:155-157);
- `ERRCODE = '23514', CONSTRAINT = TG_NAME` (:161).

AC-10's guards are on the same table: 0130 at `dd03c699c` creates `resend_seal_immutable` and `resend_seal_no_truncate` `ON spine.event_staging` (:358-365). `staging_…` sorts after `resend_…` and after `eh_staging_…`.

The four ceilings are the header's four `ponytail:` paragraphs (:105-147).
- The message's hide clause, "is the fold's own write", is the witness docstring's own wording ("is the fold's own write and this guard admits it").
- The ruling-262 quotation is verbatim from line 13's selected option (see the basis below).

**The net diff.**
- `git -C W rev-list --count a2eed0dfb..fcffe8192` gave `28`.
- `git -C W diff --shortstat a2eed0dfb fcffe8192` gave `14 files changed, 948 insertions(+), 22 deletions(-)`.
- `--numstat`, per file: `5 3` ARCHITECTURE_MAP.md · `71 0` db/apply_harness.py · `181 0` 0131 · `162 0` exchange/CHECKER_CHANGES.md · `7 2` test_api · `19 7` test_console · `8 2` test_console_quarantine · `10 0` test_criteria_expand · `11 2` test_damper · `5 2` test_drain_worker · `8 3` test_human_act_actor · `68 1` test_migrations · `68 0` test_schema_immutability · `325 0` test_staging_kept.
- Each equals the message's figure for that file.
- `test_criteria_expand`'s 10 added lines are all `#` comment lines (`diff -U0`), as "comments only" says.
- The 28 commits are linear; each has one parent, by `log --format='%h %p'`.

**The 82 refusals.**
- Door 5102's round 5 gives 13 / 13, 16 / 16, 8 and 10, 2 + 1 and 2 + 1, total 82 (its :51-52).
- I recounted from the witness at the tip, where `REWRITES` has 8 keys:
  - the rewrite test, 8 × 2 fold states = 16 per role;
  - the flip test, 5 named legs + 8 flip-with = 13 per role;
  - the 0127 test, 8 as `spine_app` and 8 + 2 as the owner;
  - DELETE 2 + 1 and TRUNCATE 2 + 1.
- That makes 82 in six tests.

**The sabotages, by the maker's rounds.**
- **Round 1** (`M-STAGING-1-5100-report.md:116-121`): S1–S6, each `FAILED`. They are jsonb `=`, the trigger renamed ahead of 0127's, a conditional TRUNCATE, any change of `folded`, ENABLE without ALWAYS, and folded rows writable. S5 reddens `test_schema_immutability`; the rest redden `test_staging_kept`.
- **Round 3** (`M-STAGING-1-5100-round3-report.md:51-60`): D1, the comparison narrowed, for each of literal, payload, card_id, created_at, staging_seq, staging_id and tenant_id, each `FAILED` on the cured witness. D7 (the re-flip admitted) and D8 (a no-op admitted) also `FAILED`.
- **Round 4**: D11, a case-folded comparison, `FAILED (failures=2)`. Door 5102's round 3 confirms it (its :5, :26).
- **The register entry that lands records the same** (S1–S6, D1 per column, D7, D8 and D11), so these figures are retrievable at the landing commit.

**The digest.** sha256 `c429cad1bbebb4e9c8a5e296d60307b7a4ac3caeca0cc846a2359333fe04527f`, equal to SUMS and to both round-5 doors' `sha reconciled c429cad1bbeb…`.

**The anchor, 112.** My `anchor.py` uses `sqltext_main.py`, main's `strip_comments` exported by `git show`, and counts `ENABLE\s+ALWAYS\s+TRIGGER` case-insensitively per file. It printed:

```
main 659efeedd: 129 migrations, contiguous True, last 0129_the_hardener_names_its_catalogs.sql, ALWAYS 107
0130 from 5021/r6/probe file: ALWAYS 3
0130 at AC-10 77b93485c: ALWAYS 3; SQL from BEGIN equal to probe's: True
0130 at AC-10 dd03c699c: ALWAYS 3; SQL from BEGIN equal to probe's: True
0131 at fcffe8192: ALWAYS 2
total 107 + 3 + 2 = 112
```

**Entry 34 and its heading.**
- The tip's register :727 opens `## 32 (provisional) · 2026-10-12 — every staged event is kept: …`.
- Its :810 reads: "This entry's number. The hand assigns it at landing: main's HARDENER-1 entry is 32, AC-10 takes 33, and STAGING-1 takes 34. This entry's heading is not edited; "32 (provisional)" is read as 34 from this line on."
- Main's HARDENER-1 entry is the `## 32 (provisional) · 2026-10-12 — the migration lint admits 0129's…` at `659efeedd:exchange/CHECKER_CHANGES.md:727`.
- AC-10's entry at `dd03c699c` :731 opens `*Numbered **33** at landing`.
- So the message's sentence ("the hand numbers 34 at landing, headed "32 (provisional)" as written in rounds 1 to 6 (HARDENER-1 holds 32 and AC-10 33)") holds.

**Every door account, against the door's own text** (`grep -n` of the BLOCKING, verdict and RULING lines, and `tail -n 1`):

| round, door | report | what the message says | the report's own text |
|---|---|---|---|
| 1, 5101 | `DOOR-STAGING1-a-5101.md` (tip `b394962ed` ×3) | SAFE, "**None.**" | :182 `**None.**`; last line `SAFE` |
| 1, 5102 | `DOOR-STAGING1-b-5102.md` | REFUSED, its B1 quoted | :162 `**B1. The witness for the one admitted write does not measure its claim: a sabotage that narrows the whole-row comparison stays green in every witness.**`, the only B; last line `REFUSED` |
| 2, 5102 | `DOOR-STAGING1-b-r2-5102.md` (`63f3b176b`) | its verdict quoted | :5 opens `**Verdict: SAFE.** B1 is cured. Nothing is blocking.`; last line `SAFE` |
| 2, 5101 | `DOOR-STAGING1-a-r2-5101.md` | SAFE | last line `SAFE` |
| 3, both | `-r3-` (`bbdc90fe2`) | both SAFE | last lines `SAFE`, `SAFE` |
| 4, 5101 | `-a-r4-5101.md` | "**None.**", SAFE | :141 `**None.**`; last line `SAFE` |
| 4, 5102 | `-b-r4-5102.md` | "**Verdict: SAFE.**", "**None.**", "RULING 123: `[]`" | :5, :137, :150, as quoted; last line `SAFE` |
| 5, 5101 | `-a-r5-5101.md` | "**None.**", SAFE | :128, :149 |
| 5, 5102 | `-b-r5-5102.md` | "**Verdict: SAFE.** Round 6 changes words only.", "**None.**" | :5, :99; last line `SAFE` |

The roles are the doors' own: door 5101 calls itself "the ordinary door" and door 5102 "the ruling-64(b) bypass door". Door 5102's round-4 and round-5 reports carry the `RULING 123:` lines.

**The basis line.** Every cited line's opening was read.
- **The 2026-10-13 file, in H at `475970897b525c61…`:**
  - :13 opens `**262 — Item 52, the staging area.**`. Its selected option carries "The record's reading stands; STAGING-1 lands" and "the fold's own role, the chain closed to the app role, and the owner's DISABLE TRIGGER refused".
  - :21 opens `**265 — Item 42, and the delegation it settles.**`.
  - :51 opens `**276 — Ruling 265's reach.**`.
  - :7 opens `**259 — The ten standing authorities, granted.**`; its selected option is "Grant all ten (Recommended)", and its class (7) names migration numbers as the hand's with the contiguity rule and a dated reason.
- **On main, `659efeedd`** (`cites.py`):
  - `RULINGS_2026-09-12.md:262` → `## 13. THE AUTHORITY THAT REPLACES IT — RULED: A DECLARED BASIS PLUS A CHECKER`;
  - `RULINGS_2026-09-24.md:78` → `## 64 · INSTRUMENT CHANGES LAND BY THE HAND UNDER A THIRD DOOR, …`;
  - `:989` → `## 89 · THE LIGHTER PROCESS FOR EVERY LANDING; …`;
  - `RULINGS_2026-09-30.md:15` → `## 123 · A RE-BINDING OF THE NAMED REPLAY'S SOURCE CONTRACT …`;
  - `RULINGS_2026-10-11.md:5` → `**Ruling 235 — who writes the checker-change register entries …`;
  - `STANDING_AUTHORITY.md:143` → `**36 · A RULING IS CITABLE ONLY FROM AN ARTIFACT THAT PREDATES …`;
  - `:158` → `**38 · EVIDENCE A LANDING RESTS ON MUST BE RETRIEVABLE — HAND.**`.
  - The 2026-10-13 file is not at `659efeedd` (`cat-file -e` exit 128). It is on PR #329 (`OPEN` at my read, files: the rulings file, two banner-door reports and a README, `fix_plan.md`, the log) at the pinned sha. The window refuses a base without it (:119).
- **FOLD-ROLE-1.** H's :1332 carries the window's fixed string `the hand opens docket item **FOLD-ROLE-1** (ruling 262`. But see B1.
- **Rule 36.** The `Landing-Basis` trailer rests on ruling 262 (the dated word), rulings 265 and 276 (the delegation) and ruling 13. No other ruling of 259 or higher is in the basis. Ruling 259 is cited in the body's law list and in the entry, for the number only, and is on main at the base with the file.
- **Ruling 241.** The only words attributed to him are ruling 262's selected option text, its operative clause. Ruling 265's own-words reply (:21) is cited by line only, in every text.

**The trailers and the checker.** I filled a scratch copy of the message: `__BASE_SHA__`→`659efeedd`, `__BANNER_DOOR__`→`evidence/doors/staging-1-2026-10-13/DOOR-STAGING1-banner-5121.md`, `__MAKER_R7__`→`M-STAGING-1-5100-round7-report.md` (each `1` occurrence).
- `python3 -I <S>/5121/cl/evals/check_landing.py --message msg-filled.txt` (main's file, exported) gave `exit=0`. It printed `founder 2026-10-13 · ruling 262 (exchange/RULINGS_2026-10-13.md:13 — the record's reading stands; STAGING-1 lands) · landed under …`.
- `git interpret-trailers --parse` gave three keys, `Landing-Basis:`, `Claude-Session:` and `Co-Authored-By:`, contiguous in the last paragraph (message lines 59–61).
- The window's own pin replay (its :84-93, run verbatim on my filled copy) gave `pin holds: True`. My report name passes its path regex (:63) and its overwrite list (:69).

### 3. The banner
`wrap.py` reproduces the window's `textwrap.fill(width=78, "> ", break_long_words=False, break_on_hyphens=False)` and its bad-line regex. I ran it with `__BANNER_DOOR__` filled by my carried path; the banner has no `__MAKER_R7__`. It printed:

```
placeholders before fill: ['__BANNER_DOOR__']
lines 46 longest 78 bad [] at-signs 0 placeholders-left []
```

My carried path lands whole on line 38 (72 characters).

Every sentence was read against the bytes above:
- the two quotations and the schema;
- 262's words;
- the 82 refusals, and "every column rewritten alone and beside the fold's flip, for both roles" (the rewrite test and the flip-with loop);
- the round-one B1 and its cure (D1 dropped `literal`; the witness's own comment says so);
- the four ceilings;
- the numbers 0131 / 34 / 32 / 33 / 112 / 110 and the digest;
- "door 5102 refused round one on its B1, … each door signed every later round", which drops no ground, because B1 was 5102's only B;
- the carried paths;
- the merged state.
- "No sealed file, no bound stranger source": my `sealed.py` printed `SEALED entries 12 intersection []` and `bound 14 intersection []` for the 14 files plus `fix_plan.md` and the log.

All hold. The three nuances are A5, A7 and A8.

### 4. The entry
- `wc -l` gives `6`: a blank line, the `## 2026-10-13 — product landing: …` heading, a blank line, the body, a blank line and the basis paragraph. It has 0 at-signs, and pii gives `[]`.
- It is numbered 34 with "HARDENER-1 holds 32 and AC-10 33".
- Its counts (28, 14, +948 −22, 82, 112) hold.
- Its door account holds: "5102 refused round 1, and both signed rounds 2 to 5".
- One sentence does not hold: B2.

### 5. The READMEs, in #327's shape
Both READMEs follow the shape of `659efeedd:evidence/doors/hardener-1-2026-10-12/README.md`: what the files are, a table, what a reader may conclude and what not, and the guard line.

Every row's file, door, last line and sha256/16 equals the file in H:
- doors: `7de934a8bea0dc25`, `73d4bbe4fa85dceb`, `861e6b3c995f8e73`, `15d43d572264e779`, each `SAFE`;
- makers: `9f8fd36ee23f9b3b`, `115e28311bd3d237`.
- The window fills the banner-door and round-7 rows (:170-182). Each placeholder must occur exactly once.

The doors README's quotations are prefixes of door 5102's own lines: round 4's :150, and round 5's :111 up to its first full stop. Its "All four round reports record their blocking findings as "**None.**"" holds (:141, :137, :128, :99). For :3 and :30, see A2 and A3.

### 6. The window, whole, and the resolver
Every refusal the round-7 report lists is present. Each is reachable under `set -euo pipefail`: each test sits inside `[ … ]`, `|| { …; exit 1; }` or `! … ||`, or is a Python `sys.exit("REFUSE…")` or `assert` that errexit carries out. I traced each.

| refusal | lines |
|---|---|
| an `ANCHOR` input refused | :57 |
| the base's last migration is 0130 | :114 |
| no `## 34` | :115-116 |
| no `evidence/*/staging-1-2026-10-13/` | :117 |
| the rulings file at its pin, eleven cite openings, and 262 carrying the basis's words | :119-141 |
| FOLD-ROLE-1's line in H | :75 |
| the origin read from `git config --get remote.origin.url` and anchored; the insteadOf rewrite printed | :98-101 |
| the remote's main by `ls-remote` | :102 |
| the merge `--no-commit` must exit 1 with exactly the three conflicted | :153-155 |
| the 1 / 4 hunk shape, the map's count printed, not pinned | :156-159 |
| the resolver's dropped-text refusal | `resolve_5100.py:53-62`: `ANCHOR_HEAD.fullmatch` of the dropped tail, and exactly one head on the unit's side |
| the map regenerated and `--check` | :161-163 (`archmap.py` finds its root from `__file__`, so it maps WORK, not the cwd) |
| `merge --quit` | :164 |
| the carry of ten, each `cmp`-checked | :167-185 |
| tip's blob for files main left alone; for files both changed, line-for-line equality of `-U0` changes (`apply_harness.py`) | :200-212 |
| ten records; staged = branch ∪ records; the tree equals the index; no conflict markers | :213-220 |
| the register prefix and tail | :222-228 |
| one ALWAYS assertion whose literal equals the measured count | :230-240 |
| contiguity 0001–0131, the last file 0131's | :236-237 |
| the allowlist's three keys once each, no duplicate | :241-249 |
| the guard over each record | :251-257 |
| the banner insertion-only under the Now anchor; wrap and at-sign rules | :264-278 |
| the entry six lines and append-only | :279-284 |
| `DRY_RUN=1` in a `mktemp` shared clone with an EXIT trap | :145-147, :293 |
| the read-back | :294-299 |

**The dry-run outputs against the code's prints.** `dry-a.txt` is :101's print followed by :114's refusal. In `dry-b.txt` and `real-throw.txt` each line is a print at :101, :141, :159, `resolve_5100.py:34-36` and `:63-64`, archmap's own line, :212, :207, :228, :240, :249, :257, :258, :286-288 and :293 (or :291 and :295-:300 for the real run), in that order.
- `staged-numstat.txt` sums to +2193 −22 over 24 paths, as reported.
- `residue.txt` holds 26 lines: 24 staged, plus ` M fix_plan.md` and ` M session/HANDOFF_LOG.md`.
- The six controls each print the refusal line the report quotes.

**The push-URL check: absent** (`grep -n -i push` over the window prints nothing). AC-10's window has one at its :105-112, `git remote get-url --push --all origin` against its pattern. The cure is A1.

### 7. Rule 38
**Carried:**
- doors 5101 and 5102 at `fcffe8192` (rounds 4 and 5), on whom the basis rests;
- the banner door's report;
- maker 5100's rounds 5–7.

**On main at the base:** the rulings files and `STANDING_AUTHORITY.md` (the 2026-10-13 file through #329, which the window enforces).

**Quoted but not carried:** the door reports of rounds 1–3, and the maker reports of rounds 1, 3 and 4 for the sabotage figures. Their verdicts and sabotage results are recorded in the register entry that lands (the tip's register :760, :789, :812, :813, and the S/D tables). So the account is retrievable at the commit, though not the reports (A2).

**Not carried:** the records door's report, for the next records landing, as briefed. FOLD-ROLE-1's line is cited as a pointer, and no fact of the landing rests on it.

**Outside the texts:** see A9.

## BLOCKING

**B1. The message says FOLD-ROLE-1's file is "a file not on main", and it is on main.**
- Message line 17 reads "(exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1332 in the hand's checkout, a file not on main)".
- `git -C H cat-file -t 659efeedd:exchange/session-2026-10-11-claude/STATE-2026-10-11.md` gives `blob`, and `git -C H show 659efeedd:… | wc -l` gives `427`.
- The file is on main. What is not on main is its line 1332, which only H's copy carries.
- The maker's own round-7 report knew it: "Main's `STATE-2026-10-11.md` (at `659efeedd`) predates it" (its :54). It still chose the words "a file not on main" (its :55).
- In the landed commit the sentence is false. A reader who opens main's file finds it there, 427 lines long. That is a fact against its evidence (§4.7(3)), the class §8's ledger names, and a records door after the gate would refuse it at the cost of a CI cycle. The window's comment at :74 repeats the words; that is a comment, not a record, but cure it in the same edit.
- **Cure (the hand's wording):** for example, "…STATE-2026-10-11.md:1332 in the hand's checkout; main's copy of that file predates the line)". Then:
  - re-pin `PIN_MSG` (window :42) and the message's SUMS row;
  - replay the window's :84-93 pin check on the filled copy;
  - send the corrected message back to this door.

**B2. The log entry says ruling 262 commits the closure of all four open ceilings, but its three closures reach only two of them.**
- Entry line 4 reads: "The hide by a writer's own flip, a forged or backdated INSERT, the app role's direct write of the chain, and the owner's DISABLE TRIGGER stay open, by name; ruling 262 commits their deployment-side closure, which the hand's docket carries as FOLD-ROLE-1."
- Ruling 262's selected option (`RULINGS_2026-10-13.md:13`) commits "the fold's own role, the chain closed to the app role, and the owner's DISABLE TRIGGER refused". That covers the chain write and the DISABLE TRIGGER.
- The 0131 header at `fcffe8192` gives the other two a different upgrade:
  - the hide's is "an `events.staging_id` link … — a later unit" (:108-111);
  - the forged or backdated INSERT's is "the producer's attribution checked at the boundary that stages it; not a table guard" (:127-128).
- "their" makes ruling 262 and FOLD-ROLE-1 the closure of all four. `session/HANDOFF_LOG.md` is the record every resuming hand reads. Its reader would take the hide and the forged INSERT as committed hardening, when the header owes them to other work. That is a claim beyond its evidence, §8's "widens a rule when it did not" class.
- The message (line 17) states the three closures exactly. The banner does not say "their" (A8).
- **Cure (the hand's wording):** for example, "…stay open, by name; ruling 262 commits the deployment-side closure of the last two (the fold under its own role, the chain closed to the app role, the owner's DISABLE TRIGGER refused), which the hand's docket carries as FOLD-ROLE-1; the hide and the forged INSERT are later work, as the header names it." The entry stays six lines. Then:
  - re-pin `PIN_LOGENTRY` (window :41) and the entry's SUMS row;
  - send the corrected entry back to this door.

## Advisory

- **A1. The window has no push-URL check. AC-10's window gained one after its doors asked, and this window should carry it before the gate.**
  - `scripts/land.sh:580` on main pushes with `git push -q -u origin "$BRANCH"` and checks no push URL itself, so the window's check would be the only one.
  - A `remote.origin.pushurl` or a `url.<x>.pushInsteadOf` rule passes the window's anchored `remote.origin.url` test today and sends the gate's push elsewhere.
  - **The exact cure**, inserted after :101. First hoist line 99's anchored pattern, unchanged, into a variable `ORIGIN_RE`, and test `[[ "$ORIGIN_URL" =~ $ORIGIN_RE ]]` (unquoted right side, so bash reads it as a regex). Then:
    ```
    PUSH_CFG="$(git config --get-all remote.origin.pushurl || true)"
    while IFS= read -r u; do [ -z "$u" ] || [[ "$u" =~ $ORIGIN_RE ]] || { echo "REFUSE: a configured push URL of origin is not the GitHub remote: $u"; exit 1; }; done <<< "$PUSH_CFG"
    [ -z "$(git config --get-regexp '^url\..*\.pushinsteadof$' || true)" ] || { echo "REFUSE: a pushInsteadOf rule would send the gate's push elsewhere"; exit 1; }
    PUSH_URLS="$(git remote get-url --push --all origin)"
    [ "$PUSH_URLS" = "$FETCH_URL" ] || { echo "REFUSE: origin's push URL(s) $PUSH_URLS are not its fetch URL $FETCH_URL"; exit 1; }
    ```
  - **Measured** in `<S>/5121/pushtest` with `pushcheck.sh` (these lines, `git -C` form), on four scratch repositories whose origin is the GitHub https URL:
    - a stand-in with `url.<bare>.insteadOf` gives `PASS` (push and fetch both resolve to the bare, so the dry runs and a throwaway real run still work);
    - `remote.origin.pushurl` set to a local path gives `REFUSE: a configured push URL …`;
    - a `pushInsteadOf` rule gives `REFUSE: a pushInsteadOf rule …`;
    - no rewrite gives `PASS`.
  - The same refusal holds in dry and real runs, matching the maker's choice for the fetch side.
  - Separately, on a real run the hand should read the output for :101's "rewritten by url.insteadOf" line, which is printed, not refused. Today this machine's global git config has no `insteadOf` or `pushInsteadOf` rule: `git config --global --get-regexp '^url\..*\.(pushinsteadof|insteadof)$'` exited 1.
- **A2. The doors README's :3, "The landing carries the reports its words cite", is true only of rounds 4 and 5.**
  - Its own :28 says the round 1–3 reports are not carried, and the message quotes two of them: 5102's round-1 B1 and its round-2 verdict.
  - Their verdicts are retrievable at the commit through the register entry that lands (tip register :760, :789, :812, :813), but the reports are not.
  - Suggest: "…carries the reports of rounds 4 and 5 and the banner door's; the round 1–3 reports its words quote are in the hand's checkout, and the register entry this landing carries records their verdicts."
  - AC-10's README :3 has the same line.
- **A3. The message's "Advisories, taken or left" omits door 5101's round-4 A1–A4 and door 5102's round-4 A1, while the doors README's :30 says "The landing message says which were taken".**
  - By the reports, 5101's round-4 A1 and A2 were cured in maker round 6 (`b170850df`).
  - Its A3, a count true at `35b4a07cf` and not at the tip, is left in the carried round-5 report, which is append-only.
  - Its A4 and 5102's round-4 A1, both the merged state, are answered by the window.
  - One clause in the message would make :30 true.
- **A4. The message mixes maker rounds and door rounds without saying which.**
  - "Round 3's … round 4's case-folded comparison" (line 19) and "round 6, the merge probe 86aa496fb" (line 52) are maker rounds.
  - "round 1, tip b394962ed … round 5, on fcffe8192" (lines 35–39) are door rounds: door round 4 is maker round 5.
  - The shas disambiguate, but "maker round" or "door round" at each use would spare a reader.
- **A5. `spine_app`'s DELETE and TRUNCATE never reach the triggers.**
  - The banner ("for `spine_app` and the owner alike … `staging_rows_are_kept` refuses … every DELETE, and `staging_never_truncated` refuses every TRUNCATE, each by its own name"), the message (lines 7–9) and the entry say the triggers hold for both roles.
  - But `spine_app`'s DELETE and TRUNCATE die by privilege first, SQLSTATE 42501. The header :63-64, the witness docstring, and its DELETE and TRUNCATE tests (`name=None, state="42501"`) say so.
  - "Each by its own name" is true for the owner. A parenthesis would make it exact.
- **A6. The window counts the trailing empty string as a changed line.**
  - In the :191-193 `change()`, `l[:1] in "+-"` is true for `""`, because the empty string is a substring of any string. So the :212 print says `72 lines` for `apply_harness.py`, whose `-U0` change is 71 lines.
  - Measured: "window rule: 72 strict rule: 71 empty strings counted: 1".
  - The `or not change(BASE0, TIP, p)` guard at :210 is therefore dead.
  - Fail-closed and harmless, because both sides carry the same `""`. Cure: `l[:1] in ("+", "-")`.
- **A7. The banner's "the register entry is 34" does not say that the heading reads `32 (provisional)`.**
  - The landed register will hold three `## 32 (provisional)` headings: HARDENER-1's, AC-10's and this one. This entry's number lives in its own :810 note.
  - The message and entry say "headed" or "numbered". The banner could say "entry 34 (headed 32 (provisional))".
- **A8. The banner's "Ruling 262 commits the deployment-side closure" follows the four ceilings without naming which ones it reaches.**
  - It is not false: it says "the deployment-side closure", ruling 262's own term. A reader may still take it to close all four.
  - Aligning it with B2's cure ("…of the last two") would make it exact.
- **A9. Rule 38 beyond the texts: the landed 0131 header and the witness docstring rest their "what was open" measurements on a report that is neither on main nor carried.**
  - The report is investigator 5099's `exchange/session-2026-10-11-claude/INV-STAGING-1-5099.md` (items 1, 4, 5; rows 1–8, 13, 22, 23, 33–37, 47; F2, F4, F6). `git ls-tree 659efeedd` finds it nowhere, and the window does not carry it.
  - The header also cites item 52 of `FOUNDER-BATCH-2026-10-11.md`. That file is on main, but main's copy has no item-52 mention (`git grep -c` exit 1). Ruling 262's line carries item 52's question.
  - HARDENER-1 carried its investigator's report (the model README's bullet beginning "The reports cite the investigator's and the maker's reports").
  - The texts do not cite 5099, so this is outside the banner's facts. Two ways to decide it:
    - carry it as an 11th record: CARRY_FIXED, a makers-README row, the counts 10 → 11 and 24 → 25, and "these ten" in the message;
    - name it for the next records landing.
  - The carried round-7 report's :58, "Item 52's batch file is not on main either", has B1's slip: the file is on main and only the item is not. It cannot be edited; no landing text repeats it.

## Could not verify

- **The real base.** Main after #329, R-1, MB-1 and AC-10 does not exist. I measured that AC-10's latest tip `dd03c699c` differs from the stand-in's `77b93485c` only in 0130 and its register entry (`git diff --name-only`). 0130's SQL from `BEGIN;` is equal there and its ALWAYS count is 3. R-1 and MB-1 I could not measure. The 1/4 hunk shape, the register prefix and the anchor on that base are the window's to prove, and it fails closed.
- **The dry runs, the real run and the controls.** I ran no window, dry run or module. I read the maker's captures against the code's print statements and did not reproduce them.
- **His word.** Rulings 262, 265 and 276 exist in the hand's rulings file, which I read in H and at #329's head. I read no GitHub artifact of his account, so under §4.7(8) his word is NOT ESTABLISHED beyond the hand's record.
- **Who wrote the 28 commits.** Their session trailers are of two sessions, 18 and 10 commits. That is consistent with maker 5100's rounds across sessions, by the reports. I did not establish more.
- **Shape comparison.** AC-10's banner-door report (`floors/DOOR-AC10-banner-5120.md`) did not exist at my read. I compared shape against door 5115's.
- **CI and the gate.** CI's Python 3.12 and the gate are outside my lane.

**Disclosures.**
- No walled path was opened. Every search was a `git grep` with the wall exclusions or a `grep` over named files.
- In the 2026-10-13 rulings file I printed line 13 whole: ruling 262's question and selected option, which are the hand's text and the operative clause. Of lines 7, 21 and 51 I printed only the first 160 characters, the question openings. Of main's batch file I printed only a count.
- One shell call's `echo ===` failed in zsh (`== not found`) after its first read printed. I re-ran the second read alone, and nothing else changed.
- The push test piped `bash` into `sed`, which hides the script's exit status. I read the outcomes from the printed PASS and REFUSE lines.
- One tool output of mine showed the trailer address. It is not reproduced here.
- Scratch kept under `<S>/5121/`: `sums14.py`, `piicheck.py`, `pii_main.py`, `sqltext_main.py`, `anchor.py`, `cites.py`, `sealed.py`, `wrap.py`, `banner-wrapped.txt`, `msg-filled.txt`, `check_landing.out`, `cl/evals/check_landing.py`, `register-tip.md`, `rulings-pr329.md`, `pushcheck.sh`, `pushtest/`, and `draft.txt` (this report, as checked by the guard: pii `[]`, 0 at-signs, no account-name path).

REFUSED
