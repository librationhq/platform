*Saved by the orchestrator from door 4745 (second records door on pull request 316)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4745: second records door on pull request 316 (records part 15 of 2026-09-30), head `e68edeae`

## Basis
- **Who I am.** Door 4745, Claude Opus 5.5, running at the extra-high effort my definition pins. The founder asked for high. I did not change the definition, and I note it here as instructed. I spawned no agent.
- **I made none of this landing.** I did not make its cut, message, copies, copy script, register note, RETRIEVABLE section or log line. I made none of the records it carries.
- **What I judged.** `librationhq/platform` PR 316, branch `claude/land-records-15-2026-09-30`.
  - Head `e68edeae4264d8dfe9084764056af62c533f7657`: one commit, authored and committed 2026-09-30T17:22:32+05:30.
  - Parent `aec4670ba83f7613a85f83a33628e2034ffa5c3e`. It equals W2's `origin/main` and the PR's base sha in the API.
  - Records pin `9062cac4dcdee72496cb83622ce54c2a269d7996` in C. C's HEAD at my read was `6be19d3e`.
- **What I read whole before judging.**
  - The standing brief r17 and my unit brief.
  - At the head: `exchange/THE_HANDOFF.md` §2, §3, §4.5–§4.7, §4.9 and §8 with §8.8; `exchange/TESTING_DOCTRINE.md`; `exchange/STANDING_AUTHORITY.md` rules 28 and 34–38.
  - In C at `822cd0bb`: rulings 150–156 (BATCH 8 and BATCH 9).
  - On `main`: the rulings file's sitting count and its time correction.
- **Door 4710.** I read its part-15 `REPORT.md` only after my own findings were formed. I did not read its `REPORT-FULL-READING.md`, which appeared in C's working tree at 18:23 IST.
- **What I ran.** All git reads went against W2's object store and C. I wrote only under `S/4745/`.
  - My own copy-comparison script (difflib) against the sources at the pin.
  - Byte-prefix checks in Python.
  - The head's `packages/spine/pii.py` over every added line and over every line of the 40 copies.
  - My own classifier of every run of 7 or more digits.
  - Lexical scans for walled paths, names, credentials and addresses.
  - A re-derivation of the RETRIEVABLE table from `git ls-tree -r -t` at the pin.
  - `evals/check_landing.py` in my own detached worktree at the head, since removed.
  - `gh api` GETs only.
- **Clock** (`date`): 18:09:04 IST at the start; 18:28:52 IST at closure.

