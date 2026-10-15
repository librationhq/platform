*Saved verbatim by the orchestrating hand from door 5137's SubagentHandback message (the records door on pull request #338, THE APPEALS, head 119ca7191 on base fafca3cf0: REFUSED; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 23:39 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed. The hand's classification: a refusal on the texts (two blocking findings — a retold refusal count beside a door's name; a universal carry claim two saved reads make false) with eight advisories.*

# DOOR 5137 — the records door on #338 (the appeals): head `119ca7191`, base main `fafca3cf0`

I am worker 5137. I built none of this and only reported. I wrote nothing in `<H>`, in `<C>`, in any capture or on GitHub: no fetch, no `gh` write, no container, and no module or test run.

Abbreviations:
- `<H>` is the hand's worktree.
- `<S>` is the session scratchpad.
- `<L>` is `<S>/4976/land`.
- `<C>` is `<L>/clone5`.

Every read of `<C>` used `git --git-dir=<C>/.git --no-optional-locks …`. My writes went only to `<S>/5137/`:
- an export of the commit's tree made with `git archive 119ca7191`, excluding the walled pathspecs (`ls … | grep -i 'sheets\|founder-lane\|sealed-lane\|DOSSIER\|ANSWERS'` printed nothing);
- my check scripts and two diffs.

All of it was deleted at close (`test -e` printed `deleted`).

## STATE

- **Clock (IST, `date`):** open `Thu Oct 15 23:10:53 IST 2026`, close `Thu Oct 15 23:36:33 IST 2026`.
- **`<C>`:**
  - HEAD `119ca7191c3b89c67d66ce0ef34ed6778f9e9c01` on `land-the-appeal-a-person-told-a-disposition-says-it-is-wrong`. Parent `fafca3cf05ba…`, one parent. Tree `4b43514ed6d7f841c1a151ab22546acd187f3534`.
  - Porcelain: `0` at close.
- **`<H>`:** tip `33b08c88f` at dispatch and `2b0d216bf` at close. The hand's own save moved it: "records: door 5154 (RUN-1) launched …". Porcelain `0` at close.
- **GitHub (reads):**
  - `branches/main` is `fafca3cf05ba1b347f7acb46300c9fe9c4bc96e5`.
  - `branches/claude/appeals-recut-4976` is `c51a506d1f5706796eff6d10c181aad4f39e77d8`.
- **Package digests (`shasum -a 256`):**
  - window `01a46c2963b73352…`, 444 lines;
  - filled message `<L>/filled/msg-r17c-r4-fafca3cf0.txt` `41f4c95a9bf81e3e…`;
  - SUMS `e30387604850f841`.
  - `.r17b.sh` differs from the window only at `52c52` (`PIN_README_DOORS` `d334378a…` → `e92f2ecd…`).

## 1. The commit's content

- `git show --stat 119ca7191` gives "74 files changed, 10711 insertions(+), 102 deletions(-)".
- The window's real run (`realrun-r17c-fafca3cf0.txt`):
  - "staged: 72 paths = 27 branch-side + 45 carried records; no sealed path; the working tree equals the index";
  - "fix_plan: +85 -0   log: +6 -0";
  - "residue: 74 lines".
- **The split, by `diff --name-status --no-renames fafca3cf0 119ca7191`:**
  - **27 branch-side paths:** 5 A (`appeal.py`, `0132_…sql`, `test_appeals.py`, `ReportPage.test.tsx`, `exchange/SHEET-DRAFTS.md`) and 22 M.
  - **45 carried paths:** `30 A evidence/doors/appeals-2026-10-13` (29 reports and the README) and `15 A evidence/makers/appeals-2026-10-13` (14 reports and the README).
  - **The two edits:** `fix_plan.md` +85 −0 and `session/HANDOFF_LOG.md` +6 −0.
  - 27 + 45 + 2 = 74.
- **Nothing walled, captured or sealed.** `grep -c -E` over the 74 names, for every walled pattern, `evidence/captures/`, the 12 `SEALED` paths read by `ast` from main's `tools/session.py`, and `1_Vision.md`/`CAMPAIGN_CONTRACT.md`, printed `0`.
- **The gate capture** `land-capture-appeals-2.txt` shows:
  - `:5` "74 dirty path(s)";
  - `:81` and `:681` BINDING HOLDS;
  - `:85` "index tree 4b43514ed6d7f841c1a151ab22546acd187f3534", which equals the commit's tree;
  - `:680` "== RESULT: GREEN ✅ ==";
  - `:743` `pull/338`.

## 2. The doored files are the doored bytes

- **Per-path blob comparison** of the commit against `c51a506d1`, main and `db89321a7`:
  - 22 paths equal the tip's blob.
  - 5 paths differ: the 3 resolved (`ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md`, `tools/stranger_sources.json`) and the 2 clean merges (`test_damper.py`, `test_human_act_actor.py`).
  - The 2 clean merges carry both sides' patches line for line: `main-side patch carried: True tip-side patch carried: True` for each.
  - `handoff.py` is the tip's blob (main == MB-1 for it), so no resolution touches it in this landing.
- **The register:**
  - "commit starts with main reg: True";
  - "tail == tip addition: True tail lines 813 bytes 93613";
  - main 326,064 bytes and 1,371 lines;
  - "MB-1 addition count in commit reg: 1 lines 203";
  - main's register ends with MB-1's addition: "True | bytes after: 0".
- **The map:** `python3 -I <export>/tools/archmap.py --check` printed "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration", exit=0.
- **The contract:**
  - Journeys 1 and 5 come from the tip; journeys 3 and 4 come from main (AC-10's `4de20a160`).
  - Each digest equals `shasum -a 256` of the file at the commit (`754072608c3c…`, `01591afc7dd4…`, `0d02dd2609c9…`, `58cf8c9fb3ed…`).
- **The migration:**
  - `0132_the_appeal_count_has_an_index.sql` is the tip's blob `b1d8422ea`, its first line "-- 0132 — THE APPEAL COUNT HAS AN INDEX (ruling 252, the appeal; maker 4976)."
  - The corpus is 132 migrations. ALWAYS totals 112: 107 through 0129, 0130 3, 0131 2, 0132 0. The literals at `test_migrations.py:1956` (112) and `:1962` (64) agree.
- **The 43 carried reports:** "fixed rows: 42, equal to H and to their pin: 42, mismatched: 0". The signing banner report equals `<H>` too: "banner door r4 equal: True 48ae8c36bceeac8e last line: SAFE". The two restorations are compared as their restored files.
- **The READMEs:**
  - The doors README equals its template (`e92f2ecdd450ce76`) with its two fills: True. Committed sha16 `00add2a17580651c`.
  - The makers README equals its template `bba34d2207eeb462`: True.
- **The banner:**
  - The inserted block equals the window's wrap of `banner-appeals.txt` (`15cb454f77a15e5b`) with its fill: True.
  - The block is 85 lines (84 + 1 blank), the longest 78.
  - It sits directly under the anchor (anchor line 17) and above "> **⟢ 2026-10-15 · THE RULINGS OF 2026-10-14 JOIN MAIN (RULINGS-2).** WHAT IT".
  - Outside the block, main's file is unchanged: True.
- **The entry:** the log equals main's log plus `log-entry-landing-appeals.txt` (`3371a0e1501595dd`): True. It is 6 lines, appended after line 1651.
- **The message:**
  - The raw commit object's message (`cat-file commit`) equals the filled message: True, 25,240 bytes.
  - `git log -1 --format=%B` gives 25,241 bytes, one trailing `\n` more, which `%B` adds.
  - Mapped back, the unfilled sha256 is `d483177778fa5b40…`, which equals `PIN_MSG`.

## 3. The banner, the message and the entry, against the bytes

**Reproduced:**
- **Counts:**
  - `rev-list --count`: a2eed0dfb..c51a506d1 = 106 with 0 merges; ..db89321a7 = 23; db89321a7..c51a506d1 = 83.
  - The numstat sums:
    - a2eed0dfb..c51a506d1: 48 files, A=26 M=22, +9949 −221;
    - db89321a7..c51a506d1: 27 files, A=5 M=22, +4344 −102;
    - MB-1: 30 files, A=21 M=9;
    - 051965c62: +9862 −221;
    - 051965c62..c51a506d1: +88 −1;
    - 051965c62..edc2b102a: +77;
    - edc2b102a..9d049f2f6: +8 −0;
    - 9d049f2f6..c51a506d1: +3 −1.
  - Every one of the 27 per-file pairs in message line 5 matches numstat.
  - `comm -12` of MB-1's 30 and the appeals' 27 gives exactly the nine named.
  - MB-1's 30 are all in `f3ed1644b` (missing: 0).
- **The cure:** `app.py:645–647` holds the comment, `req = request` and `await req.body()`.
- **Code claims, by symbol:**
  - `appeal.py`'s first line;
  - `test_appeals.py`'s opening and its END-TO-END VERDICT; `def test` count 42;
  - `receipt_door.py`'s and `test_member_door.py`'s first lines;
  - `deflection_page`'s docstring;
  - the member door's 20-word assert at `test_member_door.py:670–672`;
  - `CONTEST_RECEIVED`/`CONTEST_QUEUED`;
  - the six named ceilings in `appeal.py`'s docstring, matching message lines 13–18.
- **Contract rounds:** journey-1/5 digests at each round's tip move at 758fafd42, 8a8d15817, 3a45ca946, 39f4e7ac6 and 82fb510fa only. That is exactly "rounds 1 and 2 … rounds 5b to 7".
- **Door 5064's ruling-123 answer:** `grep -c 'RULING 123: NO'` is 0 in its rounds 2–3 and ≥2 from b-r4 (unit round 5b). Door 5063 signs journey 1 at `a-r6-5063.md:71` and journey 5 at `a-r4-5063.md:104`.
- **The ledger:** main's `CAPABILITY_LEDGER.md` cites `route:GET /api/reports/{report_id}`: False. The commit does not touch the ledger.
- **Entry number 36:** `STATE-2026-10-11.md:1729` (in `<H>`) names "the appeals 36". Main's copy of that file is 427 lines (`git show fafca3cf0:… | wc -l`), so "a line main's copy … predates" is true.
- **The basis and every cited line:** each of the 22 cited lines opens as described on main `fafca3cf0`, for example `:73` "**Ruling 252 — the appeals journey: the minimal appeals path is built in Phase 1.**", `10-13:21` "**265 — Item 42, …", `:51` "**276 — Ruling 265's reach.**" and `09-12:262` "## 13. THE AUTHORITY THAT REPLACES IT …". The 10-13 file's sha256 is `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b`.
- **Rule 36:** the basis carries 252, 13, and 265/276 as the delegation, and no other ruling ≥259.
- **Ruling 241:** the one founder span in the texts is 252's option label in the basis, verbatim "Yes: the minimal appeals path in Phase 1". The continuation is unquoted.
  - The brief mentions "register rows the hand redacted in the appeals' freezes". The three texts name no redaction, and the appeals' 813 register lines hold none (`grep -i '241\|redact\|withheld'` found only an unrelated line). I found nothing of that kind to judge.
- **Cut descriptors:** README row 44's "as maker 4976's round 14 left it" is the refused read's history. Row 45 is round-free. No text names an earlier cut as the one that lands.
- **Not reproducible by me:** see Could not verify.
- **Two shortfalls:** the carry sentences fail (B2), and one door account fails (B1).

## 4. Refusal accounts, against each door's own text

Each quoted string was found verbatim at its line by a script over the commit's copies; the hits match door 5123's round-1 table:
- 5011 B1 `:138`.
- 5012 B1 `:9`.
- 5050 B1 `:119`.
- 5063 restored: verdict `:7`, B1 bullet `:8`.
- 5064 restored: verdict `:7`, B1 `:146`.
- 5063 r6: `:7` and `:119`.
- 5064 r6: `:7`.
- banner 5123 r1: heading `:3`, B1 `:221`, B2 `:241`.
- The eight carried refusals end REFUSED, by `CARRY_FIXED`'s pinned last lines.

**One account is not in its door's words.** In message line 40, "door 5011, ordinary (DOOR-APPEALS-a-ordinary.md), REFUSED on four blocking findings": the string `four blocking findings` gave 0 hits in door 5011's report. That report has no verdict sentence; its last line is `REFUSED` (`:257`). See B1.

## 5. The trailers

- `git interpret-trailers --parse` over the commit's message gives `Landing-Basis`, `Claude-Session` and `Co-Authored-By`. They are message lines 74–76, contiguous, after the blank line 73.
- The `Claude-Session` value is `https://claude.ai/code/session_01YU286HZGotaSPXtW4kmAR3`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/evals/check_landing.py --message <filled message>` printed "founder 2026-10-11 · ruling 252 (exchange/RULINGS_2026-10-11.md:73 — "Yes: the minimal appeals path in Phase 1": … and the basis declared here" and `exit=0`. That `check_landing.py` is the commit's copy; the commit leaves it unchanged, so it is main's.

## 6. Rule 38

- Every door or maker report the five texts name is carried in this commit (the path census over the five texts).
- **Cited and neither carried nor on main:**
  - `STATE-2026-10-11.md:1729`: the text says so.
  - The first gate's capture: the text rests on the carried banner report's quotation of it, which is said.
  - Maker round 16's report: "its report is not carried", said.
  - Maker rounds 17 and 17b: uncited, and missing from the makers README's "Not carried" list (A5).
  - The resolver, the window and SUMS: package tools, not reports, and not named as evidence.
  - The probe commits `d28928c9f`/`86aa496fb`: not in `<C>`; the claims rest on carried reports.
  - The hand's landing rounds: none cited.
- **The landing rests on no uncarried report.** But the texts also claim the universal "every door report on this unit is carried", and that is false (B2).

## 7. One PR open; body; status

- `gh pr list --state open --json number,title` gives `[{"number":338,…}]`, #338 alone.
- **Body:** `gh pr view 338 --json body` equals the message minus its subject line and blank, modulo the trailing newline (`rstrip-equal (minus subject): True`). The title equals the subject.
- `mergeStateStatus`: `BLOCKED` at 23:26, `UNSTABLE` at 23:36:19.
- **Reviews:** exactly one, `libration-door:COMMENTED` on `119ca7191`, the CI door's could-not-judge (copied in item 8).
- **Branch protection (read):** `{"checks":["success-condition (the oracle)","the deterministic checker"],"reviews":0}`.

## 8. The check runs by the raw API

At 23:36:13 IST, sorted, **11 runs**: 10 `completed | success` and 1 `completed | failure`. None was in progress at my close.

```
AI code review (advisory) | completed | success
console witnesses (vitest) | completed | success
shard 1 of 6 | completed | success
shard 2 of 6 | completed | success
shard 3 of 6 | completed | success
shard 4 of 6 | completed | success
shard 5 of 6 | completed | success
shard 6 of 6 | completed | success
success-condition (the oracle) | completed | success
the deterministic checker | completed | success
the door (libration-door) | completed | failure
```

The oracle completed at `2026-10-15T18:05:34Z` (23:35:34 IST).

**The CI door's review, verbatim:**

> **libration-door — records door, exit 2 → COMMENT** … ## THE DOOR COULD NOT JUDGE … exit 2 — this is not a verdict and the workflow posts it as a COMMENT, never an APPROVE or a REQUEST_CHANGES. **Reason:** the diff is 975,217 bytes, over the 800,000-byte cap this door can read whole; it needs a door with a human hand

That is a **could-not-judge** under ruling 28, never an approval.

My diff measures were:
- `gh pr diff 338 | wc -c` gave 974,299;
- `git diff fafca3cf0 119ca7191 | wc -c` gave 975,365.

## 9. Fictional data and the guard

- **The guard used:** `pii.py` has blob `f1fca34ef766…` at both main and the commit.
- **Over the commit's added lines:** `non_fictional_pii` per line of the 10,711 added lines found one `email` hit, which is the trailer address in the carried round-13 maker report, so 0 kinds net. Over the joined text: raw `['email']`, net `[]`.
- **The message:** raw `['email']`, net `[]`; "@" on line 76 only.
- **SSH-remote spellings:** 0. The one GitHub-SSH-shaped substring is a regex with an escaped dot in the round-13 maker report, quoting the window's origin pattern. It is not a remote spelling.
- **The account name (counted, never printed):** 21 occurrences in 16 carried files:
  - door 5013's and door 5051's reports, once each;
  - 19 in the 14 maker reports.
  - It appears 0 times outside `evidence/`.
  - 287 files under `evidence/` carry it at `89416c7b7`. Both READMEs' disclosures are exact.

## 10. The clone and the host

- `<C>` porcelain 0, HEAD `119ca7191`. `<H>` porcelain 0.
- Nothing of the hand's was touched or deleted. My scratch is deleted.

## BLOCKING

**B1. Message line 40 retells door 5011's refusal with a count in the hand's words beside the door's name and its report's path: "door 5011, ordinary (DOOR-APPEALS-a-ordinary.md), REFUSED on four blocking findings, its B1 "…"".**
- **The evidence:**
  - Door 5011's report holds no such words: `grep -n -i 'four\|blocking'` finds only `## BLOCKING` (`:136`) and unrelated lines.
  - It has no verdict sentence, and its last line is the bare `REFUSED` (`:257`).
  - The count is the hand's tally of its headings B1–B4 (`:138`, `:158`, `:170`, `:184`).
- **The rule:** the hand's rule (`STATE-2026-10-11.md:1830`, binding the banner, the message and the entry) is "beside a door's name and its report's path, the only words about a refusal are its heading verbatim; no count, scope or summary ("on one sentence", "two findings")". §4.7(3) requires the account to be copied from the door's own text.
- **The same count rides the carried doors README** at `:48`, "door 5011 on round 1, on four blocking findings". Records door 5135 refused #333 and door 5120 refused AC-10 on this class.
- **Two sentences that are untrue while line 40 stands:**
  - the entry's "The landing message carries … every refusal in its door's own words";
  - the banner's "The landing message quotes every refusal from its door's own report", only in part.
- **History:** banner door 5123's round 1 saw the phrase and judged it "a true count" (`DOOR-APPEALS-banner-5123.md:114`). That was at 02:41–03:01 on 2026-10-14, before the hand's rule (04:13). Rounds 2–4 checked only that the doors block was byte-identical.
- **The cure is the orchestrator's to dispatch:** the bare `REFUSED` with the B1 quote (or the four B headings verbatim) at message line 40 and README `:48`, then a banner-door read of the delta.

**B2. The texts say every door report on this unit is carried, and two are not.**
- **Where the claim is made:**
  - The banner: "Under rule 38 every door report on this unit, twenty-eight with the refusals, the banner door's refused first read and …, is carried in that directory with the banner door's signing report".
  - The entry: "every door report on this unit (28, … the banner door's refused first read …) and the banner door's signing report are carried".
  - Message line 52: "every door report on this unit that the hand saved there, 28 files, …".
  - The carried doors README `:3`: "here that is every door report on this unit".
- **Why it is false by the texts' own count:**
  - The texts count the banner door's first read among the "door reports on this unit".
  - The hand saved four banner-door reads on this unit at `exchange/session-2026-10-11-claude/appeals/`: `ls` shows 31 `DOOR-APPEALS-*` files there.
  - The commit carries 29 of them.
  - `DOOR-APPEALS-banner-r2-5123.md` (round 2, last line `SAFE`) and `DOOR-APPEALS-banner-r3-5123.md` (round 3, last line `SAFE`) are door 5123's reads of this landing package and are carried in neither this commit nor on main.
  - No banner, message or entry sentence says so. Only the carried round-4 report's body says "That report is saved in `<A>` and is not carried".
- **Why it happened:** the universal was true on 2026-10-14, when round 2 was to be the window's `BANNER_DOOR`. It became false when rounds 3 and 4 were saved on 2026-10-15 and round 4 took the carry.
- **This is the shape the hand itself named** "a treadmill of the package's own making" when door 5133 refused J6 on it ("B2. The texts say every door report on this unit is carried, but door 5133's round 2 is saved at `J` and is not carried.", `STATE-2026-10-11.md:1924`). It is also the brief's "false carried claim in a carried record".
- **The cure is the orchestrator's:** carry the two reports as fixed rows (45 → 47), or scope the four sentences and name the two as saved and not carried, as MB-1's landed entry does.

## Advisory

- **A1. Rulings 286, 287 and 279/290 of 2026-10-14 are on main at this base and are not applied here. The texts and READMEs present two of his answered items as open.**
  - **Ruling 286** (`RULINGS_2026-10-14.md:31`, item 9) selected "Branch headings stay as the makers wrote them; the engine reads main's register at the real run and assigns the next number; the texts never carry a typed number." The texts carry a typed "36", and say item 9 "is put to the founder". The hand's transition rule (`STATE-2026-10-11.md:1933`) and records door 5145's A5 (`:1970`, put to his digest) cover the reach question.
  - **Ruling 287** (item 11, "Redact mechanically at carry") is not applied to this carry: 21 occurrences remain (item 9). Both READMEs still say "whether it stays is the founder's, batch item 11" (doors `:71`, makers `:40`). The hand applied 287 to MB-1's carried copies at its re-cut (`:1970`) but not to the appeals', which were re-cut in rounds 16–17b. This is a fork for him, not mine to decide.
  - **Ruling 279** (the code PR carries only the signing door's and the final maker's reports) is the remedy for the cap overrun item 8 records.
- **A2. The sealed oracle's judgment-invariants waiver now carries a false premise.** `evals/run_evals.py:155–160` reads "No adverse-judgment surface exists in this repo yet: no authority-citation field, no bounds-check, no appeal path, … The waiver lifts in the act that builds that surface".
  - This commit builds the first appeal path a person can use.
  - Whether a person's contest of a human disposition is the surface that lifts the waiver is the founder's call (the file is sealed).
  - No text, door report or state line on the unit names it (`grep` for "judgment-invariants"/"no appeal path" over `appeals/`, STATE and the rulings: 0).
- **A3. The code puts a compression of ruling 261 in quotation marks as his selection.** "as selected: "the receipt proves the contest; her link may file one"" appears at `app.py:618–619`, `receipt_door.py:40–41` and `test_appeals.py:456–457`, and journey 1 quotes the same words beside "ruling 261" at `:243–244` and `:349`.
  - His selected option is "Yes to both (Recommended)" (`RULINGS_2026-10-13.md:11`).
  - The phrase is the hand's STATE summary (`:1182`). The register is honest ("this round reads it as", `CHECKER_CHANGES.md:1805`).
  - This is the errors-ledger class of quotation marks around a compression. It is doored code, for a later cure (journey 1 re-binds the contract).
  - Under the brief's 241 standard (operative clauses), ruling 263's verbatim label and 252's basis clause in code are lawful.
- **A4. The doors README's authorship line is no longer exact.** `:3` says "Written by maker 4976 on 2026-10-14".
  - Maker round 16 edited `:5` and `:64` on 2026-10-15, and the hand edited the `:45` cell itself.
  - That disclosure (`STATE-2026-10-11.md:1996`) is true, and maker ≠ checker held: door 5123's round 4 read `45c45` (its `:60`).
  - But the disclosure is in `<H>` only. It is neither carried nor on main.
- **A5. The makers README's "Not carried: maker 4976's reports of rounds 14 to 16" (`:38`) omits rounds 17 and 17b.** Both are saved at `appeals/` and not carried. The list is incomplete, not false.
- **A6. Message line 62 says door 5063's round-10 A1 "stands until MB-1 lands".** MB-1 is on main at this base, and the window's real run measured the outcome ("conflicted: ARCHITECTURE_MAP.md tools/stranger_sources.json"). The tense is stale.
- **A7. The banner head and the entry heading are dated 2026-10-13.** The entry is appended after two 2026-10-15 entries, and the commit is dated "2026-10-15 23:08:24 +0530". AC-10 (dated 10-13, landed `4de20a160` on 10-14) and STAGING-1 (dated 10-14, landed `35ce008d8` on 10-15) are the precedent. MB-1 re-pinned its date to the landing day.
- **A8. Message line 49's "maker 4976's round 15 cured both" names the cure in the hand's words.** The carried round-4 report supports it ("Both sentences were cured clause by clause"). The README's `:52` "each on one" compresses doors 5063's and 5064's round-6 verdict lines rather than copying them. Both should be re-read under the hand's rule when B1 is cured.

## Could not verify

- **The restored bytes.** I could not verify that `DOOR-APPEALS-a-over-round3-5063-RESTORED.md` and `DOOR-APPEALS-b-r3-refused-5064.md` equal their doors' transcripts, which were not reachable to me.
  - Their first lines disclose the restoration, its source and the overwrite.
  - The hand's record corroborates both (`STATE-2026-10-11.md:1104`, `:1796`).
  - The texts name both restorations.
- **The real-base plain merge** ("eight files conflict", message line 7). The brief forbids `merge-tree`. It rests on the carried round-4 report, `:98`.
- **"No other door read c51a506d1."** This rests on door 5123's search of `<A>`. I did not establish the absence myself.
- **The probe commits `d28928c9f` and `86aa496fb`** are not in `<C>`. Every run on them rests on carried door and maker reports.
- **"The appeals' own 83 by maker 4976."** Git shows one configured author on all 83 and four distinct `Claude-Session` values. The maker attribution rests on the maker's reports.
- **The full oracle, by my own run.** I read the gate capture and the CI runs; I ran no module.
- **The CI door's served model (§4.7(7)).** It exited 2 with no meta line.

REFUSED
