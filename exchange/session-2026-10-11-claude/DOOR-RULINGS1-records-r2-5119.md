*Saved verbatim by the orchestrating hand from door 5119's round-2 SubagentHandback message (DOOR-RULINGS1-records round 2 on PR #329, head `1491467f2`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 22:03 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. This report is carried by the next records landing, as rule 38's precedent has it.*

# DOOR 5119, round 2: records door on PR #329 (RULINGS-1 re-land), head `1491467f2`, base `659efeedd`

## Summary

#329 cures both blocking findings that stopped #328, mine and the CI door's, and every advisory from both reviews. Every byte, quotation and claim I checked holds. I find nothing blocking, so my verdict is SAFE.

**#329 cannot merge yet under §4.6, for reasons outside the records:**
- The CI door could not judge. It posted a `COMMENTED` review ("exit 2 → COMMENT") and its check run is `failure`.
- Six shards were still running at my close. The oracle and AI-review runs had not appeared.

## STATE

- **Clock (IST, from `date`):** open 21:54:41; first check-run read 21:59:37; close 22:01:32.
- **clone2** (`<S>/rulings1-land/clone2`):
  - HEAD `1491467f2e4d7ad2b79d1f7c4f36e631d830a384`, parent `659efeedd75dd62cc3b7788e26a494ca2550ed14`;
  - `status --porcelain --untracked-files=all` was empty at open and at close;
  - `find -newer land-capture-rulings1-r2.txt` returns only `.git` itself;
  - origin is `https://github.com/librationhq/platform.git`.
- **GitHub `main`:** `gh api …/commits/main` → `659efeedd75dd62cc3b7788e26a494ca2550ed14`.
- **What I wrote:** nothing in H, the clone or `gh`, and no fetch. My scratch is `<S>/5119/r2/` only:
  - `bytes_check.py`, `spans.py`, `pii_scan.py`;
  - `check_landing.out`, `trailers.out`, `pr-body.txt`, `review-329.md`, `homepath-files.txt`.
- **The capture** (`land-capture-rulings1-r2.txt`, 628 lines, sha256 `684a50b5…`):
  - one run; it stages 6 paths (:6–13);
  - `BINDING HOLDS` at :14 and :599;
  - `== RESULT: GREEN ✅ ==` at :598;
  - index tree `82ed1985519267c2102ccdc6a3510b98a009c36a` (:18), which equals `git rev-parse HEAD^{tree}`;
  - the PR URL `…/pull/329` at :615;
  - "This gate ran Python 3.14.3" at :618; `gate exit 0 at 21:53:33`.
- **The refused first attempt** (`…-r2-refused-branch.txt`, 21 lines) stopped at step 3b ("origin already carries a branch …") before any commit. #328's capture is still `21d84711…`, the same as in my round 1.

## Items 1–11

**1. Content: HOLDS.**
- `git diff --name-status --no-renames 659efeedd HEAD` gives exactly six paths:
  - `A` for the r4 report, the r5 report, `README.md` and `exchange/RULINGS_2026-10-13.md`;
  - `M` for `fix_plan.md` and `session/HANDOFF_LOG.md`.
- `--numstat` → `143 0`, `181 0`, `36 0`, `61 0`, `108 0`, `6 0`. There are no deletions.
- No walled or sealed path is touched.
- `fix_plan.md` has one hunk, `@@ -18,0 +19,108 @@`, directly under the `## Now` anchor and above HARDENER-1's banner.