## 1. Every added byte, read by me
- **What "read" means here.** I read every added line of all 43 paths by eye, in the Read tool, from folded scratch copies. Lines over 1,500 characters were split into continuation lines, so no byte was hidden by the viewer's line limit.
- **The six tails** (only the bytes after `main`'s prefix):
  - `DOCKET-2026-09-26.md`: 65 lines.
  - `PRESUMED_RULINGS.md`: PR-155 to PR-180, 209 lines.
  - `HANDOFF-2026-09-29-cut-c-performer.md`: CHECKPOINTs 5–7, 65 lines.
  - `CHECKER_CHANGES.md` note: 23 lines.
  - `RETRIEVABLE-2026-09-30.md` part-15 section: 49 lines.
  - `session/HANDOFF_LOG.md`: 2 lines.
- **The four new `exchange/` files, whole:** `HANDOFF-2026-09-30-landing-day-close.md` and `digests/2026-09-28-0900.md`, `2026-09-30-0900.md`, `2026-09-30-evening.md`.
- **The 33 evidence reports, whole:**
  - `DOOR-4708.md` and `INV-4705-LANDING-PLAN.md`;
  - `DOOR-4710.md` and `MAKER-4709.md`;
  - `LANDING-DOOR-4716.md` for parts 1–6 and 8, plus the two `-recheck.md` files;
  - `CI-DOOR-306`, `-307`, `-308`, `-309`, `-310`, `-312` and `-315`;
  - all 13 `LANDING-MAKER-4715*.md`.
- **Hold-close: none found.** No passage reads as vault strategy, business, internal deliberation or data governance, or as a person's data.
  - Every vault or walled-lane mention (31 vault hits, 30 walled hits) is a prohibition, a "0 paths touched" check or a scan count.
  - Examples: `DOOR-4708.md:392`, `HANDOFF-2026-09-30-landing-day-close.md:95`, `CI-DOOR-306.md:98`.
  - `DOOR-4710.md:50` and `MAKER-4709.md:34` cite `sheets/DEPLOY_RUNBOOK.md` §IV-A step 3 by path only. They say the same phrase stands on `main` in `infra/README.md`.
  - The only money figures are the CI door's "notional API cost" lines, for example `CI-DOOR-306.md:7`.
- **Person-data: none.**
  - The build machine's account name (the basename of `$HOME`, compared and never printed) appears 0 times in the added bytes, the message and the PR body.
  - The co-founder's name: its one form, derived from the memory files' names as `copy-report.py` derives it, appears 0 times.
  - Email-shaped tokens in the added bytes: 1, `door-4708@example.edu` (`DOOR-4708.md:204`), which is fictional.
  - The vendor no-reply address appears only in the commit's trailer paragraph, not in any file or the PR body.
- **Credentials: none.** `CI-DOOR-306.md:74` and `CI-DOOR-307.md:157` and `:214` state that fixture credential-shaped literals exist in a test module, as fact without value.
- **False statements.**
  - Door 4710's A2 is confirmed. It is my B1.
  - The first item of its A7 (PR 302 counted among the candidate's landings) is confirmed; it is my A4.
  - The second item of its A7 ("17 files") is not in this landing. A grep of the added bytes finds only an unrelated "885 added lines in 17 files".
  - I found others. Those in the hand's own new text are my B2; the looser ones are advisories.

## 2. The copies are the sources, and `main` is a byte-prefix
- **My method** (`S/4745/copycheck.py`, not door 4710's replay):
  - For each of the 40 rows of `S/4709/p15/map.tsv`, the source is `git show 9062cac4:<src>` in C and the landed copy is `git show e68edeae:<dst>` in W2.
  - Every non-equal difflib hunk is listed in `S/4745/copydiffs.txt`.
- **25 of 40 are byte-identical to their source:**
  - the four new `exchange/` files, at 20801, 16234, 10398 and 4870 bytes;
  - `PRESUMED_RULINGS.md` and the cut-c-performer note, each 506254 and 51058 bytes, equal to the pin whole;
  - 19 evidence files: `MAKER-4709`, the nine `LANDING-DOOR-4716*`, the seven `CI-DOOR-*`, `INV-4705` and `DOOR-4708`.
- **The other 15 differ only by the disclosed transforms.**
  - **The 13 maker-4715 reports.** Each gains one first-line "*Landed copy: …*" paragraph and a blank line. Each changed line differs only by an account-name path becoming `~` or `<user>`, or by the vendor no-reply address becoming the placeholder.
    - Account name: 18 occurrences in 13 files (2 in each of part 1, r2, r3, part 2 and part 2 r2; 1 in each of the other eight).
    - Address: 23 tokens in 11 files (3 in part 1; 2 in each of the other ten).
    - Each first line's counts match.
  - **`DOOR-4710.md`.** It gains a first-line disclosure. Source line 110 becomes head line 112, with one inserted U+00B7 and nothing else.
  - **The docket.** Its 65-line tail is one inserted disclosure paragraph, a blank line, and source lines 961–1023. They differ only at source line 1014, by one inserted U+00B7. The source has 1,023 lines and `main`'s copy has 964.
- **Byte-prefix** (Python `h[:len(b)] == b`): all six extended files are extensions of `main`.

  | File | Bytes added | Lines added |
  |---|---|---|
  | `CHECKER_CHANGES.md` | 3060 | 23 |
  | `DOCKET-2026-09-26.md` | 49636 | 65 |
  | cut-c-performer note | 12497 | 65 |
  | `PRESUMED_RULINGS.md` | 78581 | 209 |
  | `RETRIEVABLE-2026-09-30.md` | 8573 | 49 |
  | `session/HANDOFF_LOG.md` | 735 | 2 |

  Zero deletions (numstat: 8568 added, 0 deleted, 43 paths).
- **The script.**
  - The pin's `scripts/copy-report.py` has sha256 `195a7d66…`, the part-14 cure. C's `92bec3b6` copy has `c145ee4a…`.
  - `git diff 9062cac4 92bec3b6` shows only the phone kind: `_phone`, `_mark` and `count_phone`, and the two disclosure strings.
- **The guard.** `pii.non_fictional_pii` flags 0 of 11,400 lines of the 40 copies at the head, and 0 of the 8,611 lines of all added bytes.

## 3. The phone marking
- **Exactly two marked runs exist:** `DOOR-4710.md:112`, and the docket tail's line 56 (head line 1020). Each is 10 digits with the dot after the fifth.
- **Both are GitHub review ids.** I matched them against the API in Python without printing the digits.
  - The `DOOR-4710` run is the id of the only review on PR 302: `libration-door[bot]`, COMMENTED, commit `33f452df`, 2026-09-30T01:11:50Z.
  - The docket run is the id of the review on PR 313: `libration-door[bot]`, APPROVED, commit `d5a06693`, 08:55:46Z.
- **No other phone-shaped run exists in the added bytes, marked or unmarked.**
  - `pii.PHONE` finds 0 matches over all added lines.
  - My own classifier of every run of 7 or more digits finds no other bare 10-digit run.
  - The separated shapes it found are dates, branch names (`…-units-1-20-2026-09-30`), model ids (`claude-haiku-4-5-20251001`), "True n n" byte pairs, lists of rulings and token counts. None is a telephone number.
- **The script's design** (read in its diff): `_mark` marks every non-fictional `PHONE` hit, with no check that it is a machine number. I concur with door 4710's A1; it is my A1.

## 4. The message and the pull request
- **§4.7 (4) at creation.**
  - The title equals the subject (API).
  - The body equals the message minus its subject and trailer paragraph, plus one trailing newline (6,928 against 6,927 bytes; `body.rstrip('\n') == middle`). That is the form door 4716 accepted for #310, #312, #313 and #315.
  - Edit history is not established by me; see Could not verify.
- **Sentences checked true against the bytes, git or the API:**
  - "Cut from main aec4670b, whose push CI is green": run 36704090281, success, created 10:42:56Z.
  - The pin, the script and the precedent. `evidence/doors/banner-door-evidence3.md` is on `main`, with 12 marked runs of 5+5 digits.
  - Every size, line count and range: lines 961–1023; PR-155 to PR-180; CHECKPOINTs 5–7.
  - The three docket send lines (03:09:26Z, 10:47:00Z, and 2026-09-28 09:02:54 IST at docket line 424).
  - The evidence enumeration: 2 + 9 + 7 + 13 + 2 = 33.
  - Contract 4650 and bypass 4704's report are on `main`.
  - The redaction counts, 18/13, 23/11 and 2, and "0 flagged".
  - The register note's quotations and measurements:
    - A1, A2 and A7 are byte-equal to the carried L8 report's advisories.
    - `0002_sealed_store.sql:125`; `ADD CONSTRAINT card_scope` at 0003:29, 0120:69 and 0127:1878.
    - Entry 23's condition 1 at `CHECKER_CHANGES.md:404`.
    - The phrase occurs twice in `aec4670b`'s message and once in `47f862a4`'s.
    - The headings of `BYPASS-4679` and `DOOR-4678`.
    - The charge occurs 0 times in `BYPASS-4712` and once in `MAKER-4706`.
  - The RETRIEVABLE table: 37 rows, each object equal to `ls-tree` at the pin; my own extraction gives the same 37 paths.
  - The not-carried session-prepared citations of the nine landing messages and register entries 11–24: exactly contract 4650, 4704's report, the two drafts, the raw run records and `copy-report.py`. Entries 9 and 10 cite none.
  - The log line.
- **False:** "the founder has not allowed it" (B1).
- **Loose:** "302" (A4), "every path … cited" and "24 of the 41 files" (A2), and "do not align" (A9).
- **The five-line trailer paragraph.** `git interpret-trailers --parse` sees five trailers in one paragraph.
  - "rulings 89 100 125": 89 and 100 are in the 09-24 and 09-25 files, and 125 is in `RULINGS_2026-09-30.md` on `main`.
  - Records door 4710 did sign SAFE.
  - Fable 5.1 is the hand. The first `Claude-Session` line is the orchestrating session's id, which is in S's path.
  - Opus 5.5 is maker 4709. My own harness attribution carries the same `session_013AbZj4…` URL.
  - Nothing in it is shown false. That the two session lines name one session is not established (A5).

## 5. CI, from the raw API, read once after completion (18:11 IST)
- **`commits/e68edeae…/check-runs`: 11 runs.**

  | Check run | Status / conclusion |
  |---|---|
  | AI code review (advisory) | completed / success |
  | console witnesses (vitest) | completed / success |
  | shards 1–6 | completed / success |
  | **success-condition (the oracle)** | **completed / success**, 12:19:02Z |
  | **the deterministic checker** | **completed / success**, 11:55:43Z |
  | the door (libration-door) | completed / failure |

- **Branch protection's required contexts** are exactly those two, `strict: true`.
- **The CI door, verbatim** (its only review, `libration-door[bot]`, COMMENTED, 11:55:54Z, on `e68edeae`): "THE DOOR COULD NOT JUDGE … exit 2 — this is not a verdict and the workflow posts it as a COMMENT, never an APPROVE or a REQUEST_CHANGES. **Reason:** the diff is 1,147,667 bytes, over the 800,000-byte cap this door can read whole; it needs a door with a human hand".
- **The deterministic checker, re-run by me** in my own worktree at the head. `check_landing --base aec4670b --head e68edeae` exited 0 with "1 commit(s) 43 path(s)" and "✓ all five checks clean":
  - sealed set;
  - append-only (`fix_plan.md` untouched, log +2 −0);
  - trailers;
  - 0 digest claims;
  - person-data clean over 8,568 lines in 43 files.
- None of the 43 paths is among the sealed fifteen or walled.

## 6. My verdict for the merging hand
- **What "read" was for me:** every added line of every one of the 43 files, by eye, plus the mechanical checks above.
- **I refuse.** So ruling 155's second signature does not exist from this door on `e68edeae`.
- **Where I differ from door 4710:**
  - (a) Its A2 is a false sentence in the landing's own message at merge time, the species the hand closed #304 for. I block on it.
  - (b) It read the close-of-day handoff whole and did not flag the false figures in B2.
- **Where I concur:** its A1, A3, A5, A6 and A7 (my A1, A2, A5, A3 and A4). I extend its A6.

## What a person sees
No member or operator surface is touched. The people who read these bytes are the founder (the digests, the handoff) and the next resuming hand. The handoff note calls itself "the restore point"; its §2 table and "Counts, defined" line are what that reader would act on. B2's figures are wrong there.

## BLOCKING
**B1. The landing's own message (and the PR body, which carries the same paragraph) states a fact that events made false before the merge.** The message's "Not carried" paragraph says of door 4716's L7 report and PR 313's CI-door reviews: "the harness's guard refused the hand's save of both (…), and the founder has not allowed it". The commit is dated 17:22:32 IST. The founder's ruling 153 was answered at 17:30 IST and recorded in C at `61a18f7f`: "THE GUARD'S REFUSED SAVES MAY BE MADE BY ORDINARY MEANS, ONE AT A TIME", selected option "I save landing door 4716's L7 report and pull request 313's reviews into the record (they go to main with the next records part)". C's `92bec3b6` (17:33 IST) records "the three saves made". Merged as is, `main` carries a sentence the founder's ruling has overtaken. That is a false statement in something that lands. It is the species the hand closed #304 for ("one sentence events had made false") and that the handoff's own rule 2 names ("No sentence whose truth events can change"). The PR is open, so it can still be cured before merge. Door 4710 found the same sentence (its A2) and classed it advisory; I differ. **Cure (not commissioned by me):** re-cut part 15 from `main` with the sentence true now. Either carry the two saved files, which is the natural reading of ruling 153's "the next records part", or state that they follow in the next part, with ruling 153 named. Then re-door the new head with two checkers under ruling 155.

**B2. The hand's own records, landing on `main` for the first time in this PR, carry figures that are false of `main`'s bytes.** Each was false when written, not merely overtaken; this is the §3.3/§3.18 species. The precedent is records door 4515's refusals of #218 and #219 for false figures in carried docket lines. The five items in `HANDOFF-2026-09-30-landing-day-close.md` §1–§3 (they are also the "Counts, defined" the note offers a resuming hand):
- (a) **§2 table: "L3 … units 23–28" and "L4 … units 29–30".** `main`'s subjects are `f42d6527` "land: r16 units 23–25 …" and `6efd8538` "land: r16 units 26–30 …". The docket's own landed lines and door 4716's L3/L4 headings agree with the subjects.
- (b) **"Register entries on main: 24 — 1–10 before today, 11–16 by L1–L3 today".** `git log -S` shows entries 9, 10 and 11 were all added by `afa45e80` (L1, 2026-09-30); entry 8 is 2026-09-26. So 1–8 predate today and 9–16 came with L1–L3.
- (c) **"every landing declares `Landing-Basis: founder 2026-09-30 · ruling 122 …`".** This sits directly above a table whose first row is records part 14. `6192c2f3`'s parsed trailer reads `Landing-Basis: unattended · rulings 89 100 …`.
- (d) **§1: the ride-back branch "at `5e1e4c4f` (twelve commits over the witness tip `923b9b40` …)".** `git rev-list --count 923b9b40..5e1e4c4f` = 9, and `8e9a12da..5e1e4c4f` = 13. PR-180, in this same landing, says "thirteen".
- (e) **§3 item 3: "`exchange/CAPABILITY_LEDGER.md`, 213 rows on `main`".** The ledger on `main` is unchanged since `ac26388c` and carries its own generated `rows: 212` (line 105). The 09:00 digest also says 212.

The same landing's appended CHECKPOINT 5 (cut-c-performer note, tail line 36) says "nineteen new agents by id (4703–4721, 4713 unused)". That is 19 ids less the unused one, so 18 agents. The 09:00 digest counts the same way correctly: "sixteen … 4703 to 4719 with 4713 unused".

Two further sentences in the note are false of `main` as it will stand:
- §2's "121 evidence files" for L8: door 4716's words are "121 files: 120 under evidence/ and the contract".
- §3 item 2's "(records landings are under its cap)": this records landing is the CI door's 1,147,667-byte could-not-judge.

Door 4710 read the note whole and flagged none of these; I differ. The carried evidence reports are not held to this bar, since they are agents' words carried as evidence. The note and the checkpoints are the hand's own text. **Cure (not commissioned by me):** append a dated correction section to each note in C (append-only; nothing edited) naming each figure above with its source command. Carry both in the same re-cut as B1.

## Advisory
- **A1. The phone kind in the records copy tool is a person-data-guard bypass by construction** (concurring with door 4710's A1).
  - In this landing both marked runs are verified GitHub review ids and the tool is not carried, so nothing on `main` is weakened.
  - But `_mark` (C `92bec3b6`, sha256 `c145ee4a…`) marks every guard-refused phone-shaped run. It keeps every digit, turns check 5 green, and writes "here machine numbers such as a GitHub review id" unchecked.
  - Cure: mark only runs verified one by one (for example against the API) and listed by path, line and digest, and refuse any other. Whether that is an instrument change under ruling 64 is the hand's call.
- **A2. RETRIEVABLE's counts do not say what they count.**
  - "every path under `exchange/session-prepared-2026-09-25/` cited in the bytes records part 15 adds" misses 22 more paths cited in the `P/` shorthand. My extraction found 30 `P/` citations that resolve at the pin, 22 of them not rows. Examples: `P/doors/store-r7-integration-BYPASS-HAND.md`, `P/oracle-276fde73-20260930/capture.txt`.
  - "24 of the 41 files this landing adds to": the landing adds to 43 files. 41 is undefined; it is probably 43 less RETRIEVABLE and the log.
  - Define both in the next part. This concurs with door 4710's A3.
- **A3. Corrections the record says part 15 owes are neither carried nor said to be deferred.**
  - PR-179 (4), landing in this very PR, says door 4716's L8 advisories A1, A2, A4 and A7 (words), A3 (0127's stale first line) and A6 (the non-synthetic performer) "are owed to records part 15 as dated notes". Part 15 carries only A1, A2 and A7.
  - The docket's 14:39 IST line and the handoff's §3 item 2 list door 4716's L7 A1–A3 as owed. L7's A1 says the landed L7 register note overstates the deflection witness's readers.
  - PR-166 says L1's re-check A1 (ruling 28 paraphrased without its proviso) and A2 ("pushed at this landing") "are corrected in the next records part".
  - Say in the next part where each goes. This extends door 4710's A6.
- **A4. The message's "the whole r16 candidate reached main through pull requests 302, 305, …" includes 302, which is records part 14 and not r16 product** (concurring with door 4710's A7).
- **A5. The trailer paragraph names a session twice, in two shapes.** Neither line is shown false; that they name one session is not established. Settle one convention in §4.9 by the ordinary route (concurring with door 4710's A5).
- **A6. The landing's own basis names only records door 4710.**
  - Ruling 155 (17:42 IST, after the cut, not yet on `main`) requires two full-reading non-builder signatures. It is rightly not cited under rule 36.
  - The merge record, or the next records part, should name both signers and ruling 155 once it is on `main`. This also settles door 4710's A4 (the two readings of rule 28's proviso).
- **A7. Other loose figures in the hand's carried text.**
  - PR-176's "twelve commits over the witness base" is undefined: 13 over `8e9a12da`, 9 over `923b9b40`, 12 only over `2d168052`.
  - §2 of the handoff calls L3's two instruments and two accounts "three tools/ instruments"; PR-170 says two.
  - The 09:00 digest's "Opened as pull request 303 at 07:42 IST": the API gives created 02:13:33Z, 07:43:33 IST; the push was 07:42:45. This is a sent document, so correct it only by a dated line if at all.
- **A8. Stale state the next reader should expect.** By design, the note and digests carry state dated 16:18 IST: "On main the file runs to PR-154", "Nothing of it is on main yet", "Records part 15 … waits on item 2". After this merge they read stale. A dated line in the next part would help a resuming hand.
- **A9. "whose main copies are the longer and do not align with them"** (the message, on `MERGED_FLOORS_PROPOSAL.md`, `digests/2026-09-26-0900.md` and `digests/cost-ledger-2026-09-24.md`) is imprecise. Each pin copy is a byte-prefix of `main`'s (17221 of 18678, 20254 of 21739, 3469 of 18170); they align, and `main` is simply ahead.

## Could not verify
- **Whether the PR body was ever edited.** REST shows created 11:53:30Z and updated 11:55:55Z, one second after the CI door's review. Edit history needs GraphQL, a POST outside my GET-only letter. Door 4710 reports `lastEditedAt null` by GraphQL; that is its claim, not my measurement.
- **That the two `Claude-Session` lines name one session.**
- **Hold-close by paraphrase against the vault's actual content.** I never opened the vault or a walled lane. I judged every line by what it says (platform engineering record against strategy, business, deliberation or a person's data) and found none of the latter. A faithful paraphrase of walled content that reads as engineering would not be visible to me.
- **The co-founder-name check** covers only the one form derivable from the memory files' names.
- **The CI door's 1,147,667-byte figure.** My `git diff | wc -c` gives 1,147,753, a different rendering; I did not re-derive the door's figure.
- **Figures in the carried texts that no command of mine could re-derive:** capacity percentages, token and cost figures, run durations quoted from logs, and CHECKPOINT 5's resumption counts.
- **The internal claims of the 33 evidence reports.** They are carried as agents' words; I checked their fidelity to source, not their truth.
- **Door 4710's full reading.** Whether door 4710 has now read every byte is not established by me: its full-reading report exists in C and I did not read it.

## Closure
- **Worktree.** My only worktree, `S/4745/wt` (detached at `e68edeae`), was removed with `git -C W2 worktree remove`, exit 0. `worktree list` shows no 4745 entry.
  - Before removal, `status --porcelain --ignored` showed 1 line: an ignored `__pycache__` from importing `pii.py` without `-B`. It was removed with the worktree.
- **No container, volume or process of mine.** `docker ps -a --filter name=4745` shows 0.
- **Scratch is only under `S/4745/`:** my scripts, the extracted base, head, tail, `new/` and `read/` copies, `copydiffs.txt`, `src/`, and API JSON.
  - `copydiffs.txt` and `src/` hold unredacted source lines: the account name in paths, the vendor address, and the two unmarked review ids. None of it is printed in this report.
- **No push, merge, review, comment or edit** in W2, C or any worktree. Only `gh api` GETs.
- **Slips, disclosed:**
  - Two read-only commands began with `cd` inside a command chain (`cd "$D" 2>/dev/null;` and `cd /private/tmp 2>/dev/null;`), against the wall. All paths were absolute and nothing changed.
  - zsh read `$H:exchange` as a modifier once. The command failed harmlessly and I re-ran it with braces.
- **The harness refused none of my commands.**

REFUSED