**2. Doored bytes = landed bytes (door 5115's round-5 table): HOLDS.** From `bytes_check.py`:
- **Payload:** sha256 `475970897b525c61…8a6b`, 61 lines, 22,582 bytes; "payload == H file: True".
- **Banner file:** `09d696b9…8c6b`, 1 newline, 7,630 bytes, one placeholder.
- **The wrap:** "HEAD fix_plan == base with wrapped filled banner under anchor: True".
- **The inserted block, extracted two ways:**
  - from my own re-wrap: 108 lines, 7,897 bytes, sha `e59ed16750b15cadcae9340deaadfaadb8b4d6ad84384b61490c0763d6875360`;
  - independently, from the commit's diff of `fix_plan.md`: 108 lines, 7,897 bytes, the same sha `e59ed16750b15cad…`.
  - That is 107 banner lines, the longest 78. "unwrapped == banner text with fill: True".
- **Log:** the entry is `5d13f5d2…42e8`, 6 newlines; "HEAD log == base + entry: True".
- **Message:** `3ace3244…44f9`, 11,359 bytes; "commit message == file: True".
- **README:** the commit's README is `ce82fa3a…dc07`; "== package README: True".
- **The two carried reports:**
  - `DOOR-RULINGS1-banner-r4-5115.md` (143 lines, `96cc9523…`) and `…r5-5115.md` (181 lines, `f9084744…`) each equal H's save of the same name ("== H save: True"), and each ends `SAFE`;
  - the window's sha (`c1bce7bc…`) equals r5's table.

**3. Banner facts, sentence by sentence.**
- Every claim in my round-1 table, rows 1–21, still holds: the payload is unchanged, and so are those sentences.
- **New or changed sentences:**
  - **"One rulings file … under rule 38, the banner door's two reports with a README":** ✓, six paths.
  - **Line 57's disclosure clause:**
    - `payload:57` contains "lands it on main under ruling 275";
    - line 61's items (1)–(5) do not reach it;
    - R-1's `free-tree-window-r1-5.cure5c.sh` (sha `a5612d0890353e67…`) pins the payload at line 49;
    - door 5026's `DOOR-R1-fresh-r5c-5026.md` ends `SAFE` and names `a5612d08…` (its :5 and :69).
  - **The round-1, round-2, HOLD and round-3 accounts:** see (a) below.
  - **"#328 … closed unmerged at 19:24 IST":** `gh pr view 328 --json state,closedAt,mergedAt` → `CLOSED`, `2026-10-13T13:54:03Z` (19:24:03 IST), `mergedAt` null.
  - **"(`exchange/STANDING_AUTHORITY.md:158`)":** at `659efeedd`, :158 opens "**38 · EVIDENCE A LANDING RESTS ON MUST BE RETRIEVABLE — HAND.**".
  - **"its refusal binds … its approval gates nothing (`START_HERE.md:136-137`)":** at base, :136–137 read "A door's APPROVE is not a gate; a door's REFUSAL binds the hand that merges."
  - **"Both are byte-equal to the hand's saves":** ✓, item 2.
  - **"Not on main":** `ls-tree -r HEAD -- exchange/session-2026-10-11-claude/` lists only the four files main already had. None of the cited door reports, nor `DOOR-CI-328…`, is among them.
  - **"Neither has landed":** `main` is unmoved at `659efeedd`.

**4. Accounts of other doors' refusals: HOLDS.**
- `spans.py` extracted every quoted span (curly first, then straight) and found each one verbatim at its source:
  - banner: 2 curly + 14 straight, all found;
  - message: 2 + 16, all found. The 2 straight `"@"` are the maker's own literal;
  - log: 2 + 13, all found;
  - README: 0.
- Source lines:
  - `DOOR-MB1-banner-5113.md:122`, the heading and the body sentence;
  - `DOOR-RULINGS1-banner-5115.md:109`, B3's heading with its "B3." label;
  - `DOOR-RULINGS1-banner-r2-5115.md:76`;
  - `STATE-2026-10-11.md:1537` and `:1543`;
  - `DOOR-CI-328-libration-door.md:80` and `:90`;
  - my own `DOOR-RULINGS1-records-5119.md:196`;
  - payload :57 and :61;
  - `STANDING_AUTHORITY.md` at base, with wraps joined: :144–146 (rule 36), :59–61 (ruling 27), :69–71 (ruling 28).

**5. Trailers: HOLD.**
- The last blank line of the message is line 16.
- `git interpret-trailers --parse < msg` exits 0 and parses `Landing-Basis`, `Claude-Session`, `Co-Authored-By`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P clone2/evals/check_landing.py --message …` → `exit=0`. It prints the basis value, which now includes "(door 5115, the banner door named in the banner, its reports carried under evidence/doors/rulings-1-2026-10-13/)".

**6. Rule 36: HOLDS.**
- Tally of every rule and ruling number across the four texts:
  - cited as authority: rules 36 and 38; rulings 13, 27, 28 and 241;
  - named as content: 259–277, 265, 275 and 276.
- No ruling numbered 259 or higher is cited as a basis.
- Line 49's basis still matches the trailer.
- His words remain NOT ESTABLISHED beyond the hand's record.

**7. Ruling 241: HOLDS.**
- Every span in the four texts is a door's words, the hand's state headings, the payload's own words or a rule's words.
- A grep of the carried evidence, `fix_plan.md` and the log at HEAD for phrases of his 18:24 answer and of line 21's reply → exit 1, no match.
- The payload is unchanged.

**8. One open PR; body; status.**
- `gh pr list --state open` → only `#329`.
- The body equals the message without its subject (trailing newline normalised), trailers included. The title equals the subject.
- At close, `OPEN BLOCKED 1491467f2… reviews=1 last=COMMENTED`.

**9. Check runs:** see (c) below.

**10. Fictional data: HOLDS on the repository's rule.** `pii_scan.py` over all 535 added lines:
- every path gives kinds `[]` with 0 hit lines;
- the message gives `['email']`, and `[]` once the `Co-Authored-By` line is removed;
- the `@` characters in r4 (1) and r5 (7) are kind `[]`.
- The home-directory path class is A2.

**11. Left as found:** see STATE.

## (a) Every earlier finding, judged against the landed texts

| finding | cure in banner, message and log | judged |
|---|---|---|
| 5119 B1 = CI B2 (door 5115's refusals dropped) | Round 1: "refused on three findings, which line 61 cures, among them" B3's heading, citing :92/:100/:109. Round 2: the heading at :76. The HOLD: the heading at STATE :1537. Then round 3 SAFE and the r3b fold | CURED. B1's and B2's headings are cited by line, not quoted, so there is no paraphrase to fault under §4.7(3); line 61's header names B1–B3 |
| 5119 A1 = CI B1 (door 5113 retold) | :122's heading and its body sentence, both copied, with "its B1, one of four" | CURED |
| 5119 A2 = CI A2 (line 57 "under ruling 275") | The disclosure clause; its facts verified in item 3 | CURED (disclosed; the dated correction is deferred to the file's next batch) |
| 5119 A3 = CI A1 (the reach "corrected") | "says that the reach … "is settled by his ruling 276 above"" | CURED, verbatim to payload :57 |
| 5119 A4 = CI A3 (signatures) | Ruling 27's four conditions quoted (:58–61); ruling 28 quoted (:68–73); "The hand's records door (§4.7, a sub-agent …), door 5119"; the CI door described as `START_HERE.md:136-137` describes it | CURED; see A1 for ruling 28's cut proviso |
| 5119 A5 = CI A4 (one line, wrap undeclared) | Message line 7: one line of 7,630 bytes; fill; 107 lines; 7,897 bytes; sha `e59ed167…` | CURED; measured equal two ways (item 2) |
| 5119 A6 (round-3 A4 unnamed) | "Four lesser findings … its round-3 A4 (his 18:24 word has no ruling number yet)" | CURED |
| My heading quoted whole | Curly-quoted, equal to :196 | ✓; the saved report spot-checks equal to my hand-back on three distinctive lines |
| Two carried reports `cmp`-equal to H | — | ✓ (item 2) |
| README | See below | Its claims hold except one count (A3) |

**The README's claims:**
- **Byte-equality:** ✓ item 2. The window's `cmp` refusal is at :108.
- **"first line records how it was saved":** ✓, r4 :1 is the hand's save header.
- **r4 read `7fe2c0d0`/`2f5a1e25`/`70907ee7`/`ae052c40`:** ✓, equal to the `*.round12.*` shas.
- **"The window refuses unless both files end `SAFE`":** ✓, :28–31.
- **"A1 … cured before the gate":** ✓, origin is GitHub, and the window refuses otherwise at :41.
- **"A2 and A4 taken":** ✓ — the heading is whole, and the capture now has a new name while #328's is preserved.
- **The guard before copying:** ✓, :61 comes before the writes at :97.
- **"add three things":** see A3.

## (b) Rule 38

- Rule 38 at :158–160: "A landing may not rest on a report that is not retrievable at that commit, whether from the tree or from a named API path."
- **The declared basis is satisfied.** It rests on door 5115, and both of its reports are in the tree at the commit.
- **Ruling 27's second signature (mine) is a merge condition, not the declared basis.**
  - My report is written after the commit by construction. It cannot be in its tree, and I post nothing to GitHub, so it has no API path.
  - The campaign's settled answer is to carry it in the next records landing. Precedent: `47c82414f` (on main, `merge-base --is-ancestor` exit 0), whose message says of its records door: "its report carried by the next records landing".
  - The hand records the same here, in the carried r5's save header (r5 :1).
- I read that as satisfying rule 38, provided the next records landing does carry this report. See A4.

## (c) CI at my close (22:01:32), by `gh api …/commits/1491467f2…/check-runs --paginate`

```
the deterministic checker | completed | success | 16:23:53Z
the door (libration-door) | completed | failure | 16:24:09Z
console witnesses (vitest) | completed | success | 16:25:37Z
shard 1 of 6 … shard 6 of 6 | in_progress | null   (all six)
```

- Nine runs are registered. `success-condition (the oracle)` and `AI code review (advisory)` are not yet present, so the expected eleven have not all registered.
- The CI door's review on #329, the only review, is `COMMENTED` at 16:24:07Z. Its verdict line: "**libration-door — records door, exit 2 → COMMENT**". Under it: "## THE DOOR COULD NOT JUDGE" and "**Reason:** the harness exited 1: …".

## (d) Open PRs and body

`gh pr list --state open` shows only #329, and its body equals the message (item 8).

## BLOCKING

**None.**

## Advisory

- **A1. Ruling 28 is quoted up to "does not block", without its proviso or a mark of the cut.**
  - The source continues ", provided the oracle is green and at least two checkers that built none of it signed" (:69–71).
  - It does not mislead here, because ruling 27's "at least two" is quoted in the sentence before. It is still §3.5's class of a dropped condition.
  - Next time, add "…" or quote the whole sentence.
- **A2. The carried r4 report, line 118, prints a home-directory path that names the machine account.** I name only the class, not the value.
  - The person-data rule gives `[]` for it.
  - My count of files on main carrying a home path (`git grep -l -E '/Users/[a-z]{4,}' 659efeedd`, walls excluded) is 326 files, 88 of them under `evidence/doors/`. Door 5115 counted 334 and 92 with a different pattern.
  - The account is the founder's own. The hand's decision to carry it as is is recorded in r5's save header, which is carried.
  - I do not hold it to be a non-fictional datum under the repository's rule. Whether to adopt the session's `/Users/<account>/` convention for carried reports is his call.
- **A3. The README's "The round-13 texts add three things to what it read" leaves out one change: the `Claude-Session` trailer moved to the new session id.**
  - Its line 13 also calls the message and window "round-13" when they are 13b.
  - Both are disclosed beside it, in the carried r5 (its A1 and its save header). Neither changes a claim.
  - A dated line in a later records landing would close the count.
- **A4. "For this landing the two are door 5115 and door 5119" lands true only with this SAFE.**
  - This report must ride the next records landing, as r5's header says, for rule 38 to be closed retroactively.
  - The landed texts say only that it "is filed under `exchange/session-2026-10-11-claude/` by its worker number".
- **A5. The merge conditions are not met at my close. This is the hand's to resolve, not a records defect.**
  - §4.6(2) needs every run `completed|success`; the door's run is `failure` and the shards are pending.
  - §4.6(3) treats a `COMMENT` as the door's most recent review as a refusal until a later run approves.
  - Ruling 28 (:68–73) says a could-not-judge "does not block, provided the oracle is green and at least two checkers that built none of it signed".
  - The hand should reconcile these, or re-run the door, before merging.

## Could not verify

- **His words.** Rulings 259–277, his 17:31–17:32 word and his 18:22/18:24 answer are NOT ESTABLISHED beyond the hand's record.
- **That H's saves of door 5115's r4 and r5 equal its hand-backs.** I verified the commit's copies against H's saves, not against the hand-backs.
- **How #328's branch left origin between 21:27 and 21:53.** The 21:53 push printed GitHub's new-branch notice, so it was not a force-push. #328's head `f2e2bda73` stays with the closed PR.
- **The final CI state:** six shards in progress, and the oracle and AI-review runs not yet registered.
- **What the CI door would judge on a re-run.**
- **Disclosures:**
  - **Pipes:** two display pipes (`| sed | sort | uniq -c` and `| cut`); I made no decision on their exit status.
  - **Context only:** reading r4 :118 put the account path into my context, and earlier reading put his words there. Neither is reproduced here.
  - **Wording I proposed:** some cures adopt wording I suggested in round 1 (A1's copied sentences, "settled", "the hand's records door (§4.7, a sub-agent)"). I wrote none of the bytes; maker 5092 built them and door 5115 checked them. I verified them mechanically against their sources.

SAFE
